"""
Contract, cross-record, revision, and private-data tests.

Each fixture's records must pass structural validation and the packaged cross-record
checker, and a seeded defect of each kind must be caught by the check that owns it.
"""

from __future__ import annotations

import errno
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML

REPO = Path(__file__).resolve().parents[1]
BUNDLE = REPO / "skills" / "ultimate-explainer"
SCRIPT = BUNDLE / "assets" / "scripts" / "records.py"
TEMPLATES = BUNDLE / "assets" / "work"
FIXTURES = REPO / "tests" / "fixtures"
WORK_DIRS = [TEMPLATES, *(p / "work" for p in sorted(FIXTURES.iterdir()) if (p / "work").is_dir())]

sys.path.insert(0, str(SCRIPT.parent))
import records  # noqa: E402

SOFTSCHEMA = str(Path(sys.executable).parent / "softschema")

yaml = YAML()
yaml.preserve_quotes = True


def softschema(path: Path) -> dict[str, Any]:
    out = subprocess.run(
        [SOFTSCHEMA, "validate", str(path), "--require", "structural"],
        capture_output=True,
        text=True,
        check=False,
    )
    return json.loads(out.stdout)


def record_files(work: Path) -> list[Path]:
    return sorted(
        p for p in work.iterdir() if p.name in records.RECORD_FILES or p.name == records.MANIFEST
    )


def edit_yaml(path: Path, fn: Any) -> None:
    """Apply `fn` to a pure-YAML record's document and write it back."""
    doc = yaml.load(path.read_text(encoding="utf-8"))
    fn(doc)
    with path.open("w", encoding="utf-8") as f:
        yaml.dump(doc, f)


@pytest.fixture
def work(tmp_path: Path) -> Path:
    """A writable copy of the template working directory."""
    dest = tmp_path / "work"
    shutil.copytree(TEMPLATES, dest)
    return dest


def errors(work_dir: Path) -> list[str]:
    return records.check_records(work_dir).errors


# ---- Every shipped record passes both layers ----


@pytest.mark.parametrize(
    "path",
    [p for w in WORK_DIRS for p in record_files(w)],
    ids=lambda p: str(p.relative_to(REPO)),
)
def test_structural_validation_completes(path: Path) -> None:
    result = softschema(path)
    assert result["structural"]["execution"] == "completed"
    assert result["outcome"] == "valid", result["structural"]["errors"]


@pytest.mark.parametrize("work_dir", WORK_DIRS, ids=lambda p: str(p.relative_to(REPO)))
def test_cross_record_checks_pass(work_dir: Path) -> None:
    assert errors(work_dir) == []


def test_cli_runs_with_uv_inline_dependencies(tmp_path: Path) -> None:
    """The packaged script runs from an installed copy with only uv available."""
    if shutil.which("uv") is None:
        pytest.skip("uv is not installed")
    installed = tmp_path / ".claude" / "skills" / "ultimate-explainer"
    shutil.copytree(BUNDLE, installed)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("UV_CONFIG", "VIRTUAL_ENV"))}
    out = subprocess.run(
        [
            "uv",
            "run",
            "--no-project",
            str(installed / "assets/scripts/records.py"),
            "check",
            str(installed / "assets/work"),
        ],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        cwd=tmp_path,
    )
    assert out.returncode == 0, out.stdout + out.stderr


# ---- Seeded defects: structural ----


def test_schema_rejects_bad_enum_and_missing_field(work: Path) -> None:
    def seed(doc: Any) -> None:
        doc["claims"]["items"][0]["evidence_status"] = "probably-true"
        del doc["claims"]["items"][1]["scope"]

    edit_yaml(work / "claims.yaml", seed)
    result = softschema(work / "claims.yaml")
    assert result["outcome"] == "invalid"
    messages = json.dumps(result["structural"]["errors"])
    assert "probably-true" in messages and "scope" in messages


def test_schema_requires_outstanding_point_for_open_faq(work: Path) -> None:
    edit_yaml(work / "faq.yaml", lambda d: d["faq"]["entries"][0].pop("outstanding"))
    assert softschema(work / "faq.yaml")["outcome"] == "invalid"


# ---- Seeded defects: cross-record ----


def test_duplicate_id_across_files(work: Path) -> None:
    edit_yaml(
        work / "glossary.yaml",
        lambda d: d["glossary"]["terms"][1].__setitem__("id", "src-sort-entry"),
    )
    assert any("src-sort-entry is used in both" in e for e in errors(work))


def test_unknown_source_reference(work: Path) -> None:
    edit_yaml(
        work / "claims.yaml",
        lambda d: d["claims"]["items"][0]["evidence"][0].__setitem__("source_id", "src-missing"),
    )
    assert any("unknown source src-missing" in e for e in errors(work))


def test_bad_url_target_id_in_citation_check(work: Path) -> None:
    edit_yaml(
        work / "citation-checks.yaml",
        lambda d: d["citation_checks"]["items"][0].__setitem__("claim_id", "claim-nope"),
    )
    assert any("unknown claim claim-nope" in e for e in errors(work))


def test_resolver_cannot_establish_support(work: Path) -> None:
    edit_yaml(
        work / "citation-checks.yaml",
        lambda d: d["citation_checks"]["items"][0].__setitem__("method", "resolver"),
    )
    assert any("establishes reachability, not support" in e for e in errors(work))


def test_unsupported_rung_jump(work: Path) -> None:
    edit_yaml(work / "claims.yaml", lambda d: d["claims"]["items"][1].pop("warrant"))
    assert any("rung implication needs a warrant" in e for e in errors(work))


def test_missing_definition_citation_is_structural(work: Path) -> None:
    edit_yaml(
        work / "glossary.yaml", lambda d: d["glossary"]["terms"][0].__setitem__("sources", [])
    )
    assert softschema(work / "glossary.yaml")["outcome"] == "invalid"


@pytest.mark.parametrize(
    ("definition", "message"),
    [
        ("A stable sort keeps records with equal keys in their input order.", "found none"),
        (
            "A **stable sort** keeps records with equal keys in their input order.",
            "found **stable sort**",
        ),
        (
            "A **stable sort (or order-preserving sort)** keeps **equal keys** in input order.",
            "found **stable sort (or order-preserving sort)**, **equal keys**",
        ),
        ("A **stable sort (order-preserving sort)** keeps ties in input order.", "bold exactly"),
        ("A __stable sort (or order-preserving sort)__ keeps ties in input order.", "not __"),
    ],
)
def test_glossary_emphasis(work: Path, definition: str, message: str) -> None:
    edit_yaml(
        work / "glossary.yaml",
        lambda d: d["glossary"]["terms"][0].__setitem__("definition", definition),
    )
    assert any(message in e for e in errors(work)), errors(work)


def test_glossary_abbreviation_and_synonym_display() -> None:
    term = {"label": "Harmonic Cochain Problem", "abbreviation": "HCP", "synonyms": ["HCP problem"]}
    assert records.expected_bold(term) == "Harmonic Cochain Problem (HCP or HCP problem)"
    assert records.expected_bold({"label": "vertex", "synonyms": ["node"]}) == "vertex (or node)"
    assert records.expected_bold({"label": "directed acyclic graph", "abbreviation": "DAG"}) == (
        "directed acyclic graph (DAG)"
    )


def test_import_is_not_a_proof_dependency(tmp_path: Path) -> None:
    work = tmp_path / "work"
    shutil.copytree(FIXTURES / "lean-only" / "work", work)

    def seed(doc: Any) -> None:
        link = doc["crosswalk"]["links"][2]
        assert link["relation"] == "proof-depends-on"
        link["relation"] = "imports"

    edit_yaml(work / "crosswalk.yaml", seed)
    assert any("`imports` relates modules" in e for e in errors(work))


def test_proof_dependency_needs_declarations(tmp_path: Path) -> None:
    work = tmp_path / "work"
    shutil.copytree(FIXTURES / "lean-only" / "work", work)
    edit_yaml(
        work / "crosswalk.yaml",
        lambda d: d["crosswalk"]["links"][1].__setitem__("relation", "proof-depends-on"),
    )
    assert any("needs a Lean declaration at both ends" in e for e in errors(work))


def test_full_coverage_with_scope_difference(work: Path) -> None:
    edit_yaml(
        work / "crosswalk.yaml",
        lambda d: d["crosswalk"]["links"][0].__setitem__("coverage", "full"),
    )
    assert any("full coverage conflicts" in e for e in errors(work))


def test_code_locator_needs_path_and_line_or_symbol(work: Path) -> None:
    edit_yaml(
        work / "crosswalk.yaml",
        lambda d: d["crosswalk"]["links"][0]["to"].__setitem__("locator", "sort_records"),
    )
    assert any("names a path and a line range" in e for e in errors(work))


def test_reproduced_claim_needs_a_recorded_check(tmp_path: Path) -> None:
    work = tmp_path / "work"
    shutil.copytree(FIXTURES / "software-only" / "work", work)
    edit_yaml(
        work / "claims.yaml",
        lambda d: d["claims"]["items"][2]["evidence"][0].__setitem__("role", "supports"),
    )
    assert any("needs a recorded check" in e for e in errors(work))


def test_fixed_finding_needs_passing_retest(work: Path) -> None:
    edit_yaml(
        work / "findings.yaml",
        lambda d: d["findings"]["items"][0]["retest"].__setitem__("result", "fail"),
    )
    assert any("needs a passing retest" in e for e in errors(work))


def test_resolved_clarification_needs_resolution(work: Path) -> None:
    path = work / "clarifications.md"
    path.write_text(
        path.read_text(encoding="utf-8").replace("state: open", "state: resolved"), encoding="utf-8"
    )
    assert any("needs a resolution" in e for e in errors(work))


def test_faq_id_must_not_reuse_private_id(work: Path) -> None:
    edit_yaml(work / "faq.yaml", lambda d: d["faq"]["entries"][0].__setitem__("id", "Q-007"))
    assert any("reuses a private clarification ID" in e for e in errors(work))


def test_manifest_cycle_and_unknown_dependency(work: Path) -> None:
    def seed(doc: Any) -> None:
        arts = doc["manifest"]["artifacts"]
        arts[0]["depends_on"].append("art-html")
        arts[1]["depends_on"].append("in-missing")

    edit_yaml(work / "manifest.yaml", seed)
    found = errors(work)
    assert any("dependency cycle" in e for e in found)
    assert any("depends on unknown in-missing" in e for e in found)


# ---- Revision and recovery ----


def manifest(work: Path) -> dict[str, Any]:
    return records.load_payload(work / "manifest.yaml")


def test_source_change_invalidates_transitively(work: Path) -> None:
    stale = records.dependents(manifest(work), ["in-source"])
    assert stale == ["art-explainer", "art-faq", "art-html", "chk-links"]


def test_guidance_change_invalidates_only_its_consumers(work: Path) -> None:
    stale = records.dependents(manifest(work), ["in-guidance"])
    assert "art-glossary" not in stale and "chk-records" not in stale
    assert "art-explainer" in stale


def test_invalidate_compares_previous_manifest(work: Path, tmp_path: Path) -> None:
    previous = tmp_path / "previous.yaml"
    shutil.copy(work / "manifest.yaml", previous)
    edit_yaml(
        work / "manifest.yaml",
        lambda d: d["manifest"]["inputs"][2].__setitem__("fingerprint", "sha256-new-glossary"),
    )
    out = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "invalidate",
            str(work / "manifest.yaml"),
            "--previous",
            str(previous),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(out.stdout)
    assert report["changed"] == ["in-glossary"]
    assert report["stale_artifacts"] == ["art-glossary", "art-html"]
    assert report["stale_checks"] == ["chk-records", "chk-links"]


def make_edition(root: Path, name: str, text: str) -> Path:
    d = root / name
    d.mkdir()
    for rel in ("demo-sort-ordering.md", "glossary.md", "faq.md", "index.html"):
        (d / rel).write_text(f"{text} {rel}\n", encoding="utf-8")
    return d


def test_failed_rebuild_keeps_last_edition(work: Path, tmp_path: Path) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    m = manifest(work)
    m["checks"][1]["status"] = "failed"
    res = records.promote(staging, edition, m, work)
    assert any("checks not passed: chk-links" in e for e in res.errors)
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"
    assert staging.is_dir()


def test_successful_rebuild_promotes_and_keeps_previous(work: Path, tmp_path: Path) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    res = records.promote(staging, edition, manifest(work), work)
    assert res.errors == []
    assert (edition / "index.html").read_text(encoding="utf-8") == "v2 index.html\n"
    assert (tmp_path / "edition.previous" / "index.html").read_text(
        encoding="utf-8"
    ) == "v1 index.html\n"


def test_missing_public_artifact_blocks_promotion(work: Path, tmp_path: Path) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    (staging / "faq.md").unlink()
    res = records.promote(staging, edition, manifest(work), work)
    assert any("faq.md is missing from staging" in e for e in res.errors)


# ---- Private data ----

SENTINEL = "PRIVATE-SENTINEL-7f3a"
QUESTION = "Is preserving input order for tied keys part of the public API?"


def test_private_sentinel_in_output_is_caught(work: Path, tmp_path: Path) -> None:
    path = work / "clarifications.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("Is preserving", f"{SENTINEL} Is preserving"), encoding="utf-8")
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        f"<p>Answer.</p>\n<p>{SENTINEL} Is preserving input order for tied keys part of the public API?</p>\n",
        encoding="utf-8",
    )
    res = records.scan_private(out, work, [SENTINEL])
    assert any("faq.md: contains private text" in e for e in res.errors)


def test_private_id_and_register_file_are_caught(work: Path, tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "search.json").write_text(json.dumps({"ref": "Q-007"}), encoding="utf-8")
    shutil.copy(work / "clarifications.md", out / "clarifications.md")
    found = records.scan_private(out, work, []).errors
    assert any("search.json: contains private text 'Q-007'" in e for e in found)
    assert any("clarifications.md: the private register is in the output" in e for e in found)


def test_approved_reader_note_may_be_published(work: Path, tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(
        "<blockquote><strong>Under construction.</strong> The example preserves the input order "
        "of ties. The API guarantee is unresolved.</blockquote>",
        encoding="utf-8",
    )
    assert records.scan_private(out, work, []).errors == []


def test_unapproved_reader_note_is_private(work: Path, tmp_path: Path) -> None:
    path = work / "clarifications.md"
    path.write_text(
        path.read_text(encoding="utf-8").replace(
            "reader_note_approved: true", "reader_note_approved: false"
        ),
        encoding="utf-8",
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(
        "The API guarantee is unresolved. The example preserves the input order of ties.",
        encoding="utf-8",
    )
    # The unapproved note text is private; publishing it is a leak.
    (out / "faq.md").write_text(
        "The example preserves the input order of ties. The API guarantee is unresolved.",
        encoding="utf-8",
    )
    assert any(
        "faq.md: contains private text" in e for e in records.scan_private(out, work, []).errors
    )


# ---- Private-data scan contract: what to scan for, and when it cannot pass ----


def test_scan_without_work_looks_for_sentinels_only(tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"Q-007 and {SENTINEL}\n", encoding="utf-8")
    res = records.scan_private(out, None, [SENTINEL])
    assert [e for e in res.errors if "contains private text" in e] == [
        f"faq.md: contains private text {SENTINEL!r}"
    ]
    # The sentinel is still looked for, but with no register the scan is not a pass (N2).
    assert [n for n in res.not_run if n.startswith("no register located")], res.not_run


def test_scan_with_a_missing_work_directory_is_an_error(tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    res = records.scan_private(out, tmp_path / "mistyped-work", [SENTINEL])
    assert any("mistyped-work: working directory is missing" in e for e in res.errors), res.errors


def test_scan_of_missing_output_is_an_error(work: Path, tmp_path: Path) -> None:
    res = records.scan_private(tmp_path / "no-such-output", work, [SENTINEL])
    assert any("no-such-output: output to scan is missing" in e for e in res.errors), res.errors
    cli = [sys.executable, str(SCRIPT), "scan-private", str(tmp_path / "no-such-output")]
    out = subprocess.run([*cli, "--work", str(work)], capture_output=True, text=True, check=False)
    assert out.returncode == 1, out.stdout + out.stderr


def test_work_without_a_register_is_never_a_clean_promotion_scan(
    work: Path, tmp_path: Path
) -> None:
    """A working directory without a register is a wrong path or a missing flag, not
    proof that nothing is private (S1). This reverses the earlier contract point that a
    work directory without a register has nothing private."""
    (work / "clarifications.md").unlink()
    out = make_edition(tmp_path, "out", "public")
    res = records.scan_private(out, work, [])
    assert any("no clarifications.md here" in n for n in res.not_run), res.not_run
    strict = records.scan_private(out, work, [], promoting=True)
    assert any("no clarifications.md here" in e for e in strict.errors), strict.errors


@pytest.mark.parametrize("work_arg", ["none", "empty-folder"])
def test_scan_without_a_register_is_not_run(tmp_path: Path, work_arg: str) -> None:
    """Outside promotion, a scan that located no register printed a passing summary and
    exited 0; it is now not run, exit 3 (N2)."""
    out = make_edition(tmp_path, "out", "public")
    cli = [sys.executable, str(SCRIPT), "scan-private", str(out)]
    if work_arg == "empty-folder":
        (tmp_path / "empty").mkdir()
        cli += ["--work", str(tmp_path / "empty")]
    done = subprocess.run(cli, capture_output=True, text=True, check=False)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "∅ not run:" in done.stdout, done.stdout
    assert "no register located" in done.stdout or "no clarifications.md here" in done.stdout


def test_missing_register_message_does_not_suggest_no_register(tmp_path: Path) -> None:
    """The error pointed operators at --no-register; it now says where the register
    belongs, and only the documentation describes the declaration (N2)."""
    out = make_edition(tmp_path, "out", "public")
    found = records.scan_private(out, None, [], promoting=True).errors
    message = next(e for e in found if e.startswith("no register located"))
    assert "--work" in message and "--no-register" not in message, message
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    done = promote_cli(staging, edition, tmp_path / "manifest.yaml")
    assert done.returncode == 2 and "--no-register" not in done.stderr, done.stderr


def test_no_register_messages_name_the_declaration_used(work: Path, tmp_path: Path) -> None:
    """A caller that takes the declaration from a config, as check.py does, names it."""
    out = make_edition(tmp_path, "out", "public")
    declared = "`register: none` in edition.yaml"
    res = records.scan_private(out, work, [], no_register=True, declaration=declared)
    assert any(e.startswith(f"{declared} declares") for e in res.errors), res.errors
    assert not any("--no-register" in m for m in [*res.errors, *res.warnings]), res


@pytest.mark.parametrize("decoy", ["named", "header"])
def test_no_register_is_refused_beside_a_register(work: Path, tmp_path: Path, decoy: str) -> None:
    """--no-register passed while the register sat in a folder beside the public records
    published it (N2, case Z)."""
    private = private_register(work, tmp_path)
    if decoy == "header":
        (private / "clarifications.md").rename(private / "open-questions.md")
    edition = make_edition(tmp_path, "edition", "v1")
    staging = leaky_staging(tmp_path)
    done = promote_cli(
        staging, edition, work / "manifest.yaml", "--records", str(work), "--no-register"
    )
    assert done.returncode == 1, done.stdout + done.stderr
    assert "--no-register declares" in done.stdout, done.stdout
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def test_register_with_nothing_to_scan_for_is_not_run(work: Path, tmp_path: Path) -> None:
    path = work / "clarifications.md"
    front = path.read_text(encoding="utf-8").split("\n  items:\n", 1)[0]
    path.write_text(front + "\n  items: []\n---\n# Notes\n", encoding="utf-8")
    out = make_edition(tmp_path, "out", "public")
    res = records.scan_private(out, work, [])
    assert any("yields no private text" in n for n in res.not_run), res.not_run


def test_scan_always_looks_for_sentinels(work: Path, tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(f"<p>{SENTINEL}</p>", encoding="utf-8")
    (work / "clarifications.md").unlink()
    for w in (None, work):
        res = records.scan_private(out, w, [SENTINEL])
        assert any("index.html: contains private text" in e for e in res.errors), w


def test_promote_without_a_register_is_refused_and_still_scans(work: Path, tmp_path: Path) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    shutil.copy(work / "clarifications.md", staging / "clarifications.md")
    res = records.promote(staging, edition, manifest(work), None)
    assert any("no register located" in e for e in res.errors), res.errors
    assert any("the private register is in the output" in e for e in res.errors), res.errors
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


# ---- Promotion scans against the run's own register, or an explicit declaration ----


def promote_cli(
    staging: Path, edition: Path, manifest_path: Path, *args: str, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    cli = [sys.executable, str(SCRIPT), "promote", str(staging), str(edition)]
    cli += ["--manifest", str(manifest_path), *args]
    return subprocess.run(cli, capture_output=True, text=True, check=False, cwd=cwd)


def leaky_staging(root: Path) -> Path:
    staging = make_edition(root, "staging", "v2")
    (staging / "faq.md").write_text(f"We still ask: {QUESTION}\n", encoding="utf-8")
    return staging


def test_standalone_promote_needs_work_or_no_register(work: Path, tmp_path: Path) -> None:
    """Without --work, promotion found no register and published private text, even with
    the register in ./work (S1, case a)."""
    edition = make_edition(tmp_path, "edition", "v1")
    done = promote_cli(leaky_staging(tmp_path), edition, work / "manifest.yaml", cwd=tmp_path)
    assert done.returncode == 2, done.stdout + done.stderr
    assert "--work" in done.stderr, done.stderr
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def test_promote_refuses_a_work_directory_without_a_register(work: Path, tmp_path: Path) -> None:
    """--work naming an existing folder without the register passed as "nothing private"
    (S1, case N)."""
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    edition = make_edition(tmp_path, "edition", "v1")
    staging = leaky_staging(tmp_path)
    done = promote_cli(staging, edition, work / "manifest.yaml", "--work", str(elsewhere))
    assert done.returncode == 1, done.stdout + done.stderr
    assert "no clarifications.md here" in done.stdout, done.stdout
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"
    res = records.promote(staging, edition, manifest(work), elsewhere)
    assert any("no clarifications.md here" in e for e in res.errors), res.errors


def test_in_process_promote_needs_a_register_or_a_declaration(work: Path, tmp_path: Path) -> None:
    """No default, omitted keyword, or None lets promote() pass an empty scan (S1)."""
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    res = records.promote(staging, edition, manifest(work), None)
    assert any("no register located" in e for e in res.errors), res.errors
    res = records.promote(staging, edition, manifest(work), [])
    assert any("no register located" in e for e in res.errors), res.errors
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"
    res = records.promote(staging, edition, manifest(work), None, no_register=True)
    assert res.errors == [], res.errors
    assert any("--no-register" in w for w in res.warnings), res.warnings
    assert (edition / "index.html").read_text(encoding="utf-8") == "v2 index.html\n"


def test_promote_with_no_register_declared(work: Path, tmp_path: Path) -> None:
    """A run that kept no register declares it; no register may lie under or beside the
    folders involved, so the template's register is removed first."""
    (work / "clarifications.md").unlink()
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    done = promote_cli(staging, edition, work / "manifest.yaml", "--no-register")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "⚠ no register: declared with --no-register" in done.stdout, done.stdout
    assert (edition / "index.html").read_text(encoding="utf-8") == "v2 index.html\n"


@pytest.mark.parametrize("where", ["--work", "--records"])
def test_no_register_contradicts_a_register(work: Path, tmp_path: Path, where: str) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    done = promote_cli(staging, edition, work / "manifest.yaml", where, str(work), "--no-register")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "--no-register declares" in done.stdout, done.stdout
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def test_register_in_the_public_records_directory_is_scanned_too(
    work: Path, tmp_path: Path
) -> None:
    """With --work and --records naming different registers, both are scanned (S1)."""
    other = tmp_path / "other"
    other.mkdir()
    shutil.copy(work / "clarifications.md", other / "clarifications.md")
    edit_register(work, ("Is preserving input order", "Is keeping input order"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"{QUESTION}\n", encoding="utf-8")
    assert leaks(out, work) == []
    found = records.scan_private(out, work, [], public=[other]).errors
    assert any("faq.md: contains private text" in e for e in found), found


# ---- Private-data scan: every private field and line, in any rendering ----


def edit_register(work: Path, *pairs: tuple[str, str]) -> None:
    path = work / "clarifications.md"
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in text, old
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def leaks(out: Path, work: Path, **kwargs: Any) -> list[str]:
    """Leaks found with `work` as the register folder and, by default, as the public
    records too, as check.py treats a config whose `records` hold the register."""
    kwargs.setdefault("public", [work])
    found = records.scan_private(out, work, [], **kwargs).errors
    return [e for e in found if "contains private text" in e]


def test_body_sentence_that_lost_its_markup_is_caught(work: Path, tmp_path: Path) -> None:
    edit_register(
        work,
        (
            "The API contract leaves the guarantee open.\n",
            "- **Decision pending:** the maintainers may drop tie stability in 2.0.\n",
        ),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(
        "<ul><li><strong>Decision pending:</strong> the maintainers may drop\n"
        "tie stability in 2.0.</li></ul>",
        encoding="utf-8",
    )
    (out / "faq.md").write_text(
        "Decision pending: the maintainers may drop tie stability in 2.0.\n", encoding="utf-8"
    )
    found = leaks(out, work)
    assert any(e.startswith("index.html:") for e in found), found
    assert any(e.startswith("faq.md:") for e in found), found


def test_revisit_when_is_private(work: Path, tmp_path: Path) -> None:
    edit_register(
        work,
        (
            "state: open",
            "state: deferred\n      revisit_when: After the maintainers answer ticket 4411",
        ),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "We will revisit this *after the maintainers answer ticket 4411*.\n", encoding="utf-8"
    )
    assert any("faq.md:" in e for e in leaks(out, work))


def test_snapshot_is_private(work: Path, tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "glossary.md").write_text("Checked against `source-demo-v1`.\n", encoding="utf-8")
    assert any("glossary.md: contains private text 'source-demo-v1'" in e for e in leaks(out, work))


def test_snapshot_naming_a_published_revision_is_not_private(work: Path, tmp_path: Path) -> None:
    revision = "0123456789abcdef0123456789abcdef01234567"  # manifest edition.source_revision
    edit_register(work, ("snapshot: source-demo-v1", f"snapshot: '{revision}'"))
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(
        f"<footer>Source revision {revision}</footer>", encoding="utf-8"
    )
    assert leaks(out, work) == []


# ---- The register's structure is checked before it decides what is public (S4) ----


def register_errors(work: Path, out: Path, **kwargs: Any) -> list[str]:
    kwargs.setdefault("public", [work])
    return [
        e
        for e in records.scan_private(out, work, [], **kwargs).errors
        if "contains private text" not in e
    ]


def test_reader_note_is_approved_only_by_the_boolean_true(work: Path, tmp_path: Path) -> None:
    """`reader_note_approved: no` loads as the string "no", which is truthy, so an
    unapproved note was treated as approved and published (S4, case C)."""
    edit_register(work, ("reader_note_approved: true", "reader_note_approved: no"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "The example preserves the input order of ties. The API guarantee is unresolved.\n",
        encoding="utf-8",
    )
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))
    found = register_errors(work, out)
    assert any("reader_note_approved must be true or false" in e for e in found), found


def test_items_keyed_by_id_are_an_error_and_stay_private(work: Path, tmp_path: Path) -> None:
    """`items` as a mapping keyed by ID yielded only the keys (S4, case I)."""
    edit_register(work, ("  items:\n    - id: Q-007\n", "  items:\n    Q-007:\n"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"{QUESTION}\n", encoding="utf-8")
    # Field names are not private text, so reading the mapping adds no needle for them.
    (out / "index.html").write_text("<p>Its state, kind, and question.</p>", encoding="utf-8")
    found = leaks(out, work)
    assert any(e.startswith("faq.md: contains private text") for e in found), found
    assert not any(e.startswith("index.html:") for e in found), found
    found = register_errors(work, out)
    assert any("items must be a list" in e for e in found), found


def test_misspelled_register_key_is_an_error_and_stays_private(work: Path, tmp_path: Path) -> None:
    """A misspelled `item:` yielded no private text at all (S4)."""
    edit_register(work, ("  items:\n", "  item:\n"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"{QUESTION}\n", encoding="utf-8")
    (out / "index.html").write_text("<p>Its state, kind, and question.</p>", encoding="utf-8")
    found = leaks(out, work)
    assert any(e.startswith("faq.md: contains private text") for e in found), found
    assert not any(e.startswith("index.html:") for e in found), found
    found = register_errors(work, out)
    assert any("unknown key 'item'" in e for e in found), found
    assert any("no items list" in e for e in found), found


@pytest.mark.parametrize(
    ("old", "new", "secret"),
    [
        (
            "blocks: [claim-api-order]",
            "blocks: [claim-api-order, the author asked us not to publish the counterexample]",
            "the author asked us not to publish the counterexample",
        ),
        (
            "kind: clarification-needed",
            "kind: author refuses to answer",
            "author refuses to answer",
        ),
        (
            "evidence_checked: [src-sort-entry, doc-api-contract]",
            "evidence_checked: [src-sort-entry, private-draft-of-section-4]",
            "private-draft-of-section-4",
        ),
    ],
    ids=["free-text-in-blocks", "bad-kind", "unknown-id"],
)
def test_a_public_field_holding_anything_else_is_private(
    work: Path, tmp_path: Path, old: str, new: str, secret: str
) -> None:
    """ID and enum fields count as public only when they hold known IDs, gates, or
    enum values; free text there was published (S4, case J)."""
    edit_register(work, (old, new))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"Note: {secret}.\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_unknown_item_field_is_an_error_and_stays_private(work: Path, tmp_path: Path) -> None:
    edit_register(
        work,
        ("      state: open\n", "      state: open\n      notes: Ask Jane at the 3 May meeting\n"),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text("Ask Jane at the 3 May meeting.\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))
    found = register_errors(work, out)
    assert any("Q-007 has unknown field 'notes'" in e for e in found), found


def test_yaml_comment_in_the_register_is_private(work: Path, tmp_path: Path) -> None:
    """The YAML loader drops comments, so a private note in one was never looked for."""
    edit_register(
        work,
        (
            "      state: open\n",
            "      state: open\n      # The author begged us to keep the draft quiet.\n",
        ),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text("The author begged us to keep the draft quiet.\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_register_under_another_contract_is_an_error(work: Path, tmp_path: Path) -> None:
    edit_register(
        work, ("ultimate_explainer:ClarificationRegister/v1", "ultimate_explainer:Faq/v1")
    )
    out = make_edition(tmp_path, "out", "public")
    found = register_errors(work, out)
    assert any("ultimate_explainer:ClarificationRegister/v1" in e for e in found), found


def test_invalid_register_blocks_promotion(work: Path, tmp_path: Path) -> None:
    edit_register(work, ("reader_note_approved: true", "reader_note_approved: yes"))
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    res = records.promote(staging, edition, manifest(work), work)
    assert any("reader_note_approved must be true or false" in e for e in res.errors), res.errors
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def private_register(work: Path, root: Path) -> Path:
    """Move the register out of the public records, as a public repository keeps it."""
    private = root / "private"
    private.mkdir()
    shutil.move(work / "clarifications.md", private / "clarifications.md")
    return private


def test_public_identifiers_come_from_the_public_records_directory(
    work: Path, tmp_path: Path
) -> None:
    """With the register kept apart from the public records, record IDs and source
    revisions in the register are looked up in the public records directory, so the
    edition may print them (G-P7-2)."""
    revision = "0123456789abcdef0123456789abcdef01234567"
    edit_register(work, ("snapshot: source-demo-v1", f"snapshot: '{revision}'"))
    private = private_register(work, tmp_path)
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(
        f"<p>See claim-api-order and src-sort-entry.</p><footer>Source {revision}</footer>",
        encoding="utf-8",
    )
    alone = [e for e in records.scan_private(out, private, []).errors if "private text" in e]
    assert alone, "without the public records, the IDs and revision are private"
    found = records.scan_private(out, private, [], public=[work])
    assert found.errors == [], found.errors


def test_rendered_leaks_are_caught(work: Path, tmp_path: Path) -> None:
    """Entities, typographic quotes, JSON escapes, and attribute values still match."""
    edit_register(
        work,
        (
            "Determines whether the guide can promise stable ordering.",
            "Determines whether the guide's promise of stable ordering holds.",
        ),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(
        '<a title="Is preserving input order for tied keys part of the public API?">ties</a>',
        encoding="utf-8",
    )
    (out / "faq.md").write_text(
        "<p>Determines whether the guide&rsquo;s promise of stable ordering holds.</p>",
        encoding="utf-8",
    )
    (out / "search.json").write_text(
        json.dumps({"t": "Determines whether the guide’s promise of stable ordering holds."}),
        encoding="utf-8",
    )
    found = leaks(out, work)
    for name in ("index.html", "faq.md", "search.json"):
        assert any(e.startswith(f"{name}:") for e in found), (name, found)


# ---- Matching: letters and digits on both sides, links and addresses as needles (S3) ----

BODY_END = "This register is private working material and never ships in an edition.\n"


def test_email_in_angle_brackets_is_private(work: Path, tmp_path: Path) -> None:
    """Needles dropped `<...>` spans, so an address in angle brackets was never looked
    for (S3, case F)."""
    edit_register(
        work, ("      blocks:", "      request_ref: Jane Doe <jane.doe@uni.example>\n      blocks:")
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text("Write to jane.doe@uni.example.\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_private_url_in_a_markdown_link_is_private(work: Path, tmp_path: Path) -> None:
    """Link targets were dropped from needles and scanned text alike (S3, case K)."""
    url = "https://docs.example.com/d/SECRETTOKEN123/edit"
    edit_register(
        work, (BODY_END, BODY_END + f"Draft shared at [the working copy]({url}) for review.\n")
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"See [the latest draft]({url}).\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_sentinel_in_a_markdown_link_target_is_caught(tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text("See [the ticket](https://intra.example/ACME-1234).\n")
    found = records.scan_private(out, None, ["ACME-1234"]).errors
    assert any(e.startswith("faq.md: contains private text 'ACME-1234'") for e in found), found


def test_dash_at_the_start_of_a_wrapped_line_still_matches(work: Path, tmp_path: Path) -> None:
    """The scan dropped a line-start dash from scanned text as a list marker, so a
    wrapped sentence no longer matched (S3, case D2)."""
    line = "The author thinks the bound is loose — see the email from 3 May for the details."
    edit_register(work, (BODY_END, BODY_END + line + "\n"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "The author thinks the bound is loose\n— see the email from 3 May for the details.\n",
        encoding="utf-8",
    )
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_private_id_matches_whole_words_only(work: Path, tmp_path: Path) -> None:
    """A short needle such as an ID must not match inside other words."""
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text("See FAQ-007, Q-0071, and XQ-007.\n", encoding="utf-8")
    assert leaks(out, work) == []
    (out / "faq.md").write_text("Tracked as (q-007).\n", encoding="utf-8")
    assert any("faq.md: contains private text 'Q-007'" in e for e in leaks(out, work))


def test_private_id_in_a_file_name_is_caught(work: Path, tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "figures").mkdir()
    (out / "figures" / "Q-007-ties.svg").write_text("<svg></svg>\n", encoding="utf-8")
    assert any(
        e.startswith("figures/Q-007-ties.svg: contains private text 'Q-007'")
        for e in leaks(out, work)
    )


# ---- Matching: each sentence, table cell, and line, minus what is already public (S2) ----


def test_one_sentence_of_a_private_field_is_caught(work: Path, tmp_path: Path) -> None:
    """Needles were whole field values, so an excerpt leaked (S2, case A)."""
    secret = "The maintainers privately plan to drop it in 2.0."
    edit_register(
        work,
        (
            "Determines whether the guide can promise stable ordering.",
            f"Determines whether the guide can promise stable ordering. {secret}",
        ),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"As it stands, {secret.lower()}\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_changed_punctuation_still_matches(work: Path, tmp_path: Path) -> None:
    """A question mark turned into a full stop hid the whole value (S2, case B; fixed by
    comparing letters and digits only)."""
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "Open: is preserving input order for tied keys part of the public API.\n",
        encoding="utf-8",
    )
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_one_table_cell_is_caught(work: Path, tmp_path: Path) -> None:
    """A body line was one needle, so a single table cell leaked (S2, case H)."""
    row = "| Q-007 | The referee report calls the tie rule unfixable | escalate now |"
    edit_register(work, (BODY_END, BODY_END + "\n" + row + "\n"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "| Issue | Status |\n| --- | --- |\n| The referee report calls the tie rule unfixable | open |\n",
        encoding="utf-8",
    )
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


CLAIM = "Callers can rely on stable ordering of tied keys."


def test_quoting_public_text_needs_a_declared_quote(work: Path, tmp_path: Path) -> None:
    """A register line that quotes public text is looked for unless the register declares
    the quote. This reverses the round-2 rule that text a record file holds is public:
    record files are working files and never vouch for register text (N1)."""
    private = "The author disputes the claim quoted above."
    edit_register(work, (BODY_END, BODY_END + f"\n> {CLAIM}\n\n{private}\n"))
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(f"<blockquote><p>{CLAIM}</p></blockquote>", encoding="utf-8")
    assert any(e.startswith("index.html: contains private text") for e in leaks(out, work))
    edit_register(work, ("      blocks:", f"      quotes: ['{CLAIM}']\n      blocks:"))
    scan = records.scan_private(out, work, [], public=[work])
    assert [e for e in scan.errors if "contains private text" in e] == [], scan.errors
    assert any("not looked for, a declared quote" in w for w in scan.warnings), scan.warnings
    (out / "faq.md").write_text(f"{private}\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_register_with_declared_quotes_is_structurally_valid(work: Path) -> None:
    edit_register(work, ("      blocks:", f"      quotes: ['{CLAIM}']\n      blocks:"))
    assert softschema(work / "clarifications.md")["outcome"] == "valid"


@pytest.mark.parametrize(
    ("quote", "texts", "ok"),
    [
        (CLAIM, [], True),
        ("Ties keep their input order in every release.", ["view"], True),
        ("Ties keep their input order in every release.", [], False),
        ("The API guide does not say whether this is guaranteed.", [], False),
    ],
    ids=["in-a-public-record", "in-a-view-source", "nowhere", "only-in-published-faq"],
)
def test_declared_quote_must_appear_in_public_source_text(
    work: Path, tmp_path: Path, quote: str, texts: list[str], ok: bool
) -> None:
    """A declared quote must appear in a public record or a view source. The FAQ and
    glossary records are published output, so they never vouch for one (N1)."""
    view = tmp_path / "explainer.md"
    view.write_text(f"# Explainer\n\n{quote}\n", encoding="utf-8")
    edit_register(work, ("      blocks:", f"      quotes: ['{quote}']\n      blocks:"))
    out = make_edition(tmp_path, "out", "public")
    public_texts = [view] if texts else []
    found = register_errors(work, out, public_texts=public_texts)
    assert (not any("appears in no public source text" in e for e in found)) == ok, found


@pytest.mark.parametrize(
    ("record", "edit", "leak"),
    [
        (
            "faq.yaml",
            lambda d: d["faq"]["entries"][0].__setitem__("outstanding", QUESTION),
            QUESTION,
        ),
        (
            "findings.yaml",
            lambda d: d["findings"]["items"][0].__setitem__(
                "evidence", "Determines whether the guide can promise stable ordering."
            ),
            "Determines whether the guide can promise stable ordering.",
        ),
        (
            "claims.yaml",
            lambda d: d["claims"]["items"][0].__setitem__(
                "scope", f"Pending the author: {QUESTION}"
            ),
            QUESTION,
        ),
        (
            "sources.yaml",
            lambda d: d["sources"]["items"][0].__setitem__(
                "relevance", "Determines whether the guide can promise stable ordering."
            ),
            "Determines whether the guide can promise stable ordering.",
        ),
    ],
    ids=["R1-faq-outstanding", "P1-finding-evidence", "P3-claim-scope", "P4-source-relevance"],
)
def test_record_files_never_vouch_for_register_text(
    work: Path, tmp_path: Path, record: str, edit: Any, leak: str
) -> None:
    """A record that quotes the register made that text public, so it was published
    (N1: R1, P1, P3, P4)."""
    edit_yaml(work / record, edit)
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"As it stands: {leak}\n", encoding="utf-8")
    assert any(e.startswith("faq.md: contains private text") for e in leaks(out, work))


def test_records_beside_a_private_register_are_not_public(work: Path, tmp_path: Path) -> None:
    """Records in the register's own folder, kept apart from the public records, vouched
    for register text (N1: P2)."""
    private = private_register(work, tmp_path)
    shutil.copy(work / "findings.yaml", private / "findings.yaml")
    edit_yaml(
        private / "findings.yaml",
        lambda d: d["findings"]["items"][0].__setitem__(
            "evidence", "Determines whether the guide can promise stable ordering."
        ),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "Determines whether the guide can promise stable ordering.\n", encoding="utf-8"
    )
    found = records.scan_private(out, private, [], public=[work]).errors
    assert any(e.startswith("faq.md: contains private text") for e in found), found


def test_a_public_identifier_is_not_looked_for_and_says_so(work: Path, tmp_path: Path) -> None:
    """Only identifiers the public records hold, such as a source URL, go unscanned, and
    each one is reported (N1)."""
    url = "https://example.com/demo-sort/docs/api.md"
    edit_register(work, ("      blocks:", f"      request_ref: {url}\n      blocks:"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(f"See {url}.\n", encoding="utf-8")
    scan = records.scan_private(out, work, [], public=[work])
    assert scan.errors == [], scan.errors
    assert any("not looked for, a public identifier" in w and url in w for w in scan.warnings), (
        scan.warnings
    )
    assert any(e.startswith("faq.md:") for e in leaks(out, work, public=[]))


def test_snapshot_of_public_words_is_private(work: Path, tmp_path: Path) -> None:
    """A snapshot was dropped word by word when each word appeared somewhere in the
    records, so `API guide draft 2` was published (N4, case SN1)."""
    edit_register(work, ("snapshot: source-demo-v1", "snapshot: API guide draft 2"))
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text("This explainer predates API guide draft 2.\n", encoding="utf-8")
    assert any(
        e.startswith("faq.md: contains private text 'API guide draft 2'") for e in leaks(out, work)
    )


def test_snapshot_adds_needles_only_for_label_like_words(work: Path, tmp_path: Path) -> None:
    """Every word of a private snapshot used to become a needle of its own, so `2` and
    `guide` matched KPress's own styles and blocked any edition. Only label-like words,
    such as `draft-v3-private`, are looked for alone; the whole snapshot always is."""
    edit_register(work, ("snapshot: source-demo-v1", "snapshot: API guide draft-v3-private 2"))
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text("<p>See the API guide, step 2, and the draft.</p>")
    assert leaks(out, work) == []
    (out / "faq.md").write_text("Checked against draft-v3-private.\n", encoding="utf-8")
    assert any(
        e.startswith("faq.md: contains private text 'draft-v3-private'") for e in leaks(out, work)
    )


def test_snapshot_held_by_a_public_snapshot_is_not_private(work: Path, tmp_path: Path) -> None:
    """A compound snapshot, such as a repository, revision, file, and line range, is public
    when a public record's own snapshot holds it with its revision (G-P7-2)."""
    revision = "0123456789abcdef0123456789abcdef01234567"
    edit_yaml(
        work / "findings.yaml",
        lambda d: d["findings"].__setitem__(
            "snapshot", f"demo-sort {revision} (guide L12-L30 and its notes)"
        ),
    )
    edit_register(
        work, ("snapshot: source-demo-v1", f"snapshot: demo-sort {revision} guide L12-L30")
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        f"Checked at demo-sort {revision} guide L12-L30.\n", encoding="utf-8"
    )
    scan = records.scan_private(out, work, [], public=[work])
    assert scan.errors == [], scan.errors
    assert any("names only public identifiers" in w for w in scan.warnings), scan.warnings


@pytest.mark.parametrize("kept_with_records", [True, False])
def test_snapshot_naming_public_identifiers_is_not_private(
    work: Path, tmp_path: Path, kept_with_records: bool
) -> None:
    """A snapshot that names a public source and its revision is public, whether the
    register sits beside the public records or is kept apart from them (G-P7-2)."""
    revision = "0123456789abcdef0123456789abcdef01234567"
    snapshot = f"demo-sort {revision} src/sort.py#L10-L42"
    edit_register(work, ("snapshot: source-demo-v1", f"snapshot: {snapshot}"))
    register_dir = work if kept_with_records else private_register(work, tmp_path)
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text(f"<footer>Source {snapshot}</footer>", encoding="utf-8")
    assert records.scan_private(out, register_dir, [], public=[work]).errors == []


def test_register_header_is_not_private(work: Path, tmp_path: Path) -> None:
    """The contract and schema a register declares are public identifiers."""
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "Contract ultimate_explainer:ClarificationRegister/v1, schema"
        " schemas/clarifications.schema.yaml, status enforced.\n",
        encoding="utf-8",
    )
    assert leaks(out, work) == []


def test_snapshot_with_a_private_word_is_private(work: Path, tmp_path: Path) -> None:
    revision = "0123456789abcdef0123456789abcdef01234567"
    edit_register(work, ("snapshot: source-demo-v1", f"snapshot: draft-v3-private {revision}"))
    out = make_edition(tmp_path, "out", "public")
    (out / "index.html").write_text("<p>Checked against draft-v3-private.</p>", encoding="utf-8")
    assert any(
        "index.html: contains private text 'draft-v3-private'" in e for e in leaks(out, work)
    )


def test_markup_does_not_make_a_short_line_private(work: Path, tmp_path: Path) -> None:
    """LONG_NEEDLE counts letters and digits, so markup cannot lift a short line over it."""
    edit_register(
        work,
        (
            "The example covers the observed ordering.\n",
            "**Owner notes, see below:**\n\n" + "-" * 30 + "\n",
        ),
    )
    out = make_edition(tmp_path, "out", "public")
    (out / "faq.md").write_text(
        "**Owner notes, see below:**\n\n| a | b |\n|" + "-" * 30 + "|---|\n", encoding="utf-8"
    )
    assert leaks(out, work) == []


def test_sentinel_with_no_text_is_not_run(tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    res = records.scan_private(out, None, ["**"])
    assert any("'**' has no text to scan for" in n for n in res.not_run), res.not_run


# ---- Private-data scan: every published file is read or reported ----

PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00"


TEXT_FILES = [
    ("notes.txt", QUESTION),
    ("search.jsonl", json.dumps({"q": QUESTION}) + "\n"),
    ("paper.tex", f"\\section{{Open}}\n{QUESTION}\n"),
    ("notebook.ipynb", json.dumps({"cells": [{"source": [QUESTION]}]})),
    ("refs.bib", f"@misc{{q, note = {{{QUESTION}}}}}\n"),
    ("guide.rst", f"Open\n====\n\n{QUESTION}\n"),
    ("example.py", f"# {QUESTION}\n"),
    ("NOTES", QUESTION),
]


@pytest.mark.parametrize(("name", "content"), TEXT_FILES, ids=[n for n, _ in TEXT_FILES])
def test_private_text_in_any_text_file_is_caught(
    work: Path, tmp_path: Path, name: str, content: str
) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "data").mkdir()
    (out / "data" / name).write_text(content, encoding="utf-8")
    assert any(e.startswith(f"data/{name}: contains private text") for e in leaks(out, work))


def test_unreadable_files_are_not_run(
    work: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "figure.png").write_bytes(PNG)
    (out / "utf16.txt").write_bytes(QUESTION.encode("utf-16"))
    (out / "edition.pdf").write_bytes(b"%PDF-1.7\n")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "leak.md").write_text(QUESTION, encoding="utf-8")
    (out / "linked").symlink_to(elsewhere, target_is_directory=True)
    (out / "dangling.md").symlink_to(tmp_path / "gone.md")
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    res = records.scan_private(out, work, [])
    for name in ("figure.png", "utf16.txt", "edition.pdf", "linked", "dangling.md"):
        assert any(n.startswith(f"{name}:") for n in res.not_run), (name, res.not_run)


def run_unprivileged(cli: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a command so file permissions apply to it: as root, drop to an unprivileged user."""
    extra: dict[str, Any] = {"user": 65534, "group": 65534} if os.geteuid() == 0 else {}
    return subprocess.run(cli, capture_output=True, text=True, check=False, **extra)


def test_scan_exits_3_when_output_is_not_run(work: Path, tmp_path: Path) -> None:
    """Output the scan could not read is never reported as a clean pass (S6)."""
    out = make_edition(tmp_path, "out", "public")
    (out / "data.json.gz").write_bytes(gzip.compress(QUESTION.encode()))
    cli = [sys.executable, str(SCRIPT), "scan-private", str(out), "--work", str(work)]
    done = subprocess.run(cli, capture_output=True, text=True, check=False)
    assert "∅ not run: data.json.gz: not UTF-8 text" in done.stdout, done.stdout
    assert done.returncode == 3, done.stdout + done.stderr


def test_unlistable_folder_is_not_run(work: Path) -> None:
    """A folder the scan cannot list is reported, never skipped (S6)."""
    root = Path(tempfile.mkdtemp())
    locked = root / "out" / "locked"
    try:
        root.chmod(0o755)
        shutil.copytree(work, root / "work")
        out = make_edition(root, "out", "public")
        locked.mkdir()
        (locked / "notes.md").write_text(QUESTION, encoding="utf-8")
        locked.chmod(0)
        cli = [sys.executable, str(SCRIPT), "scan-private", str(out), "--work", str(root / "work")]
        done = run_unprivileged(cli)
        assert "∅ not run: locked: folder cannot be listed" in done.stdout, (
            done.stdout + done.stderr
        )
        assert done.returncode == 3, done.stdout + done.stderr
    finally:
        if locked.exists():
            locked.chmod(0o755)
        shutil.rmtree(root)


def test_binary_files_need_no_scan_when_nothing_is_private(tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "figure.png").write_bytes(PNG)
    res = records.scan_private(out, None, [])
    # Nothing private to look for, so the image is not read; the missing register is
    # what is not run (N2).
    assert res.errors == []
    assert [n.split(":")[0] for n in res.not_run] == ["no register located"], res.not_run


def minimal_pdf(text: str) -> bytes:
    """A one-page PDF that shows `text` in a standard font."""
    stream = f"BT /F1 9 Tf 20 100 Td ({text}) Tj ET".encode()
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 200] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    pdf, offsets = b"%PDF-1.4\n", []
    for i, body in enumerate(objs, 1):
        offsets.append(len(pdf))
        pdf += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(pdf)
    pdf += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    pdf += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return pdf + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objs) + 1,
        xref,
    )


@pytest.mark.skipif(shutil.which("pdftotext") is None, reason="poppler's pdftotext is missing")
def test_private_text_in_a_pdf_is_caught(work: Path, tmp_path: Path) -> None:
    out = make_edition(tmp_path, "out", "public")
    (out / "edition.pdf").write_bytes(minimal_pdf(QUESTION))
    assert any(e.startswith("edition.pdf: contains private text") for e in leaks(out, work))


# ---- Promotion: evidence, unscanned output, and a safe swap ----


def run_promote(staging: Path, edition: Path, manifest_path: Path, work: Path) -> int:
    cli = [sys.executable, str(SCRIPT), "promote", str(staging), str(edition)]
    cli += ["--manifest", str(manifest_path), "--work", str(work)]
    return subprocess.run(cli, capture_output=True, text=True, check=False).returncode


@pytest.mark.parametrize("seed", ["empty", "missing"])
def test_standalone_promote_needs_recorded_checks(work: Path, tmp_path: Path, seed: str) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    edit_yaml(
        work / "manifest.yaml",
        lambda d: (
            d["manifest"].__setitem__("checks", [])
            if seed == "empty"
            else d["manifest"].pop("checks")
        ),
    )
    assert run_promote(staging, edition, work / "manifest.yaml", work) == 1
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def test_in_process_promote_accepts_checks_its_caller_ran(work: Path, tmp_path: Path) -> None:
    """check.py runs its checks itself and passes an empty list."""
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    res = records.promote(staging, edition, {"checks": [], "artifacts": []}, work)
    assert res.errors == [], res.errors
    assert (edition / "index.html").read_text(encoding="utf-8") == "v2 index.html\n"


def test_unscanned_output_blocks_promotion(
    work: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    (staging / "edition.pdf").write_bytes(b"%PDF-1.7\n")
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    res = records.promote(staging, edition, manifest(work), work)
    assert any("edition.pdf: no PDF text extractor" in n for n in res.not_run)
    assert any("kept the last complete edition" in e for e in res.errors), res.errors
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def edition_files(d: Path) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(d.iterdir())}


def test_promote_from_another_filesystem_keeps_complete_editions(
    work: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Staging on another filesystem cannot be renamed into place (EXDEV)."""
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    v1, v2 = edition_files(edition), edition_files(staging)
    rename = Path.rename

    def cross_device(self: Path, target: Any) -> Path:
        if self == staging:
            raise OSError(errno.EXDEV, os.strerror(errno.EXDEV), str(self))
        return rename(self, target)

    monkeypatch.setattr(Path, "rename", cross_device)
    res = records.promote(staging, edition, manifest(work), work)
    assert res.errors == [], res.errors
    assert edition_files(edition) == v2
    assert edition_files(tmp_path / "edition.previous") == v1


def test_failed_swap_restores_the_last_complete_edition(
    work: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    v1 = edition_files(edition)
    rename, failed = Path.rename, []

    def fail_once_onto_edition(self: Path, target: Any) -> Path:
        if Path(target) == edition and not failed:
            failed.append(self)
            raise OSError(errno.EXDEV, os.strerror(errno.EXDEV), str(self))
        return rename(self, target)

    monkeypatch.setattr(Path, "rename", fail_once_onto_edition)
    res = records.promote(staging, edition, manifest(work), work)
    assert any("kept the last complete edition" in e for e in res.errors), res.errors
    assert edition_files(edition) == v1
    assert sorted(p.name for p in tmp_path.iterdir()) == ["edition", "staging", "work"]


@pytest.mark.parametrize("layout", ["same", "edition-inside-staging"])
def test_overlapping_staging_and_edition_are_refused(
    work: Path, tmp_path: Path, layout: str
) -> None:
    staging = make_edition(tmp_path, "staging", "v2")
    edition = staging if layout == "same" else make_edition(staging, "edition", "v1")
    before = edition_files(edition)
    res = records.promote(staging, edition, manifest(work), work)
    assert any("overlap" in e for e in res.errors), res.errors
    assert edition_files(edition) == before


def tree(root: Path) -> dict[str, str]:
    """Every file under `root` with its text, keyed by relative path."""
    return {
        p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


@pytest.mark.parametrize(
    "staging_at",
    ["edition.previous", ".edition.incoming", ".edition.outgoing", "edition.previous/inner"],
)
def test_staging_in_a_folder_promotion_replaces_is_refused(
    work: Path, tmp_path: Path, staging_at: str
) -> None:
    """Promoting edition.previous used to delete the edition it replaced (S9)."""
    edition = make_edition(tmp_path, "edition", "v1")
    outer, _, inner = staging_at.partition("/")
    staging = make_edition(tmp_path, outer, "v0")
    if inner:
        staging = make_edition(staging, inner, "v2")
    before = tree(tmp_path)
    res = records.promote(staging, edition, manifest(work), work)
    assert any("promotion replaces" in e for e in res.errors), res.errors
    assert tree(tmp_path) == before


@pytest.mark.parametrize("prior", [True, False])
def test_promotion_reports_the_prior_edition_truthfully(
    work: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], prior: bool
) -> None:
    """A first promotion has no prior edition to keep (G-P7-6)."""
    if prior:
        make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    res = records.promote(staging, tmp_path / "edition", manifest(work), work)
    assert res.errors == [], res.errors
    printed = capsys.readouterr().out
    previous = tmp_path / "edition.previous"
    assert previous.exists() == prior
    if prior:
        assert f"prior edition kept at {previous}" in printed, printed
    else:
        assert "prior edition kept" not in printed, printed
        assert "no prior edition" in printed, printed


def test_promotion_publishes_the_bytes_the_scan_read_through_a_link(
    work: Path, tmp_path: Path
) -> None:
    """A link in staging is published as the bytes the scan read, never as a link that
    resolves to other, unscanned bytes beside the edition (S5)."""
    build_dir, site = tmp_path / "build", tmp_path / "site"
    build_dir.mkdir()
    site.mkdir()
    (build_dir / "notes.txt").write_text("Public notes.\n", encoding="utf-8")
    (site / "notes.txt").write_text(f"{QUESTION}\n", encoding="utf-8")
    staging = make_edition(build_dir, "staging", "v2")
    (staging / "notes-link.txt").symlink_to("../notes.txt")
    edition = make_edition(site, "edition", "v1")
    res = records.promote(staging, edition, manifest(work), work)
    assert res.errors == [], res.errors
    published = edition / "notes-link.txt"
    assert not published.is_symlink()
    assert published.read_text(encoding="utf-8") == "Public notes.\n"


def test_a_link_to_the_register_is_the_register(work: Path, tmp_path: Path) -> None:
    """The scan judges a link by the file it reaches, as promotion copies that file (S5)."""
    out = make_edition(tmp_path, "out", "public")
    (out / "notes.md").symlink_to(work / "clarifications.md")
    found = records.scan_private(out, None, []).errors
    assert any("notes.md: the private register is in the output" in e for e in found), found


def test_promotion_scans_the_copy_it_publishes(
    work: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Promotion scanned staging and then copied it, so a file written to staging in
    between was published unscanned (N3)."""
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    copytree = shutil.copytree

    def late_write_then_copy(src: Any, dst: Any, *args: Any, **kwargs: Any) -> Any:
        (Path(src) / "late.md").write_text(f"{QUESTION}\n", encoding="utf-8")
        return copytree(src, dst, *args, **kwargs)

    monkeypatch.setattr(shutil, "copytree", late_write_then_copy)
    res = records.promote(staging, edition, manifest(work), work, public=[work])
    assert any(e.startswith("late.md: contains private text") for e in res.errors), res.errors
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"
    assert not (edition / "late.md").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["edition", "staging", "work"]


def test_published_bytes_are_the_scanned_bytes(
    work: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A write to staging after the copy never reaches the edition (N3)."""
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    scanned: dict[str, str | None] = {}
    output_text, copytree = records.output_text, shutil.copytree

    def recorded(path: Path) -> tuple[str | None, str]:
        text, why = output_text(path)
        scanned[path.name] = text
        return text, why

    def copy_then_write(src: Any, dst: Any, *args: Any, **kwargs: Any) -> Any:
        copied = copytree(src, dst, *args, **kwargs)
        (Path(src) / "faq.md").write_text(f"{QUESTION}\n", encoding="utf-8")
        return copied

    monkeypatch.setattr(records, "output_text", recorded)
    monkeypatch.setattr(shutil, "copytree", copy_then_write)
    res = records.promote(staging, edition, manifest(work), work, public=[work])
    assert res.errors == [], res.errors
    assert edition_files(edition) == scanned


def test_exempt_hook_cannot_clear_errors(work: Path, tmp_path: Path) -> None:
    """A hook given the scan's result could clear its errors and promote a leak (N5)."""
    edition = make_edition(tmp_path, "edition", "v1")
    staging = leaky_staging(tmp_path)
    for hook in (lambda _out, found: found.errors.clear(), lambda _out, found: found.clear()):
        res = records.promote(staging, edition, manifest(work), work, public=[work], exempt=hook)
        assert any("faq.md: contains private text" in e for e in res.errors), res.errors
        assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def test_exempt_hook_vouches_only_for_renderer_files(work: Path, tmp_path: Path) -> None:
    """The hook returns the not-run entries it vouches for; only those under _kpress/
    leave the list, and nothing else it returns has any effect (N5)."""
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    (staging / "figure.png").write_bytes(PNG)
    (staging / "_kpress").mkdir()
    (staging / "_kpress" / "font.woff2").write_bytes(PNG)

    def vouch_for_everything(_out: Path, entries: tuple[str, ...]) -> list[str]:
        return [*entries, "faq.md: contains private text 'anything'"]

    res = records.promote(
        staging, edition, manifest(work), work, public=[work], exempt=vouch_for_everything
    )
    assert res.not_run == ["figure.png: not UTF-8 text"], res.not_run
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"
    (staging / "figure.png").unlink()
    res = records.promote(
        staging, edition, manifest(work), work, public=[work], exempt=vouch_for_everything
    )
    assert res.errors == [] and res.not_run == [], (res.errors, res.not_run)
    assert any("vouched for by the caller" in w for w in res.warnings), res.warnings


def test_verify_hook_checks_the_copy_and_can_only_add_errors(work: Path, tmp_path: Path) -> None:
    edition = make_edition(tmp_path, "edition", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    seen: list[Path] = []

    def verify(out: Path) -> list[str]:
        seen.append(out)
        return ["build.json digest does not match index.html"]

    res = records.promote(staging, edition, manifest(work), work, public=[work], verify=verify)
    assert "build.json digest does not match index.html" in res.errors, res.errors
    assert seen and seen[0].name == ".edition.incoming", seen
    assert (edition / "index.html").read_text(encoding="utf-8") == "v1 index.html\n"


def test_interrupted_swap_is_recovered(work: Path, tmp_path: Path) -> None:
    """A swap stopped after setting the edition aside leaves it at .edition.outgoing."""
    aside = make_edition(tmp_path, ".edition.outgoing", "v1")
    staging = make_edition(tmp_path, "staging", "v2")
    res = records.promote(staging, tmp_path / "edition", manifest(work), work)
    assert res.errors == [], res.errors
    assert edition_files(tmp_path / "edition")["index.html"] == "v2 index.html\n"
    assert edition_files(tmp_path / "edition.previous")["index.html"] == "v1 index.html\n"
    assert not aside.exists()


# ---- Reference integrity never passes for lack of an index ----


@pytest.mark.parametrize(
    ("removed", "message"),
    [
        ("sources.yaml", "claim claim-observed-order: unknown source src-sort-entry"),
        ("sources.yaml", "glossary stable-sort: unknown source src-sort-entry"),
        ("sources.yaml", "citation check chk-observed-order: unknown source src-sort-entry"),
        ("sources.yaml", "crosswalk xw-observed-order to: unknown source src-sort-entry"),
        ("sources.yaml", "faq faq-ties: unknown source src-sort-entry"),
        ("claims.yaml", "citation check chk-observed-order: unknown claim claim-observed-order"),
        ("claims.yaml", "crosswalk xw-observed-order: unknown claim claim-observed-order"),
        ("claims.yaml", "faq faq-ties: unknown claim claim-observed-order"),
    ],
)
def test_reference_to_a_missing_index_file_fails(work: Path, removed: str, message: str) -> None:
    (work / removed).unlink()
    found = errors(work)
    assert any(e.startswith(message) and f"({removed} is missing)" in e for e in found), found


def test_unknown_source_relationship(work: Path) -> None:
    edit_yaml(
        work / "sources.yaml",
        lambda d: d["sources"]["items"][1].__setitem__(
            "relationships", [{"relation": "superseded-by", "source_id": "s-GHOST"}]
        ),
    )
    assert "source doc-api-contract: unknown source s-GHOST" in errors(work)


@pytest.mark.parametrize(
    ("record", "group_path", "message"),
    [
        ("glossary.yaml", ("glossary", "terms", 0), "glossary stable-sort: unknown group sortnig"),
        ("faq.yaml", ("faq", "entries", 0), "faq faq-ties: unknown group basiks"),
    ],
)
def test_unknown_group_with_and_without_a_groups_map(
    work: Path, record: str, group_path: tuple[str, str, int], message: str
) -> None:
    top, key, index = group_path
    typo = message.rsplit(" ", 1)[1]
    edit_yaml(work / record, lambda d: d[top][key][index].__setitem__("group", typo))
    assert message in errors(work)
    edit_yaml(work / record, lambda d: d[top].pop("groups"))
    assert any(e.startswith(message) and "has no groups map" in e for e in errors(work))


def test_recipe_reuse_names_a_manifest_entry(work: Path) -> None:
    edit_yaml(
        work / "manifest.yaml",
        lambda d: d["manifest"]["recipes"][2].__setitem__("reused", ["art-glossary", "art-ghost"]),
    )
    found = errors(work)
    assert any("recipe build-a-glossary: reused art-ghost is not" in e for e in found), found
    assert not any("art-glossary" in e for e in found)
