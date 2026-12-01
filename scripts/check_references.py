"""Check file references in the project's Markdown and Python files (read-only).

Markdown: every link target and every backticked path must exist, every #anchor must match a heading, and links
follow the language of the file (AGENTS.md, note at the top): an English file never points to a translation
(*_pt-BR.md, *_ja-JP.md), and a translation points to files in its own language. TRANSLATION_TO_EN findings are for
review: a translation keeps the English name where the file itself is meant (v1 prompts, files a harness reads,
generated files, files a script reads or edits, the governing AGENTS.md). A link to the same document in another
language, such as the language links under the title of the root README, is a language switch and is not reported.
Python: string literals that look like repository paths (benchmark/, scripts/, data/, docs/) must exist.

Model folders (scripts/<model>/) hold model evidence and are skipped unless --include-model-folders is given.
Exit code 1 when a Markdown link is broken (missing target or anchor); the other findings are a report.

Usage: py -3.15 scripts/check_references.py <project_root> [--include-model-folders]
"""
import ast
import fnmatch
import re
import sys
import urllib.parse
from pathlib import Path

LANG_SUFFIXES = ("_pt-BR", "_ja-JP")
EXT = r"(?:md|py|csv|json|xlsx|sql|sqlite3|pdf|txt|zip|pbix|log)"
LINK_RE = re.compile(r"\[(?:[^\]\\]|\\.)*\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
CODE_RE = re.compile(r"`([^`\n]+)`")
PATHLIKE_RE = re.compile(rf"^[\w./*\-~ ]+\.{EXT}$|^[\w./\-]+/$")
MODEL_DIR_RE = re.compile(r"^scripts/[^/]+/")
PY_TOP = ("benchmark/", "scripts/", "data/", "docs/", "bi/")
# Names cited on purpose that never exist in the repository (outputs, other machines, generated later).
EXTERNAL = {"uakiti_nascimento_fincode.zip", "uakiti_nascimento_fincode/", "CLAUDE.md", "GEMINI.md", ".env",
            "*.log", "data_*.xlsx", "_pt-BR.md", "_ja-JP.md", "*_pt-BR.md", "*_ja-JP.md"}


def lang_of(path):
    """Language of a file from its suffix: 'en' for the primary files, else 'pt-BR' or 'ja-JP'."""
    return next((s[1:] for s in LANG_SUFFIXES if path.stem.endswith(s)), "en")


def counterpart(path, lang):
    """Path of the same document in another language."""
    stem = path.stem
    for suffix in LANG_SUFFIXES:
        stem = stem.removesuffix(suffix)
    return path.with_name(stem + ("" if lang == "en" else f"_{lang}") + path.suffix)


def is_model_path(rel):
    """True for files inside a model folder (scripts/<model>/...)."""
    return bool(MODEL_DIR_RE.match(rel))


def repo_index(root):
    """Every repository path (POSIX, directories with a trailing slash), outside .git."""
    return [p.relative_to(root).as_posix() + ("/" if p.is_dir() else "") for p in root.rglob("*") if ".git" not in p.parts]


def heading_anchors(md_path):
    """GitHub-style anchors of the headings of a Markdown file."""
    seen, anchors, fence = {}, set(), False
    for line in md_path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        if fence or not re.match(r"^#{1,6} ", line):
            continue
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"^#{1,6} ", "", line).strip()).replace("`", "")
        slug = re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchors.add(slug if count == 0 else f"{slug}-{count}")
    return anchors


def resolve(target, md_path, root, index):
    """Existing Path for a reference, 'SKIP' for placeholders and external names, or None when missing."""
    if target.startswith(("py ", "python ")):
        target = next((t for t in target.split() if "/" in t or t.endswith(".py")), "")
    if not target or any(ch in target for ch in "<>{}") or "turnN" in target or "N." in target:
        return "SKIP"
    if target in EXTERNAL or target.startswith(("~", "output/", "file:")):
        return "SKIP"
    for base in (md_path.parent, root):
        candidate = base / target
        if "*" in target:
            if candidate.parent.exists() and any(candidate.parent.glob(candidate.name)):
                return candidate
        elif candidate.exists():
            return candidate
    if "*" in target:
        hit = any(fnmatch.fnmatch(p, "*" + target) or fnmatch.fnmatch(p.rsplit("/", 1)[-1], target) for p in index)
        return "SKIP" if hit else None
    hits = [p for p in index if p == target or p.endswith("/" + target)]
    return root / hits[0] if hits and "/" in target else ("SKIP" if hits else None)


def references(line):
    """(kind, target, anchor) of each link and backticked path in one Markdown line."""
    refs = []
    for match in LINK_RE.finditer(line):
        raw = match.group(1).strip("<>")
        if re.match(r"^(https?:|mailto:)", raw):
            continue
        path, _, anchor = raw.partition("#")
        refs.append(("link", urllib.parse.unquote(path), urllib.parse.unquote(anchor) if anchor else None))
    for match in CODE_RE.finditer(line):
        token = match.group(1).strip()
        if (PATHLIKE_RE.match(token) and not token.startswith(".")) or token.startswith(("./", "../")):
            refs.append(("code", token, None))
    return refs


def markdown_findings(md_path, root, index):
    """Findings of one Markdown file: (kind, line, target)."""
    rel_lang, findings, fence = lang_of(md_path), [], False
    for lineno, line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
        if fence:
            continue
        for kind, target, anchor in references(line):
            found = md_path if (kind == "link" and not target) else resolve(target, md_path, root, index)
            if found is None:
                findings.append(("MISSING_LINK" if kind == "link" else "MISSING_PATH", lineno, target))
                continue
            if found == "SKIP":
                continue
            if anchor and found.suffix == ".md" and anchor not in heading_anchors(found):
                findings.append(("BAD_ANCHOR", lineno, f"{target}#{anchor}"))
            if found.suffix != ".md" or found == md_path:
                continue
            if kind == "link" and counterpart(Path(found).resolve(), "en") == counterpart(md_path.resolve(), "en"):
                continue  # language switch: a link to the same document in another language
            target_lang = lang_of(found)
            if rel_lang == "en" and target_lang != "en":
                findings.append(("EN_TO_TRANSLATION", lineno, target))
            elif rel_lang != "en" and target_lang != rel_lang and counterpart(found, rel_lang).exists():
                findings.append(("TRANSLATION_TO_EN", lineno, target))
    return findings


def python_findings(py_path, root):
    """String literals of one Python file that look like repository paths and do not exist."""
    findings = []
    for node in ast.walk(ast.parse(py_path.read_text(encoding="utf-8-sig"))):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            text = node.value
        elif isinstance(node, ast.JoinedStr):
            text = "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
        else:
            continue
        for token in re.findall(r"[\w./{}*<>\-]+", text):
            if not token.startswith(PY_TOP) or any(ch in token for ch in "{}*<>") or "turnN" in token:
                continue
            if not (root / token).exists():
                findings.append(("PY_MISSING_PATH", node.lineno, token))
    return findings


def main():
    """Print every finding as kind, file:line and target, then a summary; exit 1 on a broken link."""
    root = Path(sys.argv[1]).resolve()
    with_models = "--include-model-folders" in sys.argv
    index = repo_index(root)
    keep = lambda p: ".git" not in p.parts and (with_models or not is_model_path(p.relative_to(root).as_posix()))  # noqa: E731
    rows = []
    for md in sorted(filter(keep, root.rglob("*.md"))):
        rows += [(k, f"{md.relative_to(root).as_posix()}:{n}", t) for k, n, t in markdown_findings(md, root, index)]
    for py in sorted(filter(keep, [*root.glob("benchmark/**/*.py"), *root.glob("scripts/**/*.py")])):
        rows += [(k, f"{py.relative_to(root).as_posix()}:{n}", t) for k, n, t in python_findings(py, root)]
    for kind, where, target in rows:
        print(f"{kind}\t{where}\t{target}")
    kinds = sorted({k for k, _, _ in rows})
    print("summary:", ", ".join(f"{k} {sum(r[0] == k for r in rows)}" for k in kinds) or "no findings")
    sys.exit(1 if any(k in ("MISSING_LINK", "BAD_ANCHOR") for k in kinds) else 0)


if __name__ == "__main__":
    main()
