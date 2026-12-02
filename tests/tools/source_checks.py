"""
Source-fidelity checks used by the fixture tests.

- `math_fidelity` compares the math in a normalized Markdown excerpt with the TeX
  source range it names and reports each source formula that did not survive, with
  its line locator. It reads `\\(...\\)`, `\\[...\\]`, `$...$`, `$$...$$`, and
  `equation` environments, and ignores TeX comments and `\\label`. This catches
  OCR-style substitutions in fragile equations.
- `resolve_locator` checks that a `path#Lx-Ly` locator resolves inside a retained
  source copy, and reports a malformed line locator such as `path#L10-20`.
- `resolve_labeled` checks that the TeX label in a `label (Lx-Ly)` locator is in range.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

LOCATOR_RE = re.compile(r"^(?P<path>[^#\s]+)#L(?P<start>\d+)(?:-L(?P<end>\d+))?$")
# Anything that tries to be a line locator, so a malformed one is reported, not skipped.
LINE_LOCATOR_HINT_RE = re.compile(r"#L\d")
SOURCE_COMMENT_RE = re.compile(r"<!--\s*source:\s*(?P<source_id>\S+)\s+(?P<locator>\S+)\s*-->")
MATH_RE = re.compile(
    r"\\\((?P<paren>.+?)\\\)"
    r"|\\\[(?P<bracket>.+?)\\\]"
    r"|(?<!\\)\$\$(?P<display>.+?)(?<!\\)\$\$"
    r"|(?<!\\)\$(?P<inline>.+?)(?<!\\)\$"
    r"|\\begin\{(?P<env>equation\*?)\}(?P<equation>.+?)\\end\{(?P=env)\}",
    re.DOTALL,
)
MATH_GROUPS = ("paren", "bracket", "display", "inline", "equation")
TEX_COMMENT_RE = re.compile(r"(?<!\\)%.*")
# The label starts at a word boundary, so `Thm:Main` is not read as `hm:Main`.
LINE_LABEL_RE = re.compile(
    r"(?<![\w.:-])(?P<label>[A-Za-z]+:[\w.:-]+)\s*\(L(?P<start>\d+)-L(?P<end>\d+)\)"
)


@dataclass(frozen=True)
class Locator:
    path: str
    start: int
    end: int


def parse_locator(text: str) -> Locator | None:
    m = LOCATOR_RE.match(text.strip())
    if not m:
        return None
    start = int(m["start"])
    return Locator(m["path"], start, int(m["end"] or start))


def norm_math(s: str) -> str:
    s = re.sub(r"\\label\{[^}]*\}|\\(?:begin|end)\{equation\*?\}", "", s)
    s = re.sub(r"\s+", "", s)
    return s.rstrip(",.;")


def math_spans(text: str) -> list[tuple[int, str]]:
    """Normalized math spans in `text`, with the 0-based offset where each starts."""
    out: list[tuple[int, str]] = []
    for m in MATH_RE.finditer(text):
        body = next(m[g] for g in MATH_GROUPS if m[g] is not None)
        out.append((m.start(), norm_math(body)))
    return out


def tex_math(lines: list[str], start: int, end: int) -> list[tuple[int, str]]:
    """Math spans in lines [start, end] (1-based), with the line where each starts."""
    chunk = "\n".join(TEX_COMMENT_RE.sub("", ln) for ln in lines[start - 1 : end])
    return [(start + chunk.count("\n", 0, at), body) for at, body in math_spans(chunk)]


def md_math(text: str) -> set[str]:
    return {body for _, body in math_spans(text)}


def out_of_range(loc: Locator, n: int) -> list[str]:
    if 1 <= loc.start <= loc.end <= n:
        return []
    return [f"{loc.path}#L{loc.start}-L{loc.end}: range is outside the file's {n} lines"]


def math_fidelity(normalized: Path, source_root: Path) -> list[str]:
    """Report source formulas missing from a normalized excerpt."""
    text = normalized.read_text(encoding="utf-8")
    m = SOURCE_COMMENT_RE.search(text)
    if not m:
        return [f"{normalized.name}: no <!-- source: ID path#Lx-Ly --> comment"]
    loc = parse_locator(m["locator"])
    if loc is None:
        return [f"{normalized.name}: unreadable locator {m['locator']}"]
    source = source_root / loc.path
    if not source.is_file():
        return [f"{normalized.name}: {loc.path} is not retained"]
    lines = source.read_text(encoding="utf-8").splitlines()
    if bad := out_of_range(loc, len(lines)):
        return bad
    have = md_math(text)
    problems = []
    for line, formula in tex_math(lines, loc.start, loc.end):
        if formula not in have:
            problems.append(f"{loc.path}#L{line}: formula {formula!r} is missing or altered")
    return problems


def resolve_locator(locator: str, source_root: Path, local_path: str | None) -> list[str]:
    """Check a line locator against a retained source copy."""
    loc = parse_locator(locator)
    if loc is None:
        if LINE_LOCATOR_HINT_RE.search(locator):
            return [f"{locator}: malformed line locator; use path#L10 or path#L10-L20"]
        return []  # Not a line locator; nothing to resolve mechanically.
    if local_path and not local_path.endswith(loc.path):
        return [f"{locator}: path does not match the source's retained copy {local_path}"]
    path = source_root / loc.path
    if not path.is_file():
        return [f"{locator}: {loc.path} is not retained"]
    n = len(path.read_text(encoding="utf-8").splitlines())
    if not 1 <= loc.start <= loc.end <= n:
        return [f"{locator}: range is outside the file's {n} lines"]
    return []


def resolve_labeled(locator: str, source_file: Path) -> list[str]:
    """Check a `label (Lx-Ly)` locator: the TeX label must appear in that range."""
    m = LINE_LABEL_RE.search(locator)
    if not m:
        return []
    lines = source_file.read_text(encoding="utf-8").splitlines()
    start, end = int(m["start"]), int(m["end"])
    if not 1 <= start <= end <= len(lines):
        return [f"{locator}: range is outside the file's {len(lines)} lines"]
    span = "\n".join(lines[start - 1 : end])
    if f"\\label{{{m['label']}}}" not in span:
        return [f"{locator}: \\label{{{m['label']}}} is not in lines {start}-{end}"]
    return []
