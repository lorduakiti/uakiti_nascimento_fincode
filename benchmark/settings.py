"""Local settings of the benchmark tooling, read from the project's .env file.

.env_example is the versioned template; .env is the local copy and is ignored by git. Only
FINCODE_* variables count. Precedence: process environment > .env > the caller's default;
an empty value means "unset". Nothing here mutates os.environ, and benchmark/run_model.py
removes FINCODE_* variables from the sandbox where a model's script runs.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
PREFIX = "FINCODE_"


def parse_env(text: str) -> dict[str, str]:
    """KEY=VALUE pairs of a .env text: # comments, blank lines and an `export ` prefix allowed."""
    pairs = {}
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = line.removeprefix("export ").lstrip()
        key, sep, value = (part.strip() for part in line.partition("="))
        if not sep or not key.isidentifier():
            raise ValueError(f"line {number}: expected KEY=VALUE, got {raw!r}")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        pairs[key] = value
    return pairs


def load_settings(env_file: Path = ENV_FILE, environ: Mapping[str, str] | None = None) -> dict[str, str]:
    """Non-empty FINCODE_* settings: the .env file overlaid by the process environment."""
    path = Path(env_file)
    try:
        from_file = parse_env(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error
    from_process = os.environ if environ is None else environ
    return {key: value for source in (from_file, from_process) for key, value in source.items()
            if key.startswith(PREFIX) and value}


def interpreter_key(version: str) -> str:
    """Setting that overrides the interpreter path of a Python version (3.13.15 -> FINCODE_PYTHON_3_13_15)."""
    return f"{PREFIX}PYTHON_{version.replace('.', '_')}"


def positive_int(settings: Mapping[str, str], key: str, default: int) -> int:
    """Integer setting above zero; the default when the setting is absent."""
    text = settings.get(key)
    if text is None:
        return default
    if not text.isdigit() or int(text) <= 0:
        raise ValueError(f"{key} must be a whole number above 0, got {text!r}")
    return int(text)
