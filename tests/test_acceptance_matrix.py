"""
Structure checks for docs/acceptance-matrix.md.

The matrix is a hand-maintained record of the plan's 22 acceptance gates. These tests
keep it from rotting silently: every gate is present in plan order with an allowed
status and an entry for each evidence class, the summary tables agree with the gate
sections, every cited `file::function` still exists, and every relative link resolves.
They cannot tell whether a recorded status is still true.
"""

from __future__ import annotations

import ast
import re
from functools import cache
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
MATRIX = REPO / "docs" / "acceptance-matrix.md"

# The gate names in the plan's Testing Strategy table, in order (plan L1032-L1053 at
# jlevy/thinking 72f1747, the pin in tests/tools/reviewed_copy.py). Gate n is on plan
# line 1031 + n.
PLAN_COMMIT = "72f174710f53b79d5505b7a32a261c66ca357631"
GATES = [
    "Source fidelity",
    "Evidence and contracts",
    "Glossary definitions",
    "Repository inputs",
    "Lean verification and correspondence",
    "Clarification and release checks",
    "Adversarial review",
    "Portable skill package",
    "FAQ selection, evidence, and status",
    "Reader and author tasks",
    "Final citation and cross-reference audit",
    "Parallel citation validation",
    "Transfer from the Squares cases",
    "First visit and return navigation",
    "Paired newcomer and expert reads",
    "Recipe selection",
    "Revision",
    "Structure and reasoning",
    "Visual judgment and intake",
    "Publishing",
    "Optional feature cost",
    "Repeatability",
]
STATUSES = ("satisfied", "partial", "absent", "deferred")
ENTRIES = ("Deterministic checks", "Model runs", "Host discovery", "Human review", "Missing")

GATE_HEADING = re.compile(r"^### Gate (\d+): (.+)$", re.MULTILINE)
STATUS = re.compile(r"^\*\*Status:\*\* (\S+)$", re.MULTILINE)
NODE_ID = re.compile(r"`((?:tests|skills|devtools)/[\w./-]+\.py)::(\w+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)")
SUMMARY_ROW = re.compile(r"^\| (\w+) \| ([^|]+) \| (\d+) \|$", re.MULTILINE)
GLANCE_ROW = re.compile(r"^\| (\d+) \| ([^|]+) \| (\w+) \|", re.MULTILINE)


@cache
def text() -> str:
    return MATRIX.read_text(encoding="utf-8")


@cache
def sections() -> dict[int, tuple[str, str]]:
    """Map each gate number to its heading name and section body."""
    found: dict[int, tuple[str, str]] = {}
    matches = list(GATE_HEADING.finditer(text()))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text())
        body = text()[m.end() : end].split("\n## ", 1)[0]
        found[int(m.group(1))] = (m.group(2), body)
    return found


def status_of(n: int) -> str:
    m = STATUS.search(sections()[n][1])
    assert m, f"gate {n} has no **Status:** line"
    return m.group(1)


def gate_numbers(spec: str) -> list[int]:
    """Expand a summary cell such as `1-12, 14-20, 22` or `none`."""
    if spec.strip() == "none":
        return []
    numbers: list[int] = []
    for part in spec.split(","):
        lo, _, hi = part.strip().partition("-")
        numbers += range(int(lo), int(hi or lo) + 1)
    return numbers


def test_every_gate_is_present_in_plan_order() -> None:
    names = [(n, name.casefold()) for n, (name, _) in sorted(sections().items())]
    assert names == [(i + 1, g.casefold()) for i, g in enumerate(GATES)]


@pytest.mark.parametrize("n", range(1, len(GATES) + 1))
def test_gate_has_criterion_status_and_every_evidence_entry(n: int) -> None:
    body, line = sections()[n][1], 1031 + n
    # Formatting lowercases reference labels, so match them without case.
    cite = rf"^> \[Plan L{line}\]\[L{line}\]$"
    assert re.search(cite, body, re.MULTILINE | re.IGNORECASE), f"gate {n} cites no plan L{line}"
    target = rf"^\[L{line}\]: https://github\.com/jlevy/thinking/blob/{PLAN_COMMIT}/\S+#L{line}$"
    assert re.search(target, text(), re.MULTILINE | re.IGNORECASE), f"no link to plan L{line}"
    assert status_of(n) in STATUSES
    for entry in ENTRIES:
        m = re.search(rf"^- \*\*{entry}:\*\*\s+\S", body, re.MULTILINE)
        assert m, f"gate {n} has no {entry} entry, or it is empty"
    if status_of(n) == "deferred":
        assert "KPress v0.4.0" in body, f"gate {n} is deferred without naming KPress v0.4.0"


def test_summary_tables_match_the_gate_sections() -> None:
    summary = text().split("\n## Summary\n", 1)[1].split("\n### ", 1)[0]
    rows = {m.group(1): m for m in SUMMARY_ROW.finditer(summary)}
    assert sorted(rows) == sorted(STATUSES)
    for status, m in rows.items():
        expected = [n for n in sections() if status_of(n) == status]
        assert gate_numbers(m.group(2)) == expected, status
        assert int(m.group(3)) == len(expected), status
    glance = {int(m.group(1)): m.group(3) for m in GLANCE_ROW.finditer(summary)}
    assert glance == {n: status_of(n) for n in sections()}


@cache
def functions(path: Path) -> frozenset[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return frozenset(
        node.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    )


def test_cited_functions_exist() -> None:
    cited = set(NODE_ID.findall(text()))
    assert cited, "the matrix cites no file::function"
    missing = [
        f"{path}::{name}"
        for path, name in sorted(cited)
        if not (REPO / path).is_file() or name not in functions(REPO / path)
    ]
    assert missing == []


def test_relative_links_resolve() -> None:
    targets = {t for t in LINK.findall(text()) if not re.match(r"^[a-z]+:|^#", t)}
    assert targets, "the matrix has no relative links"
    broken = [t for t in sorted(targets) if not (MATRIX.parent / t.split("#")[0]).exists()]
    assert broken == []
