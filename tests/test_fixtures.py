"""
Fixture gates: source fidelity for the Paper 1 slice, observed behavior for the
software-only fixture, and a Lean replay plus revision for the Lean-only fixture.
"""

from __future__ import annotations

import ast
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[1]
FIXTURES = REPO / "tests" / "fixtures"
sys.path.insert(0, str(REPO / "tests" / "tools"))
sys.path.insert(0, str(REPO / "skills" / "ultimate-explainer" / "assets" / "scripts"))

import records  # noqa: E402
import source_checks  # noqa: E402

PAPER1 = FIXTURES / "paper1-slice"
SOFTWARE = FIXTURES / "software-only"
LEAN = FIXTURES / "lean-only"


def items(work: Path, name: str) -> list[dict[str, Any]]:
    key, _ = records.RECORD_FILES[name]
    return records.load_payload(work / name).get(key) or []


# ---- Paper 1 slice: source fidelity ----


def test_paper1_line_locators_resolve() -> None:
    work = PAPER1 / "work"
    local = {s["id"]: s.get("local_path") for s in items(work, "sources.yaml")}
    problems: list[str] = []
    for claim in items(work, "claims.yaml"):
        for ev in claim["evidence"]:
            problems += source_checks.resolve_locator(
                ev["locator"], PAPER1 / "source", local.get(ev["source_id"])
            )
    for chk in items(work, "citation-checks.yaml"):
        problems += source_checks.resolve_locator(
            chk["target_locator"], PAPER1 / "source", local.get(chk.get("source_id"))
        )
    assert problems == []


def test_paper1_labeled_locators_contain_their_labels() -> None:
    work = PAPER1 / "work"
    paths = {
        s["id"]: PAPER1 / s["local_path"]
        for s in items(work, "sources.yaml")
        if s.get("local_path")
    }
    problems: list[str] = []
    for term in items(work, "glossary.yaml"):
        for src in term["sources"]:
            problems += source_checks.resolve_labeled(src["locator"], paths[src["source_id"]])
    for src in items(work, "sources.yaml"):
        for loc in src.get("locators") or []:
            if src["id"] in paths:
                problems += source_checks.resolve_labeled(loc, paths[src["id"]])
    assert problems == []


def test_paper1_normalized_math_matches_source() -> None:
    assert (
        source_checks.math_fidelity(PAPER1 / "normalized" / "hcp-definitions.md", PAPER1 / "source")
        == []
    )


def test_seeded_ocr_equation_defect_is_located(tmp_path: Path) -> None:
    seeded = tmp_path / "hcp-definitions.md"
    text = (PAPER1 / "normalized" / "hcp-definitions.md").read_text(encoding="utf-8")
    seeded.write_text(text.replace("h=h_x(b)", "h=h_x(6)"), encoding="utf-8")
    problems = source_checks.math_fidelity(seeded, PAPER1 / "source")
    assert problems == [
        "papers/paper1/sections/02-harmonic-cochain-problem.tex#L31: formula "
        "'h=h_x(b)\\\\in\\\\mathcalH_x' is missing or altered"
    ]


def test_out_of_range_locator_is_reported() -> None:
    problems = source_checks.resolve_locator(
        "papers/paper1/sections/02-primitives.tex#L180-L400", PAPER1 / "source", None
    )
    assert problems and "outside the file's" in problems[0]


def test_shifted_label_locator_is_reported() -> None:
    tex = PAPER1 / "source" / "papers" / "paper1" / "sections" / "02-harmonic-cochain-problem.tex"
    assert source_checks.resolve_labeled("def:hcp (L39-L46)", tex) == [
        "def:hcp (L39-L46): \\label{def:hcp} is not in lines 39-46"
    ]


def test_paper1_source_notice_is_preserved() -> None:
    notice = (PAPER1 / "source" / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in notice and "what-social-construct" in notice


# ---- Software-only: intended, implemented, and observed behavior ----


def run_ties(root: Path) -> str:
    # -B and PYTHONDONTWRITEBYTECODE keep __pycache__ out of the fixture tree.
    env = {**os.environ, "PYTHONPATH": str(root / "repo" / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    out = subprocess.run(
        [sys.executable, "-B", str(root / "runs" / "sort-ties.py")],
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )
    return out.stdout


def test_recorded_run_reproduces() -> None:
    assert run_ties(SOFTWARE) == (SOFTWARE / "runs" / "sort-ties.out").read_text(encoding="utf-8")


def test_recorded_run_leaves_the_fixture_tree_clean() -> None:
    for stale in list(SOFTWARE.rglob("__pycache__")):
        shutil.rmtree(stale)  # Left by an earlier run that wrote bytecode.
    before = set(SOFTWARE.rglob("*"))
    run_ties(SOFTWARE)
    assert set(SOFTWARE.rglob("*")) == before


def test_observed_behavior_contradicts_the_guide() -> None:
    guide = (SOFTWARE / "repo" / "docs" / "guide.md").read_text(encoding="utf-8")
    assert "ignoring case" in guide
    observed = ast.literal_eval(run_ties(SOFTWARE))
    assert observed[0] == 4, "uppercase 'B' sorts first, so ordering is case-sensitive"
    findings = {f["id"]: f for f in items(SOFTWARE / "work", "findings.yaml")}
    assert findings["f-stale-guide"]["locator"] == "repo/docs/guide.md#L5-L6"


def test_source_map_distinguishes_same_named_symbols() -> None:
    source_map = (SOFTWARE / "work" / "source-map.md").read_text(encoding="utf-8")
    rows = re.findall(r"\| `(demo_sort\.\w+\.sort_records)` \| `([^`]+)`", source_map)
    assert dict(rows) == {
        "demo_sort.api.sort_records": "repo/src/demo_sort/api.py#L4-L6",
        "demo_sort.legacy.sort_records": "repo/src/demo_sort/legacy.py#L4-L7",
    }
    links = items(SOFTWARE / "work", "crosswalk.yaml")
    targets = {link["to"]["locator"] for link in links if link["to"]["kind"] == "code"}
    assert targets == {"repo/src/demo_sort/api.py::demo_sort.api.sort_records"}


def test_test_evidence_is_scoped_to_its_case() -> None:
    link = {lk["id"]: lk for lk in items(SOFTWARE / "work", "crosswalk.yaml")}["xw-test"]
    assert link["coverage"] == "missing" and "distinct keys" in link["scope_difference"]
    check = items(SOFTWARE / "work", "citation-checks.yaml")[0]
    assert check["verdict"] == "unsupported"


# ---- Lean-only: replay and revision ----

LAKE = shutil.which("lake") or str(Path.home() / ".elan" / "bin" / "lake")
needs_lean = pytest.mark.skipif(
    not Path(LAKE).exists(), reason="Lean toolchain (elan) is not installed"
)


def lake(project: Path, *args: str) -> str:
    out = subprocess.run(
        [LAKE, *args], cwd=project, capture_output=True, text=True, check=False, timeout=600
    )
    return out.stdout + out.stderr


@pytest.fixture(scope="module")
def lean_project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dest = tmp_path_factory.mktemp("lean") / "project"
    shutil.copytree(LEAN / "project", dest, ignore=shutil.ignore_patterns(".lake"))
    return dest


@needs_lean
def test_default_target_hides_the_sorry(lean_project: Path) -> None:
    default = lake(lean_project, "build")
    assert "Build completed successfully" in default and "sorry" not in default
    extra = lake(lean_project, "build", "Extra")
    assert "declaration uses `sorry`" in extra


@needs_lean
def test_axiom_report_matches_record(lean_project: Path) -> None:
    lake(lean_project, "build", "Extra")
    replay = lake(lean_project, "env", "lean", "Checks.lean").strip().splitlines()
    recorded = (LEAN / "runs" / "axioms.txt").read_text(encoding="utf-8").splitlines()[1:-1]
    assert replay == recorded
    assert "depends on axioms: [sorryAx]" in replay[3]
    assert "[Demo.pow_bound]" in replay[1]
    assert "native_decide" in replay[2]


def fingerprint(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def test_lean_manifest_fingerprints_match_sources() -> None:
    m = records.load_payload(LEAN / "work" / "manifest.yaml")
    for inp in m["inputs"]:
        if inp["kind"] == "source":
            assert inp["fingerprint"] == fingerprint(LEAN / inp["ref"]), inp["id"]


def test_lean_revision_triggers_dependent_rechecks(tmp_path: Path) -> None:
    """Change an assumption in Demo.Basic and a declaration in Extra.Hidden."""
    project = tmp_path / "project"
    shutil.copytree(LEAN / "project", project, ignore=shutil.ignore_patterns(".lake"))
    basic = project / "Demo" / "Basic.lean"
    basic.write_text(
        basic.read_text(encoding="utf-8").replace("n < 2 ^ n", "n < 2 ^ (n + 1)"), encoding="utf-8"
    )
    m = records.load_payload(LEAN / "work" / "manifest.yaml")
    current = {**m, "inputs": [{**i} for i in m["inputs"]]}
    for inp in current["inputs"]:
        if inp["kind"] == "source":
            inp["fingerprint"] = fingerprint(project / Path(inp["ref"]).relative_to("project"))
    changed = records.changed_inputs(current, m)
    assert changed == ["in-basic"]
    stale = records.dependents(current, changed)
    assert stale == ["art-crosswalk", "art-explainer", "chk-axioms", "chk-build-default"]
    assert "chk-build-extra" not in stale

    hidden = project / "Extra" / "Hidden.lean"
    hidden.write_text(
        hidden.read_text(encoding="utf-8").replace("n * n + 1", "n * n + 2"), encoding="utf-8"
    )
    for inp in current["inputs"]:
        if inp["kind"] == "source":
            inp["fingerprint"] = fingerprint(project / Path(inp["ref"]).relative_to("project"))
    stale = records.dependents(current, records.changed_inputs(current, m))
    assert {
        "chk-axioms",
        "chk-build-extra",
        "chk-build-default",
        "art-crosswalk",
        "art-explainer",
    } == set(stale)


# ---- Source-check tools: no vacuous passes ----


def test_math_fidelity_reports_an_out_of_range_locator(tmp_path: Path) -> None:
    seeded = tmp_path / "hcp-definitions.md"
    text = (PAPER1 / "normalized" / "hcp-definitions.md").read_text(encoding="utf-8")
    text = text.replace("#L28-L46", "#L280-L296").replace("h=h_x(b)", "h=h_x(6)")
    seeded.write_text(text, encoding="utf-8")
    problems = source_checks.math_fidelity(seeded, PAPER1 / "source")
    assert problems and "outside the file's" in problems[0], problems


def write_tex_excerpt(root: Path, tex: str, markdown_math: str) -> Path:
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "src" / "paper.tex").write_text(tex, encoding="utf-8")
    md = root / "excerpt.md"
    lines = len(tex.splitlines())
    md.write_text(
        f"<!-- source: s-paper paper.tex#L1-L{lines} -->\n\n{markdown_math}\n", encoding="utf-8"
    )
    return md


TEX = (
    "Inline \\$5 and $a+b=c$ here.\n"
    "% A comment with $q=1$ is not shown.\n"
    "\\begin{equation}\\label{eq:energy}\n"
    "  E = mc^2\n"
    "\\end{equation}\n"
    "$$x^2 \\ge 0$$\n"
)


def test_math_fidelity_reads_dollar_math_and_equation_environments(tmp_path: Path) -> None:
    good = write_tex_excerpt(tmp_path / "good", TEX, "$a + b = c$\n\n$$E=mc^2$$\n\n$$x^2\\ge 0$$")
    assert source_checks.math_fidelity(good, tmp_path / "good" / "src") == []
    bad = write_tex_excerpt(tmp_path / "bad", TEX, "$a+b=e$\n\n$$x^2\\ge 0$$")
    assert source_checks.math_fidelity(bad, tmp_path / "bad" / "src") == [
        "paper.tex#L1: formula 'a+b=c' is missing or altered",
        "paper.tex#L3: formula 'E=mc^2' is missing or altered",
    ]


@pytest.mark.parametrize("locator", ["sections/02-primitives.tex#L10-20", "x.tex#L10-L"])
def test_malformed_line_locator_is_reported(locator: str) -> None:
    problems = source_checks.resolve_locator(locator, PAPER1 / "source", None)
    assert problems and "malformed line locator" in problems[0], problems


def test_labeled_locator_keeps_the_whole_label(tmp_path: Path) -> None:
    tex = tmp_path / "paper.tex"
    tex.write_text("\\begin{theorem}\\label{Thm:Main}\nx\n\\end{theorem}\n", encoding="utf-8")
    assert source_checks.resolve_labeled("Thm:Main (L1-L3)", tex) == []
    assert source_checks.resolve_labeled("Thm:Other (L1-L3)", tex) == [
        "Thm:Other (L1-L3): \\label{Thm:Other} is not in lines 1-3"
    ]
