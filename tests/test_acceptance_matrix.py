"""
Structure checks for docs/acceptance-matrix.md.

The matrix is a hand-maintained record of the plan's 22 acceptance gates. Each gate has
a clause table that assigns every clause to automated tests or to a person's manual
review (docs/manual-review-runbook.md), with a state per clause. These tests keep the
matrix from rotting silently: every gate is present in plan order; its status,
verified-by, and sign-off values are allowed and follow from its clause table; it has an
entry for each track it uses; the summary tables agree with the gate sections; manual
clauses cite runbook cases that exist, and each case lists the gates that cite it;
signed-off clauses link a results log; cited `file::function` names exist; and relative
links resolve.

They check structure only. They cannot tell whether a recorded state is still true, and
they never judge the content of a review.
"""

from __future__ import annotations

import ast
import re
from functools import cache
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
MATRIX = REPO / "docs" / "acceptance-matrix.md"
RUNBOOK = REPO / "docs" / "manual-review-runbook.md"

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
VERIFIED_BY = ("automated", "manual", "both")
SIGN_OFF = ("none", "some", "all", "n/a")
# A clause's allowed states, by the track that verifies it. `none` marks a clause that
# only assigns ownership; it does not count toward status.
CLAUSE_STATES = {
    "automated": ("tested", "partly tested", "not tested", "deferred"),
    "manual": ("not signed off", "signed off", "not met"),
    "none": ("ownership only",),
}
DONE = ("tested", "signed off")
SHOWN = ("tested", "partly tested", "signed off")
JUDGED = ("signed off", "not met")
ENTRIES = (
    "Automated tests",
    "Manual review",
    "Observed in the pilot",
    "Observed in host checks",
    "Missing",
)

GATE_HEADING = re.compile(r"^### Gate (\d+): (.+)$", re.MULTILINE)
GATE_LINE = re.compile(
    r"^\*\*Status:\*\* (\S+) · \*\*Verified by:\*\* (\S+) · \*\*Manual sign-off:\*\* (\S+)$",
    re.MULTILINE,
)
ENTRY = re.compile(r"^- \*\*([^*]+):\*\*(\s+\S)?", re.MULTILINE)
NODE_ID = re.compile(r"`((?:tests|skills|devtools)/[\w./-]+\.py)::(\w+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)")
CASE_ID = re.compile(r"\b[MRP]\d+\b")
RUNBOOK_CASE = re.compile(r"^### ([MRP]\d+): ", re.MULTILINE)
# A runbook case heading, then its "**Gates:** 15 (...), 10 (...)" paragraph.
RUNBOOK_GATES = re.compile(
    r"^### ([MRP]\d+): [^\n]*\n\n\*\*Gates:\*\* (.*?)\n\n", re.MULTILINE | re.DOTALL
)
LOG_LINK = re.compile(r"\]\((manual-reviews/[^)\s#]+\.md)\)")
SUMMARY_ROW = re.compile(r"^\| ([\w ]+?) \| ([^|]+) \| (\d+) \|$", re.MULTILINE)
GLANCE_ROW = re.compile(r"^\| (\d+) \| [^|]+ \| (\w+) \| (\w+) \| ([\w/]+) \|", re.MULTILINE)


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


def gate_line(n: int) -> tuple[str, str, str]:
    """The gate's (status, verified by, manual sign-off)."""
    m = GATE_LINE.search(sections()[n][1])
    assert m, f"gate {n} has no **Status:** · **Verified by:** · **Manual sign-off:** line"
    return m.group(1), m.group(2), m.group(3)


def status_of(n: int) -> str:
    return gate_line(n)[0]


@cache
def clauses(n: int) -> tuple[tuple[str, str, str, str], ...]:
    """The gate's clause table rows as (clause, verified by, state, case or bead)."""
    rows: list[tuple[str, str, str, str]] = []
    lines = [ln for ln in sections()[n][1].splitlines() if ln.startswith("| ")]
    assert lines, f"gate {n} has no clause table"
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    assert header == ["Clause", "Verified by", "State", "Case or bead"], f"gate {n}: {header}"
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        assert len(cells) == 4, f"gate {n}: a clause row needs 4 cells: {line}"
        rows.append((cells[0], cells[1], cells[2], cells[3]))
    return tuple(rows)


def counted(n: int) -> list[tuple[str, str, str, str]]:
    return [row for row in clauses(n) if row[1] != "none"]


def derived_status(n: int) -> str:
    states = [state for _, _, state, _ in counted(n)]
    if all(s in DONE for s in states):
        return "satisfied"
    if all(s in DONE or s == "deferred" for s in states):
        return "deferred"
    if any(s in SHOWN for s in states):
        return "partial"
    return "absent"


def derived_verified_by(n: int) -> str:
    tracks = {track for _, track, _, _ in counted(n)}
    return "both" if tracks == {"automated", "manual"} else tracks.pop()


def derived_sign_off(n: int) -> str:
    manual = [state for _, track, state, _ in clauses(n) if track == "manual"]
    if not manual:
        return "n/a"
    judged = sum(s in JUDGED for s in manual)
    return "none" if judged == 0 else "all" if judged == len(manual) else "some"


def entries(n: int) -> dict[str, bool]:
    """Map each entry label in the gate to whether it has content."""
    return {m.group(1): m.group(2) is not None for m in ENTRY.finditer(sections()[n][1])}


def gate_numbers(spec: str) -> list[int]:
    """Expand a summary cell such as `1-12, 14-20, 22` or `none`."""
    if spec.strip() == "none":
        return []
    numbers: list[int] = []
    for part in spec.split(","):
        lo, _, hi = part.strip().partition("-")
        numbers += range(int(lo), int(hi or lo) + 1)
    return numbers


@cache
def runbook_cases() -> frozenset[str]:
    return frozenset(RUNBOOK_CASE.findall(RUNBOOK.read_text(encoding="utf-8")))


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
    status, verified_by, sign_off = gate_line(n)
    assert status in STATUSES, f"gate {n}: status {status!r}"
    assert verified_by in VERIFIED_BY, f"gate {n}: verified by {verified_by!r}"
    assert sign_off in SIGN_OFF, f"gate {n}: manual sign-off {sign_off!r}"
    found = entries(n)
    unknown = sorted(set(found) - set(ENTRIES))
    assert unknown == [], f"gate {n} has entries outside {ENTRIES}: {unknown}"
    empty = sorted(label for label, has_text in found.items() if not has_text)
    assert empty == [], f"gate {n} has empty entries: {empty}"
    tracks = {track for _, track, _, _ in clauses(n)}
    if "automated" in tracks:
        assert "Automated tests" in found, f"gate {n} has automated clauses but no entry"
    if "manual" in tracks:
        assert "Manual review" in found, f"gate {n} has manual clauses but no entry"
    if status != "satisfied":
        assert "Missing" in found, f"gate {n} is {status} but has no Missing entry"


@pytest.mark.parametrize("n", range(1, len(GATES) + 1))
def test_clause_table_uses_allowed_values(n: int) -> None:
    assert counted(n), f"gate {n} has no clause that counts toward status"
    for clause, track, state, _ in clauses(n):
        assert track in CLAUSE_STATES, f"gate {n}, {clause!r}: verified by {track!r}"
        assert state in CLAUSE_STATES[track], f"gate {n}, {clause!r}: {track} state {state!r}"


@pytest.mark.parametrize("n", range(1, len(GATES) + 1))
def test_gate_line_agrees_with_its_clauses(n: int) -> None:
    status, verified_by, sign_off = gate_line(n)
    assert status == derived_status(n), f"gate {n}: clauses give {derived_status(n)}"
    assert verified_by == derived_verified_by(n), f"gate {n}: clauses give {derived_verified_by(n)}"
    assert sign_off == derived_sign_off(n), f"gate {n}: clauses give {derived_sign_off(n)}"
    if any(state == "deferred" for _, _, state, _ in clauses(n)):
        assert "KPress v0.4.0" in sections()[n][1], f"gate {n} defers without naming KPress v0.4.0"


@pytest.mark.parametrize("n", range(1, len(GATES) + 1))
def test_manual_clauses_cite_existing_runbook_cases(n: int) -> None:
    for clause, track, _, ref in clauses(n):
        if track != "manual":
            continue
        cited = CASE_ID.findall(ref)
        assert cited, f"gate {n}, {clause!r}: a manual clause names no runbook case"
        missing = sorted(set(cited) - runbook_cases())
        assert missing == [], f"gate {n}, {clause!r}: no runbook case {missing}"


def test_runbook_cases_list_the_gates_that_cite_them() -> None:
    cited: dict[str, set[int]] = {}
    for n in sections():
        for _, track, _, ref in clauses(n):
            if track == "manual":
                for case in CASE_ID.findall(ref):
                    cited.setdefault(case, set()).add(n)
    listed: dict[str, set[int]] = {}
    for m in RUNBOOK_GATES.finditer(RUNBOOK.read_text(encoding="utf-8")):
        gates = re.sub(r"\([^)]*\)", "", m.group(2))
        listed[m.group(1)] = {int(g) for g in re.findall(r"(?<![\w.])\d+(?![\w.])", gates)}
    assert sorted(listed) == sorted(runbook_cases()), "a runbook case has no **Gates:** line"
    mismatched = {
        case: f"runbook lists gates {sorted(listed.get(case, ()))}, "
        f"the matrix cites it from {sorted(cited.get(case, ()))}"
        for case in sorted(set(cited) | set(listed))
        if listed.get(case, set()) != cited.get(case, set())
    }
    assert mismatched == {}, mismatched


@pytest.mark.parametrize("n", range(1, len(GATES) + 1))
def test_signed_off_clauses_link_a_results_log(n: int) -> None:
    judged = [clause for clause, _, state, _ in clauses(n) if state in JUDGED]
    if not judged:
        return
    logs = LOG_LINK.findall(sections()[n][1])
    assert logs, f"gate {n}: {judged} have a signed-off judgment but the gate links no log"
    missing = [log for log in logs if not (MATRIX.parent / log).is_file()]
    assert missing == [], f"gate {n} links missing results logs: {missing}"


def test_summary_tables_match_the_gate_sections() -> None:
    summary = text().split("\n## Summary\n", 1)[1].split("\n### ", 1)[0]
    rows = {m.group(1): m for m in SUMMARY_ROW.finditer(summary)}
    assert sorted(rows) == sorted(STATUSES + VERIFIED_BY)
    for status in STATUSES:
        expected = [n for n in sections() if status_of(n) == status]
        assert gate_numbers(rows[status].group(2)) == expected, status
        assert int(rows[status].group(3)) == len(expected), status
    for verified_by in VERIFIED_BY:
        expected = [n for n in sections() if gate_line(n)[1] == verified_by]
        assert gate_numbers(rows[verified_by].group(2)) == expected, verified_by
        assert int(rows[verified_by].group(3)) == len(expected), verified_by
    glance = {int(m.group(1)): m.group(2, 3, 4) for m in GLANCE_ROW.finditer(summary)}
    expected_glance = {n: (v, s, o) for n in sections() for s, v, o in [gate_line(n)]}
    assert glance == expected_glance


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


def broken_relative_links(doc: Path) -> tuple[int, list[str]]:
    content = doc.read_text(encoding="utf-8")
    targets = {t for t in LINK.findall(content) if not re.match(r"^[a-z]+:|^#", t)}
    broken = [t for t in sorted(targets) if not (doc.parent / t.split("#")[0]).exists()]
    return len(targets), broken


def test_relative_links_resolve() -> None:
    count, broken = broken_relative_links(MATRIX)
    assert count, "the matrix has no relative links"
    assert broken == []


def test_runbook_relative_links_resolve() -> None:
    count, broken = broken_relative_links(RUNBOOK)
    assert count, "the runbook has no relative links"
    assert broken == []
