"""Restore gemini_neon_4_high/turn3.py from the model's own write script in turn3.md.

The model wrote the file with: Path("turn3.py").write_text(turn3_code, encoding="utf-8").
This evaluates that same string literal with ast (no exec) and writes the same bytes.
Usage: py -3.15 restore_neon_turn3.py <model_dir> <backup_dir> [--write]
"""

import ast
import hashlib
import sys
from pathlib import Path


def outer_block(md_text, marker):
    """Return the fenced python block that contains the marker line."""
    lines = md_text.split("\n")
    hit = next(i for i, line in enumerate(lines) if line.startswith(marker))
    start = max(i for i in range(hit) if lines[i] == "```python")
    end = next(i for i in range(hit, len(lines)) if lines[i] == "```")
    return "\n".join(lines[start + 1:end]), start + 1, end + 1


def literal_value(source, name):
    """Value of the module-level string assignment `name = '...'`."""
    tree = ast.parse(source)
    values = [n.value.value for n in tree.body
              if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)
              and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)]
    assert len(values) == 1, f"expected one assignment to {name}, found {len(values)}"
    writes = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "write_text"]
    assert len(writes) == 1 and ast.unparse(writes[0]) == "Path('turn3.py').write_text(turn3_code, encoding='utf-8')", \
        [ast.unparse(w) for w in writes]
    return values[0]


def sha(data):
    """SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def main():
    model_dir, backup_dir = Path(sys.argv[1]), Path(sys.argv[2])
    raw = (model_dir / "turn3.md").read_bytes()
    assert raw.count(b"\r") == raw.count(b"\r\n"), "lone CR in transcript"
    md = raw.decode("utf-8").replace("\r\n", "\n")  # transcript saved with CRLF on Windows; sandbox was Linux (LF)
    source, first, last = outer_block(md, "turn3_code = '''")
    full = literal_value(source, "turn3_code").encode("utf-8")
    current = (model_dir / "turn3.py").read_bytes()
    compile(full, "turn3.py", "exec")
    print(f"write script: turn3.md lines {first}-{last}")
    print(f"current : {len(current):>7} bytes, {current.count(b'\n'):>5} LF, CR={b'\r' in current}, sha256={sha(current)}")
    print(f"restored: {len(full):>7} bytes, {full.count(b'\n'):>5} LF, CR={b'\r' in full}, sha256={sha(full)}")
    print(f"current is exact prefix of restored: {full.startswith(current)}")
    print(f"restored ends with newline: {full.endswith(b'\n')}; last line: {full.rstrip().splitlines()[-1]!r}")
    if "--write" in sys.argv:
        assert full.startswith(current) and current != full
        backup_dir.mkdir(parents=True, exist_ok=True)
        (backup_dir / "turn3.truncated.py").write_bytes(current)
        (model_dir / "turn3.py").write_bytes(full)
        assert (model_dir / "turn3.py").read_bytes() == full
        print(f"written; backup at {backup_dir / 'turn3.truncated.py'}")


if __name__ == "__main__":
    main()
