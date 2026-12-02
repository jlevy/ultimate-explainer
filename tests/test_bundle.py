"""Tests for the installable skill bundle and the package checker itself."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))

import check_bundle  # noqa: E402

BUNDLE = check_bundle.REPO_ROOT / "skills" / "ultimate-explainer"


@pytest.fixture
def copied_bundle(tmp_path: Path) -> Path:
    """A fresh copy outside the repository, as a host project would install it."""
    dest = tmp_path / "project" / ".claude" / "skills" / "ultimate-explainer"
    shutil.copytree(BUNDLE, dest)
    return dest


def errors(bundle: Path, installed: bool = True) -> list[str]:
    return check_bundle.run_checks(bundle, installed=installed).errors


def test_repository_bundle_passes() -> None:
    assert errors(BUNDLE, installed=False) == []


def test_fresh_copy_outside_checkout_passes(copied_bundle: Path) -> None:
    assert errors(copied_bundle) == []


def test_cli_reports_success_for_installed_copy(copied_bundle: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(TESTS_DIR / "check_bundle.py"), str(copied_bundle), "--installed"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_rejects_missing_referenced_file(copied_bundle: Path) -> None:
    (copied_bundle / "references" / "build-a-glossary.md").unlink()
    found = errors(copied_bundle)
    assert any("missing expected file references/build-a-glossary.md" in e for e in found)
    assert any("reviewed file references/build-a-glossary.md is missing" in e for e in found)
    assert any("build-a-glossary.md" in e and "points to a missing file" in e for e in found)


def test_cli_fails_for_partial_bundle(copied_bundle: Path) -> None:
    (copied_bundle / "references" / "track-clarifications.md").unlink()
    result = subprocess.run(
        [sys.executable, str(TESTS_DIR / "check_bundle.py"), str(copied_bundle), "--installed"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "track-clarifications.md" in result.stdout


def test_rejects_edited_reviewed_copy(copied_bundle: Path) -> None:
    skill = copied_bundle / "SKILL.md"
    skill.write_text(skill.read_text(encoding="utf-8") + "\nExtra line.\n", encoding="utf-8")
    assert any("SKILL.md differs from the reviewed copy" in e for e in errors(copied_bundle))


def test_rejects_unexpected_and_maintainer_files(copied_bundle: Path) -> None:
    (copied_bundle / "notes.md").write_text("# Notes\n", encoding="utf-8")
    (copied_bundle / "tests").mkdir()
    (copied_bundle / "tests" / "test_x.py").write_text("", encoding="utf-8")
    (copied_bundle / ".DS_Store").write_text("", encoding="utf-8")
    found = errors(copied_bundle)
    assert any("unexpected file notes.md" in e for e in found)
    assert any("tests/test_x.py is maintainer or local state" in e for e in found)
    assert any(".DS_Store is a hidden file" in e for e in found)


def test_rejects_bad_frontmatter(copied_bundle: Path) -> None:
    skill = copied_bundle / "SKILL.md"
    text = skill.read_text(encoding="utf-8")
    skill.write_text(
        text.replace("name: ultimate-explainer", "name: Ultimate_Explainer"), encoding="utf-8"
    )
    assert any("not a valid skill name" in e for e in errors(copied_bundle))


def test_rejects_broken_anchor_and_escape(copied_bundle: Path) -> None:
    ref = copied_bundle / "references" / "prepare-sources.md"
    ref.write_text(
        ref.read_text(encoding="utf-8")
        + "\n[gone](read-a-repository.md#no-such-heading) [out](../../../outside.md)\n",
        encoding="utf-8",
    )
    found = errors(copied_bundle)
    assert any("anchor #no-such-heading not found" in e for e in found)
    assert any("leaves the bundle" in e for e in found)


def test_rejects_unlinked_reference(copied_bundle: Path) -> None:
    orphan = copied_bundle / "references" / "orphan.md"
    orphan.write_text("# Orphan\n", encoding="utf-8")
    assert any("orphan.md is not linked" in e for e in errors(copied_bundle))


def test_rejects_missing_license(copied_bundle: Path) -> None:
    (copied_bundle / "LICENSE").unlink()
    assert any("LICENSE is missing" in e for e in errors(copied_bundle))


def test_bundle_license_matches_repository() -> None:
    root = check_bundle.REPO_ROOT / "LICENSE"
    assert (BUNDLE / "LICENSE").read_bytes() == root.read_bytes()


@pytest.mark.parametrize(
    ("heading", "slug"),
    [
        ("Select Recipes", "select-recipes"),
        ("Cite the Exact Support", "cite-the-exact-support"),
        ("`SKILL.md` and Friends", "skillmd-and-friends"),
        ("Repair and Retest", "repair-and-retest"),
    ],
)
def test_github_slug(heading: str, slug: str) -> None:
    assert check_bundle.github_slug(heading) == slug


def test_mixed_fences_do_not_hide_links(tmp_path: Path) -> None:
    md = tmp_path / "doc.md"
    md.write_text(
        "~~~markdown\n```\n[inside](gone.md)\n```\n~~~\n\n[after](missing.md)\n\n```\n~~~\n```\n[later](also-missing.md)\n",
        encoding="utf-8",
    )
    targets = [t for _, t in check_bundle.links_in(md)]
    assert targets == ["missing.md", "also-missing.md"]
