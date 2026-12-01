"""Support for the manual Markdown translations (*_ja-JP.md, *_pt-BR.md): skeleton, merge, verify and slugs.

The English file is the source. Code blocks that the pt-BR translation kept byte for byte are taken out of the
skeleton (a placeholder line @@BLOCK_nnnn@@ stands in for each one) and put back unchanged by merge, so a translator
never retypes code. Blocks that the pt-BR translation changed (comments in trees, mermaid labels, shell comments)
stay in the skeleton to be translated.

  skeleton <root> <work_dir> <rel.md>...   write <work_dir>/<rel>.skeleton.md and <rel>.blocks.json
  merge    <root> <work_dir> <rel.md>...   read <work_dir>/<rel stem>_ja-JP.draft.md, put the blocks back and write
                                           <root>/<rel stem>_ja-JP.md with the newline style and final newline
                                           of the English file
  verify   <root> <rel.md>...              compare the English file with its _ja-JP.md (exit 1 on an error)
  slugs    <root> <file.md>                print the heading anchors of a file (for links and tables of contents)

verify errors: code blocks, digits outside the copied blocks, inline code spans and link targets (after mapping
*_ja-JP.md back to *.md), heading levels, table shape, leftover placeholders, full-width digits. verify warnings:
the choice of *_ja-JP.md vs *.md references differs from the pt-BR file, and lines that may still be English.

Usage (Python 3.15, standard library): py -3.15 scripts/translate_md.py <command> <root> ...
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from check_references import heading_anchors

LANG = "ja-JP"
PLACEHOLDER = "@@BLOCK_{:04d}@@"
PLACEHOLDER_RE = re.compile(r"^@@BLOCK_(\d{4})@@$")
FENCE_OPEN_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
DIGITS_RE = re.compile(r"\d+(?:[.,]\d+)*")
CODE_RE = re.compile(r"(`+)(.+?)\1")
LINK_RE = re.compile(r"\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
URL_RE = re.compile(r"https?://[^\s)>\]]+")
ENGLISH_RUN_RE = re.compile(r"\b[a-z]{2,}(?:[ ,;]+[a-z]{2,}){5,}\b")
CJK_RE = re.compile(r"[぀-ヿ㐀-鿿]")


def read_text(path):
    """Text of a file with newlines normalized to LF, plus its newline style and number of trailing newlines."""
    raw = path.read_bytes().decode("utf-8")
    crlf = raw.count("\r\n")
    style = "\r\n" if crlf and crlf == raw.count("\n") else "\n"
    text = raw.replace("\r\n", "\n")
    return text, style, len(text) - len(text.rstrip("\n"))


def split_blocks(text):
    """Segments of a Markdown text: ('prose', lines) and ('block', lines), fences included in a block."""
    segments, prose, block, fence = [], [], [], None
    for line in text.split("\n"):
        if fence is None:
            match = FENCE_OPEN_RE.match(line)
            if match:
                if prose:
                    segments.append(("prose", prose))
                prose, block, fence = [], [line], match.group(1)
            else:
                prose.append(line)
        else:
            block.append(line)
            if line.strip() and set(line.strip()) == {fence[0]} and len(line.strip()) >= len(fence):
                segments.append(("block", block))
                block, fence = [], None
    if block:
        segments.append(("block", block))
    if prose:
        segments.append(("prose", prose))
    return segments


def blocks_of(text):
    """Code blocks of a text, each as one string."""
    return ["\n".join(lines) for kind, lines in split_blocks(text) if kind == "block"]


def counterpart(root, rel, lang):
    """Path of the translation of an English file."""
    path = root / rel
    return path.with_name(f"{path.stem}_{lang}{path.suffix}")


def verbatim_flags(root, rel):
    """For each code block of the English file: True when the pt-BR file kept it unchanged (copied, not translated)."""
    english = blocks_of(read_text(root / rel)[0])
    pt_path = counterpart(root, rel, "pt-BR")
    portuguese = blocks_of(read_text(pt_path)[0]) if pt_path.exists() else english
    if len(portuguese) != len(english):
        return [True] * len(english)
    return [a == b for a, b in zip(english, portuguese)]


def work_paths(work, rel):
    """Skeleton, blocks and draft paths of a file in the work folder."""
    base = work / rel
    return (base.with_name(base.name + ".skeleton.md"), base.with_name(base.name + ".blocks.json"),
            base.with_name(f"{base.stem}_{LANG}.draft.md"))


def skeleton(root, work, rel):
    """Write the skeleton (copied blocks replaced by placeholders) and the copied blocks of one English file."""
    text = read_text(root / rel)[0]
    flags = iter(verbatim_flags(root, rel))
    lines, kept = [], {}
    for kind, seg in split_blocks(text):
        if kind == "block" and next(flags):
            key = PLACEHOLDER.format(len(kept))
            kept[key] = "\n".join(seg)
            lines.append(key)
        else:
            lines.extend(seg)
    skel, blocks, draft = work_paths(work, rel)
    skel.parent.mkdir(parents=True, exist_ok=True)
    skel.write_bytes("\n".join(lines).encode("utf-8"))
    blocks.write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"skeleton {rel}: {len(lines)} lines, {len(kept)} copied blocks -> {skel} (write the draft to {draft})")


def merge(root, work, rel):
    """Put the copied blocks back into the draft and write the _ja-JP.md file next to the English one."""
    _, style, trailing = read_text(root / rel)
    _, blocks, draft = work_paths(work, rel)
    kept = json.loads(blocks.read_text(encoding="utf-8"))
    out, used = [], set()
    for line in draft.read_bytes().decode("utf-8-sig").replace("\r\n", "\n").split("\n"):
        match = PLACEHOLDER_RE.match(line.strip())
        if match:
            key = PLACEHOLDER.format(int(match.group(1)))
            out.append(kept[key])
            used.add(key)
        else:
            out.append(line)
    missing = sorted(set(kept) - used)
    assert not missing, f"{rel}: placeholders missing from the draft: {missing}"
    text = "\n".join(out).rstrip("\n") + "\n" * trailing
    target = counterpart(root, rel, LANG)
    target.write_bytes(text.replace("\n", style).encode("utf-8"))
    print(f"merged   {rel} -> {target.relative_to(root).as_posix()}")


def prose_lines(text):
    """Lines outside code blocks."""
    return [line for kind, seg in split_blocks(text) if kind == "prose" for line in seg]


def strip_code(line):
    """A line without its inline code spans."""
    return CODE_RE.sub(" ", line)


def code_spans(lines):
    """Inline code spans of the given lines."""
    return [m.group(2).strip() for line in lines for m in CODE_RE.finditer(line)]


def link_targets(lines):
    """Link targets (path part only) of the given lines."""
    return [m.group(1).strip("<>").split("#", 1)[0] for line in lines for m in LINK_RE.finditer(strip_code(line))]


def to_english_name(value):
    """Map a *_ja-JP.md reference back to *.md (applied to both texts, so a literal suffix in the English stays equal)."""
    return value.replace(f"_{LANG}.md", ".md")


def table_shape(lines):
    """Cell count of every table row."""
    return [len(re.findall(r"(?<!\\)\|", strip_code(line))) for line in lines if line.lstrip().startswith("|")]


def heading_levels(lines):
    """Level of every heading."""
    return [len(m.group(1)) for line in lines if (m := re.match(r"^(#{1,6}) ", line))]


def diff_counter(a, b, limit=8):
    """Readable difference of two multisets: what a has more of and what b has more of."""
    ca, cb = Counter(a), Counter(b)
    more_a, more_b = list((ca - cb).elements()), list((cb - ca).elements())
    return f"english only {more_a[:limit]}{' ...' if len(more_a) > limit else ''}; " \
           f"ja-JP only {more_b[:limit]}{' ...' if len(more_b) > limit else ''}"


def md_ref_choices(lines):
    """References to .md files, each as (English name, translated?)."""
    refs = [r for r in code_spans(lines) + link_targets(lines) if r.endswith(".md")]
    return [(re.sub(r"_(ja-JP|pt-BR)\.md$", ".md", r), bool(re.search(r"_(ja-JP|pt-BR)\.md$", r))) for r in refs]


def verify(root, rel):
    """Errors and warnings of one translation against its English source."""
    english, _, _ = read_text(root / rel)
    target = counterpart(root, rel, LANG)
    if not target.exists():
        return [f"missing {target.relative_to(root).as_posix()}"], []
    japanese, _, _ = read_text(target)
    errors, warnings = [], []
    flags = verbatim_flags(root, rel)
    eb, jb = blocks_of(english), blocks_of(japanese)
    if len(eb) != len(jb):
        errors.append(f"code blocks: english {len(eb)}, ja-JP {len(jb)}")
    else:
        for i, (a, b, copied) in enumerate(zip(eb, jb, flags)):
            if copied and a != b:
                errors.append(f"code block {i}: must be identical to the English block")
            if not copied and (a.count("\n") != b.count("\n") or Counter(DIGITS_RE.findall(a)) != Counter(DIGITS_RE.findall(b))):
                errors.append(f"code block {i}: translated block must keep its lines and digits")
    ep, jp = prose_lines(english), prose_lines(japanese)
    e_digits, j_digits = DIGITS_RE.findall("\n".join(ep)), DIGITS_RE.findall("\n".join(jp))
    if Counter(e_digits) != Counter(j_digits):
        errors.append("digits: " + diff_counter(e_digits, j_digits))
    e_code, j_code = [to_english_name(c) for c in code_spans(ep)], [to_english_name(c) for c in code_spans(jp)]
    if Counter(e_code) != Counter(j_code):
        errors.append("inline code: " + diff_counter(e_code, j_code))
    e_links, j_links = [to_english_name(t) for t in link_targets(ep)], [to_english_name(t) for t in link_targets(jp)]
    if Counter(e_links) != Counter(j_links):
        errors.append("link targets: " + diff_counter(e_links, j_links))
    if Counter(URL_RE.findall(english)) != Counter(URL_RE.findall(japanese)):
        errors.append("urls: " + diff_counter(URL_RE.findall(english), URL_RE.findall(japanese)))
    if heading_levels(ep) != heading_levels(jp):
        errors.append(f"headings: english {heading_levels(ep)}, ja-JP {heading_levels(jp)}")
    if table_shape(ep) != table_shape(jp):
        errors.append(f"tables: english {len(table_shape(ep))} rows, ja-JP {len(table_shape(jp))} rows or cells differ")
    if "@@BLOCK_" in japanese:
        errors.append("placeholder left in the file")
    if re.search(r"[０-９]", japanese):
        errors.append("full-width digits")
    pt_path = counterpart(root, rel, "pt-BR")
    if pt_path.exists():
        pt_choices = Counter(md_ref_choices(prose_lines(read_text(pt_path)[0])))
        ja_choices = Counter(md_ref_choices(jp))
        if pt_choices != ja_choices:
            warnings.append("md references differ from pt-BR (translated?): "
                            f"pt-BR only {sorted((pt_choices - ja_choices).elements())[:6]}; "
                            f"ja-JP only {sorted((ja_choices - pt_choices).elements())[:6]}")
    for n, line in enumerate(jp, 1):
        plain = URL_RE.sub(" ", LINK_RE.sub(" ", strip_code(line)))
        if ENGLISH_RUN_RE.search(plain) and not CJK_RE.search(plain):
            warnings.append(f"maybe untranslated (prose line {n}): {line.strip()[:100]}")
    if not CJK_RE.search(japanese):
        errors.append("no Japanese text")
    return errors, warnings


def main():
    """Dispatch the command line."""
    command, root = sys.argv[1], Path(sys.argv[2]).resolve()
    if command == "slugs":
        for anchor in sorted(heading_anchors(root / sys.argv[3])):
            print(anchor)
        return
    if command in ("skeleton", "merge"):
        work = Path(sys.argv[3]).resolve()
        for rel in sys.argv[4:]:
            (skeleton if command == "skeleton" else merge)(root, work, rel)
        return
    failed = False
    for rel in sys.argv[3:]:
        errors, warnings = verify(root, rel)
        failed |= bool(errors)
        print(f"{'FAIL' if errors else 'OK  '} {rel}: {len(errors)} errors, {len(warnings)} warnings")
        for line in errors:
            print(f"  ERROR {line}")
        for line in warnings:
            print(f"  warn  {line}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
