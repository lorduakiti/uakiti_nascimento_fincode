"""Run one model's turnN.py in a clean sandbox and keep everything it produced.

The sandbox is a new temporary folder holding only data/*.csv and the script, so a script can
read nothing but the original CSV inputs. The script runs on the interpreter named by
test_python_version in scripts/<model>/meta.json (see benchmark/environments.json) with
PYTHONIOENCODING=utf-8, which matches what a Windows console shows. Results go to
scripts/<model>/runs/turnN/: stdout.txt, stderr.txt, exit_code.txt, run_info.json and output/.

Machine-specific settings come from .env (template: .env_example): FINCODE_PYTHON_<version>
overrides an interpreter path of environments.json and FINCODE_RUN_TIMEOUT sets the default
--timeout. FINCODE_* variables never reach the sandbox.

Usage (Python 3.15):
    py -3.15 benchmark/run_model.py --model scripts/librechat_gpt_5_medium --turn 3 --grade
    py -3.15 benchmark/run_model.py --model scripts/librechat_gpt_5_medium --all --grade
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from benchmark.grade import grade_run, print_report
from benchmark.settings import PREFIX, interpreter_key, load_settings, positive_int

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ENVIRONMENTS = ROOT / "benchmark" / "environments.json"
TIMEOUT_KEY = "FINCODE_RUN_TIMEOUT"
DEFAULT_TIMEOUT = 600
VERSION_PROBE = ("import sys, importlib.util as u, importlib.metadata as m; "
                 "print(sys.version.split()[0]); "
                 "print(*[f'{p}=' + (m.version(p) if u.find_spec(p) else 'absent') for p in ('pandas', 'numpy')])")


def sha256(path: Path) -> str:
    """SHA-256 of a file."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_meta(model_dir: Path) -> dict:
    """scripts/<model>/meta.json (empty dict when absent)."""
    path = Path(model_dir) / "meta.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def known_settings(environments: Path = ENVIRONMENTS) -> set[str]:
    """FINCODE_* names this runner reads: one per Python version in environments.json, plus the timeout."""
    config = json.loads(Path(environments).read_text(encoding="utf-8"))
    return {interpreter_key(version) for version in config["interpreters"]} | {TIMEOUT_KEY}


def resolve_python(version: str | None, environments: Path = ENVIRONMENTS,
                   settings: Mapping[str, str] | None = None) -> Path:
    """Interpreter path for a Python version listed in environments.json; a setting may override the path."""
    config = json.loads(Path(environments).read_text(encoding="utf-8"))
    version = version or config["default_test_python"]
    if version not in config["interpreters"]:
        raise KeyError(f"Python {version} is not listed in {environments}")
    key = interpreter_key(version)
    override = (settings or {}).get(key)
    path = Path(os.path.expanduser(override or config["interpreters"][version]))
    if not path.exists():
        source = key if override else str(environments)
        raise FileNotFoundError(f"interpreter for Python {version} not found: {path} (from {source})")
    return path


def interpreter_info(python: Path) -> dict:
    """Exact version and package versions reported by the interpreter itself."""
    result = subprocess.run([str(python), "-c", VERSION_PROBE], capture_output=True, text=True, timeout=60)
    lines = result.stdout.split("\n")
    packages = dict(item.split("=", 1) for item in lines[1].split()) if len(lines) > 1 else {}
    return {"python_path": str(python), "python_version": lines[0].strip(), "packages": packages}


def prepare_sandbox(script: Path, data_dir: Path = DATA_DIR) -> tuple[Path, dict[str, str]]:
    """New temp folder with data/*.csv and the script; return it with the input hashes."""
    sandbox = Path(tempfile.mkdtemp(prefix="fincode_run_"))
    (sandbox / "data").mkdir()
    hashes = {}
    for csv_path in sorted(Path(data_dir).glob("*.csv")):
        shutil.copy2(csv_path, sandbox / "data" / csv_path.name)
        hashes[f"data/{csv_path.name}"] = sha256(csv_path)
    shutil.copy2(script, sandbox / script.name)
    return sandbox, hashes


def sandbox_env() -> dict[str, str]:
    """Environment for the script: inherited, UTF-8 standard streams, no PYTHONPATH or FINCODE_* leaks."""
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP") and not k.upper().startswith(PREFIX)}
    env.update({"PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
    return env


def collect(sandbox: Path, run_dir: Path, script_name: str, input_hashes: dict[str, str]) -> dict:
    """Copy output/ into the run folder; report modified inputs and files written elsewhere."""
    if (sandbox / "output").exists():
        shutil.copytree(sandbox / "output", run_dir / "output")
    modified = [name for name, digest in input_hashes.items()
                if not (sandbox / name).exists() or sha256(sandbox / name) != digest]
    other = sorted(str(p.relative_to(sandbox)).replace("\\", "/") for p in sandbox.rglob("*")
                   if p.is_file() and p.name != script_name
                   and not str(p.relative_to(sandbox)).replace("\\", "/") in input_hashes
                   and p.relative_to(sandbox).parts[0] != "output")
    return {"inputs_modified": modified, "files_outside_output": other}


def run_turn(model_dir: Path, turn: int, python: Path | None = None, timeout: int = DEFAULT_TIMEOUT,
             data_dir: Path = DATA_DIR, settings: Mapping[str, str] | None = None) -> Path:
    """Run scripts/<model>/turnN.py in a sandbox; return the run folder (settings default to .env)."""
    model_dir = Path(model_dir)
    script = model_dir / f"turn{turn}.py"
    if not script.exists():
        raise FileNotFoundError(f"{script} not found")
    meta = load_meta(model_dir)
    if not python:
        settings = load_settings() if settings is None else settings
        python = resolve_python(meta.get("test_python_version"), settings=settings)
    python = Path(python)
    run_dir = model_dir / "runs" / f"turn{turn}"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    sandbox, hashes = prepare_sandbox(script, data_dir)
    started, clock = datetime.now(timezone.utc), time.perf_counter()
    try:
        try:
            result = subprocess.run([str(python), script.name], cwd=sandbox, env=sandbox_env(),
                                    capture_output=True, timeout=timeout)
            exit_code, stdout, stderr = result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired as expired:
            exit_code, stdout = "timeout", expired.stdout or b""
            stderr = (expired.stderr or b"") + f"\nTimeoutError: killed after {timeout} s".encode()
        duration = time.perf_counter() - clock
        (run_dir / "stdout.txt").write_bytes(stdout)
        (run_dir / "stderr.txt").write_bytes(stderr)
        (run_dir / "exit_code.txt").write_text(str(exit_code), encoding="utf-8")
        info = {"model_folder": model_dir.name, "turn": turn, "script": script.name, "script_sha256": sha256(script),
                "started_utc": started.isoformat(timespec="seconds"), "duration_seconds": round(duration, 3),
                "exit_code": exit_code, "timeout_seconds": timeout, "sandbox": str(sandbox),
                "environment": {"PYTHONIOENCODING": "utf-8"}, **interpreter_info(python),
                **collect(sandbox, run_dir, script.name, hashes),
                "meta_test_python_version": meta.get("test_python_version")}
        (run_dir / "run_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)
    return run_dir


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", type=Path, required=True, help="model folder, e.g. scripts/librechat_gpt_5_medium")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--turn", type=int, choices=(1, 2, 3))
    target.add_argument("--all", action="store_true", help="run every turnN.py present")
    parser.add_argument("--python", type=Path, help="override the interpreter from meta.json")
    parser.add_argument("--timeout", type=int,
                        help=f"seconds per turn (default: {TIMEOUT_KEY} from .env, else {DEFAULT_TIMEOUT})")
    parser.add_argument("--grade", action="store_true", help="grade each run against the answer key")
    args = parser.parse_args()
    settings = load_settings()
    unknown = sorted(set(settings) - known_settings())
    if unknown:
        print(f"WARNING: unknown setting(s) ignored, see .env_example: {', '.join(unknown)}", file=sys.stderr)
    timeout = args.timeout if args.timeout is not None else positive_int(settings, TIMEOUT_KEY, DEFAULT_TIMEOUT)
    turns = [t for t in (1, 2, 3) if (args.model / f"turn{t}.py").exists()] if args.all else [args.turn]
    for turn in turns:
        run_dir = run_turn(args.model, turn, args.python, timeout, settings=settings)
        info = json.loads((run_dir / "run_info.json").read_text(encoding="utf-8"))
        print(f"\n=== {args.model.name} turn{turn}: exit {info['exit_code']} in {info['duration_seconds']} s "
              f"on Python {info['python_version']} -> {run_dir}")
        if info["inputs_modified"]:
            print(f"WARNING: the script modified inputs: {info['inputs_modified']}")
        if args.grade:
            report = grade_run(run_dir, turn)
            (run_dir / "grade.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
            print_report(report)


if __name__ == "__main__":
    main()
