#!/usr/bin/env python3
"""
Structural checks for the installable `ultimate-explainer` skill bundle.

Checks Agent Skills frontmatter, the expected file set, exact parity of the reviewed
skill copy, relative links and anchors, reachability of every reference from
`SKILL.md`, package boundaries, and the bundled license.

Uses only the Python standard library so it can run against a copied or installed
bundle without the maintainer environment:

    python3 tests/check_bundle.py skills/ultimate-explainer
    python3 tests/check_bundle.py ~/project/.claude/skills/ultimate-explainer --installed

Exit status is 0 when every check passes and 1 otherwise.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import unicodedata
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
REVIEWED_COPY_SUMS = TESTS_DIR / "reviewed-copy" / "sha256sums.txt"
PACKAGE_FILES = TESTS_DIR / "package-files.txt"

SKILL_NAME = "ultimate-explainer"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Agent Skills specification: https://agentskills.io/specification
ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MAX_SKILL_LINES = 500

# Reachability starts here and follows relative links between bundle files.
ENTRY_POINT = "SKILL.md"
# Bundle files that must be reachable from ENTRY_POINT, as globs relative to the bundle.
# The link graph already records linked files of any type, so another directory only
# needs another pattern here.
MUST_BE_REACHABLE = ("references/*.md",)

# Files that belong to maintainer tooling or local state, never to the installable bundle.
FORBIDDEN_PARTS = {"__pycache__", ".git", ".tbd", "node_modules", ".venv", "tests"}
FORBIDDEN_SUFFIXES = {".pyc", ".orig", ".rej", ".bak", ".swp"}

# Markdown link syntax, matched within one paragraph at a time so link text and titles
# may wrap across lines but never across a blank line or a code fence. Covers inline
# links and images, `[text](dest "title")` and `![alt](dest 'title')`, and reference
# definitions, `[label]: dest`. Link text is found by balancing brackets (see
# `links_in`); these patterns match what follows it. A destination is
# `<angle-bracketed>` (spaces allowed) or bare with balanced parentheses. A title is in
# double quotes, single quotes, or parentheses.
_LINK_DEST = (
    r"(?:<(?P<angle>(?:[^<>\n\\]|\\.)*)>"
    r"|(?P<bare>(?!<)(?:[^\s()\\]|\\.|\((?:[^\s()\\]|\\.)*\))+))"
)
_LINK_TITLE = r"(?:\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|\((?:[^()\\]|\\.)*\))"
INLINE_DEST_RE = re.compile(rf"\(\s*{_LINK_DEST}?(?:\s+{_LINK_TITLE})?\s*\)", re.DOTALL)
# `[^...]:` is a footnote, not a link reference definition.
LINK_DEF_RE = re.compile(
    rf"^[ \t]*(?:>[ \t]*)*\[(?!\^)(?:[^\[\]\\]|\\.)+\]:\s*{_LINK_DEST}(?:\s+{_LINK_TITLE})?[ \t]*$",
    re.MULTILINE | re.DOTALL,
)
# A code span closes on a backtick run of exactly its opening length.
CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)", re.DOTALL)
ESCAPE_RE = re.compile(r"\\([!-/:-@\[-`{-~])")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
# A YAML block scalar header: `|` (literal) or `>` (folded), then an optional
# indentation digit and chomping indicator in either order, then an optional comment.
BLOCK_SCALAR_RE = re.compile(r"^([|>])([1-9]?)([+-]?)([1-9]?)\s*(?:#.*)?$")


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    checks: list[str] = field(default_factory=list)

    def check(self, name: str, problems: list[str]) -> None:
        self.checks.append(name)
        self.errors.extend(f"{name}: {p}" for p in problems)

    @property
    def ok(self) -> bool:
        return not self.errors


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fold_lines(lines: list[str]) -> str:
    """
    Join lines as YAML folding does: a line break between two lines becomes a space, and
    each empty line becomes a newline. Breaks next to more-indented lines are kept.
    Trailing empty lines are dropped.
    """
    out: list[str] = []
    blank = 0
    prev_more = False
    for line in lines:
        if not line:
            blank += 1
            continue
        more = line[0] in " \t"
        if out:
            joint = blank + (1 if more or prev_more else 0)
            out.append("\n" * joint if joint else " ")
        else:
            out.append("\n" * blank)
        out.append(line)
        blank = 0
        prev_more = more
    return "".join(out)


def block_scalar(header: re.Match[str], lines: list[str]) -> str:
    """The value of a top-level YAML `|` or `>` block scalar with the given content lines."""
    style, digit, chomp = header.group(1), header.group(2) or header.group(4), header.group(3)
    if digit:
        indent = int(digit)
    else:
        first = next((ln for ln in lines if ln.strip()), "")
        indent = len(first) - len(first.lstrip(" "))
    content: list[str] = []
    for ln in lines:
        if not ln.strip():
            content.append("")
        elif ln[:indent].strip():
            # Less indented than the content (invalid YAML): keep its text anyway.
            content.append(ln.lstrip())
        else:
            content.append(ln[indent:])
    end = len(content)
    while end and not content[end - 1]:
        end -= 1
    if not end:
        return ""
    text = "\n".join(content[:end]) if style == "|" else fold_lines(content[:end])
    if chomp == "-":
        return text
    if chomp == "+":
        return text + "\n" * (1 + len(content) - end)
    return text + "\n"


def parse_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    """
    Parse the top-level `key: value` frontmatter used by `SKILL.md`.

    Scalars are read as YAML reads them, closely enough for the length limits: `|` and
    `>` block scalars are literal or folded, and plain or quoted values may continue on
    indented lines. A key with nested content (a mapping or list) gets an empty value,
    so unknown-key checks still work without a YAML dependency.
    """
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    lines = text[4:end].splitlines()
    body = text[end + 5 :]
    fields: dict[str, str] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            return None
        # Blank and indented lines that follow belong to this key.
        start = i
        while i < len(lines) and (not lines[i].strip() or lines[i].startswith((" ", "\t"))):
            i += 1
        value = value.strip()
        header = BLOCK_SCALAR_RE.match(value)
        if header:
            fields[key.strip()] = block_scalar(header, lines[start:i])
        elif value:
            continued = [value, *(ln.strip() for ln in lines[start:i])]
            fields[key.strip()] = fold_lines(continued).strip("'\"")
        else:
            fields[key.strip()] = ""
    return fields, body


def github_slug(heading: str) -> str:
    """Approximate GitHub's heading anchor algorithm."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = unicodedata.normalize("NFC", text).lower()
    text = "".join(ch for ch in text if ch.isalnum() or ch in " -_")
    return text.replace(" ", "-")


def code_lines(path: Path) -> list[tuple[int, str]]:
    """
    Lines outside fenced code blocks, with 1-based numbers.

    A fence closes only with the same character and at least the opening length, so a
    `~~~` block can contain ``` lines (as the reviewed plan's blocks do).
    """
    out: list[tuple[int, str]] = []
    fence: str | None = None
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)
            if fence is None:
                fence = marker
                continue
            if (
                marker[0] == fence[0]
                and len(marker) >= len(fence)
                and not line.strip()[len(marker) :]
            ):
                fence = None
                continue
        if fence is None:
            out.append((lineno, line))
    return out


def anchors_for(path: Path) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in code_lines(path):
        m = HEADING_RE.match(line)
        if not m:
            continue
        slug = github_slug(m.group(2))
        n = counts.get(slug, 0)
        anchors.add(slug if n == 0 else f"{slug}-{n}")
        counts[slug] = n + 1
    return anchors


def paragraphs(path: Path) -> list[tuple[int, str]]:
    """
    Runs of non-blank lines outside fenced code, each with its first line number.

    Fenced lines count as blank, so a paragraph never spans a fence.
    """
    kept = dict(code_lines(path))
    out: list[tuple[int, str]] = []
    run: list[str] = []
    for lineno in range(1, max(kept, default=0) + 2):
        line = kept.get(lineno, "")
        if line.strip():
            run.append(line)
            continue
        if run:
            out.append((lineno - len(run), "\n".join(run)))
            run = []
    return out


def _escaped(text: str, pos: int) -> bool:
    """Whether an odd run of backslashes escapes the character at `pos`."""
    run = len(text[:pos]) - len(text[:pos].rstrip("\\"))
    return run % 2 == 1


def _closing_bracket(text: str, start: int) -> int:
    """Index of the `]` that balances the `[` at `start`, or -1."""
    depth = 0
    i = start
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def _link_target(m: re.Match[str]) -> str:
    angle = m.group("angle")
    target = angle if angle is not None else (m.group("bare") or "")
    return ESCAPE_RE.sub(r"\1", target)


def links_in(path: Path) -> list[tuple[int, str]]:
    """Link and image destinations outside code, with the line where each link starts."""
    found: list[tuple[int, str]] = []
    for first, text in paragraphs(path):
        # Blank out code spans, keeping offsets, so example syntax is not read as a link.
        text = CODE_SPAN_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
        hits = [(m.start(), _link_target(m)) for m in LINK_DEF_RE.finditer(text)]
        # Try every unescaped `[`, not only those after the last link, so an image inside
        # link text (`[![alt](img.png)](page.md)`) is found too.
        pos = text.find("[")
        while pos >= 0:
            close = -1 if _escaped(text, pos) else _closing_bracket(text, pos)
            m = INLINE_DEST_RE.match(text, close + 1) if close >= 0 else None
            if m:
                hits.append((pos, _link_target(m)))
            pos = text.find("[", pos + 1)
        found.extend(
            (first + text.count("\n", 0, start), target) for start, target in sorted(hits) if target
        )
    return found


def is_external(target: str) -> bool:
    return bool(re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE))


def bundle_files(bundle: Path) -> list[str]:
    return sorted(p.relative_to(bundle).as_posix() for p in bundle.rglob("*") if p.is_file())


def read_manifest(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]


def check_frontmatter(bundle: Path) -> list[str]:
    skill = bundle / "SKILL.md"
    if not skill.is_file():
        return ["SKILL.md is missing"]
    text = skill.read_text(encoding="utf-8")
    parsed = parse_frontmatter(text)
    if parsed is None:
        return ["SKILL.md has no parseable YAML frontmatter"]
    fields, body = parsed
    problems: list[str] = []
    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name:
        problems.append("frontmatter `name` is required")
    elif not NAME_RE.match(name) or len(name) > MAX_NAME:
        problems.append(f"frontmatter `name` {name!r} is not a valid skill name")
    elif name != bundle.name:
        problems.append(f"frontmatter `name` {name!r} does not match directory {bundle.name!r}")
    if name and name != SKILL_NAME:
        problems.append(f"frontmatter `name` is {name!r}, expected {SKILL_NAME!r}")
    if not description:
        problems.append("frontmatter `description` is required")
    elif len(description) > MAX_DESCRIPTION:
        problems.append(f"`description` has {len(description)} characters (max {MAX_DESCRIPTION})")
    unknown = sorted(set(fields) - ALLOWED_FRONTMATTER_KEYS)
    if unknown:
        problems.append(f"unknown frontmatter keys: {', '.join(unknown)}")
    if len(text.splitlines()) > MAX_SKILL_LINES:
        problems.append(f"SKILL.md exceeds {MAX_SKILL_LINES} lines")
    if not body.strip():
        problems.append("SKILL.md has no body")
    return problems


def check_file_set(bundle: Path) -> list[str]:
    expected = set(read_manifest(PACKAGE_FILES))
    actual = set(bundle_files(bundle))
    problems = [f"missing expected file {p}" for p in sorted(expected - actual)]
    problems += [f"unexpected file {p}" for p in sorted(actual - expected)]
    return problems


def check_reviewed_copy(bundle: Path) -> list[str]:
    problems: list[str] = []
    for line in read_manifest(REVIEWED_COPY_SUMS):
        digest, _, rel = line.partition("  ")
        rel = rel.removeprefix("./")
        path = bundle / rel
        if not path.is_file():
            problems.append(f"reviewed file {rel} is missing")
        elif sha256(path) != digest:
            problems.append(f"{rel} differs from the reviewed copy")
    return problems


def check_boundaries(bundle: Path) -> list[str]:
    problems: list[str] = []
    for rel in bundle_files(bundle):
        parts = rel.split("/")
        if any(p in FORBIDDEN_PARTS for p in parts):
            problems.append(f"{rel} is maintainer or local state, not package content")
        elif any(p.startswith(".") for p in parts):
            problems.append(f"{rel} is a hidden file")
        elif Path(rel).suffix in FORBIDDEN_SUFFIXES:
            problems.append(f"{rel} is a temporary or generated file")
    for path in bundle.rglob("*"):
        if path.is_symlink():
            problems.append(f"{path.relative_to(bundle)} is a symlink")
    return problems


# Each Markdown file in the bundle, mapped to the bundle files its relative links reach.
LinkGraph = dict[str, set[str]]


def check_links(bundle: Path) -> tuple[list[str], LinkGraph]:
    """
    Check relative links and anchors in every Markdown file of the bundle.

    Returns the problems and the link graph. Links to missing files or out of the bundle
    are problems, not edges.
    """
    problems: list[str] = []
    graph: LinkGraph = {}
    anchor_cache: dict[Path, set[str]] = {}
    root = bundle.resolve()
    for md in sorted(bundle.rglob("*.md")):
        rel_md = md.relative_to(bundle).as_posix()
        edges = graph.setdefault(rel_md, set())
        for lineno, target in links_in(md):
            if is_external(target):
                continue
            path_part, _, anchor = (unquote(part) for part in target.partition("#"))
            dest = md if not path_part else (md.parent / path_part)
            dest_resolved = dest.resolve()
            where = f"{rel_md}:{lineno}"
            if root not in dest_resolved.parents and dest_resolved != root:
                problems.append(f"{where} link {target!r} leaves the bundle")
                continue
            if not dest.exists():
                problems.append(f"{where} link {target!r} points to a missing file")
                continue
            if dest.is_file():
                edges.add(dest_resolved.relative_to(root).as_posix())
            if anchor and dest.suffix == ".md":
                anchors = anchor_cache.setdefault(dest, anchors_for(dest))
                if anchor not in anchors:
                    problems.append(f"{where} anchor #{anchor} not found in {dest.name}")
    return problems, graph


def reachable_files(graph: LinkGraph, start: str = ENTRY_POINT) -> set[str]:
    """Bundle files reachable from `start` by following relative links, breadth first."""
    seen = {start}
    queue = deque([start])
    while queue:
        for nxt in sorted(graph.get(queue.popleft(), set()) - seen):
            seen.add(nxt)
            queue.append(nxt)
    return seen


def check_reachability(bundle: Path, graph: LinkGraph) -> list[str]:
    """
    Every required file must be reachable from SKILL.md, so a link from an orphan (even
    to itself or to another orphan) does not count.
    """
    required = {
        p.relative_to(bundle).as_posix()
        for pattern in MUST_BE_REACHABLE
        for p in bundle.glob(pattern)
        if p.is_file()
    }
    reachable = reachable_files(graph)
    return [f"{r} is not reachable from {ENTRY_POINT}" for r in sorted(required - reachable)]


def check_license(bundle: Path, installed: bool) -> list[str]:
    lic = bundle / "LICENSE"
    if not lic.is_file():
        return ["LICENSE is missing from the bundle"]
    text = lic.read_text(encoding="utf-8")
    problems: list[str] = []
    for needle in ("MIT License", "Attribution 4.0 International", "CC BY 4.0"):
        if needle not in text:
            problems.append(f"LICENSE does not mention {needle!r}")
    root_license = REPO_ROOT / "LICENSE"
    if not installed and root_license.is_file() and root_license.read_bytes() != lic.read_bytes():
        problems.append("bundle LICENSE differs from the repository LICENSE")
    return problems


def run_checks(bundle: Path, installed: bool = False) -> Report:
    report = Report()
    report.check("frontmatter", check_frontmatter(bundle))
    report.check("file-set", check_file_set(bundle))
    report.check("reviewed-copy", check_reviewed_copy(bundle))
    report.check("boundaries", check_boundaries(bundle))
    link_problems, graph = check_links(bundle)
    report.check("links", link_problems)
    report.check("reachability", check_reachability(bundle, graph))
    report.check("license", check_license(bundle, installed))
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "bundle",
        nargs="?",
        type=Path,
        default=REPO_ROOT / "skills" / SKILL_NAME,
        help="skill directory to check (default: the repository's bundle)",
    )
    parser.add_argument(
        "--installed",
        action="store_true",
        help="checking a copied install: skip comparison with the repository LICENSE",
    )
    args = parser.parse_args(argv)
    bundle: Path = args.bundle
    if not bundle.is_dir():
        print(f"✘ {bundle} is not a directory", file=sys.stderr)
        return 1
    report = run_checks(bundle, installed=args.installed)
    for err in report.errors:
        print(f"✘ {err}")
    status = "✔︎" if report.ok else "✘"
    print(f"{status} {bundle}: {len(report.checks)} checks, {len(report.errors)} problems")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
