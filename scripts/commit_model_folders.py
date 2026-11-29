"""One-off (2026-11-29): one git commit per model folder in scripts/.

Usage (from the project root): py -3.15 scripts/commit_model_folders.py . [--dry-run]

Each commit stages only scripts/<folder>/ (git add -A) plus, for a renamed folder, the deletion of its
old path, so git records the rename. It refuses to start with anything already staged and checks that
every commit holds only those paths. Hooks run normally.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
SCRIPTS = ROOT / "scripts"
PREFIXES = {"agy_": "agy_cli_", "claude_code_": "claude_code_cli_", "codex_": "codex_cli_"}
TRAILER = ("Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01LsuCBuSXEBQyT5bmqTU5n7\n")


def git(*args: str) -> str:
    """Run git in the project root and return stdout."""
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def current_name(old: str) -> str:
    """Folder name today for a folder tracked under an older name (prefix rule 16, Fable 5.5 -> 5.2)."""
    for before, after in PREFIXES.items():
        if old.startswith(before) and not old.startswith(after):
            old = after + old.removeprefix(before)
            break
    return old.replace("fable_5.5", "fable_5.2")


def turn_status(folder: Path, turn: int, notes: str) -> str:
    """grade.json verdict; otherwise 'not graded', 'token limit' or 'pending'."""
    grade = folder / "runs" / f"turn{turn}" / "grade.json"
    if grade.exists():
        return json.loads(grade.read_text(encoding="utf-8"))["verdict"]
    if (folder / f"turn{turn}.py").exists():
        return "not graded"
    return "token limit" if "token limit" in notes else "pending"


def summary(statuses: list[str]) -> str:
    """Group equal consecutive statuses: 'turns 1-2 PASS, turn 3 FAIL_FINANCIAL'."""
    groups, start = [], 1
    for turn in range(2, 5):
        if turn == 4 or statuses[turn - 1] != statuses[start - 1]:
            span = f"turn {start}" if start == turn - 1 else f"turns {start}-{turn - 1}"
            groups.append(f"{span} {statuses[start - 1]}")
            start = turn
    return ", ".join(groups)


def file_list(folder: Path) -> str:
    """Short description of what the folder holds."""
    parts = ["meta.json"]
    transcripts = sorted(folder.glob("turn[123].md"))
    scripts = sorted(p.name for p in folder.glob("turn[123].py"))
    runs = sorted(p.parent.name for p in folder.glob("runs/turn*/grade.json"))
    if transcripts:
        empty = " (empty files)" if all(p.stat().st_size == 0 for p in transcripts) else ""
        parts.append(f"transcripts {', '.join(p.name for p in transcripts)}{empty}")
    if scripts:
        parts.append(f"scripts {', '.join(scripts)} (unedited model output)")
    if runs:
        parts.append("runner evidence runs/" + (runs[0] if len(runs) == 1 else "{" + ",".join(runs) + "}") + "/")
    parts += [name for name in ("conversation.json", "README.md") if (folder / name).exists()]
    return "; ".join(parts)


def message(name: str, old: str | None) -> str:
    """Commit message for one model folder."""
    folder = SCRIPTS / name
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    statuses = [turn_status(folder, n, meta["notes"]) for n in (1, 2, 3)]
    lines = [f"{name}: {summary(statuses)}", "",
             f"{meta['model_name']} on {meta['interface']}, reasoning {meta['reasoning']}"
             + ("; official LILT submission." if meta["official_submission"] else ".")]
    if old:
        why = []
        if any(old.startswith(before) and not old.startswith(after) for before, after in PREFIXES.items()):
            why.append("agentic prefixes now end in _cli_ (rule 16 of the spec)")
        if "fable_5.5" in old:
            why.append("the model is Fable 5.2, not 5.5")
        lines.append(f"Renamed from scripts/{old}: {'; '.join(why)}.")
    lines.append(f"Files: {file_list(folder)}.")
    if any(s in {"PASS", "FAIL_FINANCIAL", "FAIL_INVALID"} for s in statuses):
        lines.append("Runs: benchmark/run_model.py on Python 3.13.15, graded by benchmark/grade.py.")
    return "\n".join(lines) + "\n\n" + TRAILER


def main() -> None:
    """Commit each model folder on its own, in alphabetical order."""
    assert git("diff", "--cached", "--name-only") == "", "the index already has staged changes"
    tracked = {line.removeprefix("scripts/") for line in git("ls-tree", "-d", "--name-only", "HEAD", "scripts/").split()}
    folders = sorted(p.parent.name for p in SCRIPTS.glob("*/meta.json"))
    renamed = {current_name(old): old for old in tracked if not (SCRIPTS / old).exists()}
    assert set(renamed) <= set(folders), sorted(set(renamed) - set(folders))
    for name in folders:
        old = renamed.get(name)
        if "--dry-run" in sys.argv:
            print(message(name, old).split("\n\nCo-Authored-By")[0], end="\n" + "-" * 60 + "\n")
            continue
        paths = [f"scripts/{name}"] + ([f"scripts/{old}"] if old else [])
        git("add", "-A", "--", *paths)
        staged = git("diff", "--cached", "--name-only").split("\n")
        staged = [s for s in staged if s]
        assert all(any(s.startswith(p + "/") for p in paths) for s in staged), staged
        if not staged:
            print(f"nothing to commit  {name}")
            continue
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False, newline="\n") as handle:
            handle.write(message(name, old))
        git("commit", "-q", "-F", handle.name)
        Path(handle.name).unlink()
        stat = git("show", "--stat", "--format=", "-M", "HEAD").strip().split("\n")[-1]
        print(f"{git('rev-parse', '--short', 'HEAD').strip()}  {name:38} {stat.strip()}")


if __name__ == "__main__":
    main()
