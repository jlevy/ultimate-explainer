"""
Source-fidelity checks used by the fixture tests.

- `math_fidelity` compares the math in a normalized Markdown excerpt with the TeX
  source range it names and reports each source formula that did not survive, with
  its line locator. This catches OCR-style substitutions in fragile equations.
- `resolve_locator` checks that a `path#Lx-Ly` locator resolves inside a retained
  source copy and, when the record names a TeX label, that the label is in range.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

LOCATOR_RE = re.compile(r"^(?P<path>[^#\s]+)#L(?P<start>\d+)(?:-L(?P<end>\d+))?$")
SOURCE_COMMENT_RE = re.compile(r"<!--\s*source:\s*(?P<source_id>\S+)\s+(?P<locator>\S+)\s*-->")
TEX_MATH_RE = re.compile(r"\\\((.+?)\\\)|\\\[(.+?)\\\]", re.DOTALL)
MD_MATH_RE = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.DOTALL)
LINE_LABEL_RE = re.compile(r"(?P<label>[a-z]+:[A-Za-z0-9-]+)\s*\(L(?P<start>\d+)-L(?P<end>\d+)\)")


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
    s = re.sub(r"\s+", "", s)
    return s.rstrip(",.;")


def tex_math(lines: list[str], start: int, end: int) -> list[tuple[int, str]]:
    """Math spans in lines [start, end] (1-based), with the line where each starts."""
    chunk = "\n".join(lines[start - 1 : end])
    out: list[tuple[int, str]] = []
    for m in TEX_MATH_RE.finditer(chunk):
        body = m.group(1) if m.group(1) is not None else m.group(2)
        line = start + chunk.count("\n", 0, m.start())
        out.append((line, norm_math(body)))
    return out


def md_math(text: str) -> set[str]:
    return {norm_math(m.group(1) or m.group(2)) for m in MD_MATH_RE.finditer(text)}


def math_fidelity(normalized: Path, source_root: Path) -> list[str]:
    """Report source formulas missing from a normalized excerpt."""
    text = normalized.read_text(encoding="utf-8")
    m = SOURCE_COMMENT_RE.search(text)
    if not m:
        return [f"{normalized.name}: no <!-- source: ID path#Lx-Ly --> comment"]
    loc = parse_locator(m["locator"])
    if loc is None:
        return [f"{normalized.name}: unreadable locator {m['locator']}"]
    lines = (source_root / loc.path).read_text(encoding="utf-8").splitlines()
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
    span = "\n".join(lines[start - 1 : end])
    if f"\\label{{{m['label']}}}" not in span:
        return [f"{locator}: \\label{{{m['label']}}} is not in lines {start}-{end}"]
    return []
