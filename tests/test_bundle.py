"""Tests for the installable skill bundle and the package checker itself."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import textwrap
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


def reachability_errors(bundle: Path) -> list[str]:
    return [e for e in errors(bundle) if e.startswith("reachability: ")]


def unreachable(rel: str) -> str:
    return f"reachability: {rel} is not reachable from SKILL.md"


def test_rejects_unlinked_reference(copied_bundle: Path) -> None:
    orphan = copied_bundle / "references" / "orphan.md"
    orphan.write_text("# Orphan\n", encoding="utf-8")
    assert reachability_errors(copied_bundle) == [unreachable("references/orphan.md")]


def test_rejects_reference_that_only_links_to_itself(copied_bundle: Path) -> None:
    orphan = copied_bundle / "references" / "orphan.md"
    orphan.write_text(
        "# Orphan\n\nSee [above](#orphan) and [this page](orphan.md).\n", encoding="utf-8"
    )
    assert reachability_errors(copied_bundle) == [unreachable("references/orphan.md")]


def test_rejects_references_that_only_link_to_each_other(copied_bundle: Path) -> None:
    refs = copied_bundle / "references"
    (refs / "orphan-a.md").write_text("# A\n\nSee [B](orphan-b.md).\n", encoding="utf-8")
    (refs / "orphan-b.md").write_text("# B\n\nSee [A](orphan-a.md#a).\n", encoding="utf-8")
    assert reachability_errors(copied_bundle) == [
        unreachable("references/orphan-a.md"),
        unreachable("references/orphan-b.md"),
    ]


def test_accepts_reference_reached_through_other_references(copied_bundle: Path) -> None:
    # visual-tools.md is itself reached only through explain-visually.md.
    refs = copied_bundle / "references"
    (refs / "extra.md").write_text("# Extra\n", encoding="utf-8")
    visual = refs / "visual-tools.md"
    visual.write_text(
        visual.read_text(encoding="utf-8") + "\nSee [extra](extra.md).\n", encoding="utf-8"
    )
    assert reachability_errors(copied_bundle) == []


def test_repository_references_are_reachable_from_skill() -> None:
    problems, graph = check_bundle.check_links(BUNDLE)
    assert problems == []
    reachable = check_bundle.reachable_files(graph)
    references = {f"references/{p.name}" for p in (BUNDLE / "references").glob("*.md")}
    assert references <= reachable
    # Some references are reachable only through another reference.
    assert "references/visual-tools.md" not in graph["SKILL.md"]
    assert "references/visual-tools.md" in reachable


def test_traversal_records_linked_files_of_any_type(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    (bundle / "assets").mkdir(parents=True)
    (bundle / "SKILL.md").write_text("See [the guide](assets/guide.md).\n", encoding="utf-8")
    (bundle / "assets" / "guide.md").write_text("[Diagram](diagram.svg)\n", encoding="utf-8")
    (bundle / "assets" / "diagram.svg").write_text("<svg/>\n", encoding="utf-8")
    (bundle / "assets" / "unused.md").write_text("[Guide](guide.md)\n", encoding="utf-8")
    problems, graph = check_bundle.check_links(bundle)
    assert problems == []
    assert check_bundle.reachable_files(graph) == {
        "SKILL.md",
        "assets/guide.md",
        "assets/diagram.svg",
    }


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


BROKEN_LINK_FORMS = {
    "image": ("![Diagram](missing.png)", "missing.png"),
    "reference-definition": ("[g]: missing.md", "missing.md"),
    "single-quoted-title": ("[Guide](missing.md 'The guide')", "missing.md"),
    "wrapped-link-text": ("[A guide whose text\nwraps across lines](missing.md)", "missing.md"),
    "angle-destination": ("[Guide](<missing guide.md>)", "missing guide.md"),
}


@pytest.mark.parametrize(
    ("markdown", "target"), list(BROKEN_LINK_FORMS.values()), ids=list(BROKEN_LINK_FORMS)
)
def test_reports_each_form_of_broken_link(copied_bundle: Path, markdown: str, target: str) -> None:
    ref = copied_bundle / "references" / "prepare-sources.md"
    text = ref.read_text(encoding="utf-8") + "\n"
    ref.write_text(text + markdown + "\n", encoding="utf-8")
    lineno = text.count("\n") + 1
    assert (
        f"links: references/prepare-sources.md:{lineno} link {target!r} points to a missing file"
        in errors(copied_bundle)
    )


def test_code_hides_every_link_form(tmp_path: Path) -> None:
    md = tmp_path / "doc.md"
    md.write_text(
        "~~~markdown\n![d](gone.png)\n[g]: gone.md\n```\n[x](<gone.md> 'T')\n```\n~~~\n\n"
        "Inline `![d](gone.png)` and ``[x](<gone.md>)`` and `[wrapped\ntext](gone.md)`.\n\n"
        "[text cut by a fence\n```\nfenced\n```\nends here](gone.md)\n\n"
        "[^1]: A footnote, not a link definition.\n\n"
        "[kept](kept.md)\n",
        encoding="utf-8",
    )
    assert check_bundle.links_in(md) == [(20, "kept.md")]


def test_finds_nested_and_parenthesized_links(tmp_path: Path) -> None:
    md = tmp_path / "doc.md"
    md.write_text(
        '[![Badge](badge.svg)](page.md) and [text with [brackets]](a_(b).md "T")\n'
        "[spaced](<a b.md#x> (paren title)) [a [b [c]] d](deep\\_name.md)\n"
        "\\[escaped](not-a-link.md) \\\\[after a literal backslash](real.md)\n"
        "  [def]:\n  <def.md>\n  'title'\n",
        encoding="utf-8",
    )
    assert check_bundle.links_in(md) == [
        (1, "page.md"),
        (1, "badge.svg"),
        (1, "a_(b).md"),
        (2, "a b.md#x"),
        (2, "deep_name.md"),
        (3, "real.md"),
        (4, "def.md"),
    ]


def test_accepts_percent_encoded_link_to_existing_file(copied_bundle: Path) -> None:
    refs = copied_bundle / "references"
    (refs / "with space.md").write_text("# With Space\n", encoding="utf-8")
    prep = refs / "prepare-sources.md"
    prep.write_text(
        prep.read_text(encoding="utf-8") + "\n[a](with%20space.md) [b](<with space.md>)\n",
        encoding="utf-8",
    )
    found = errors(copied_bundle)
    assert not [e for e in found if e.startswith(("links: ", "reachability: "))]


def set_description(bundle: Path, yaml: str) -> None:
    """Replace the one-line `description:` in SKILL.md with the given YAML."""
    skill = bundle / "SKILL.md"
    text = skill.read_text(encoding="utf-8")
    new, count = re.subn(r"^description: .*\n", lambda _: yaml, text, count=1, flags=re.M)
    assert count == 1
    skill.write_text(new, encoding="utf-8")


def frontmatter_errors(bundle: Path) -> list[str]:
    return [e for e in errors(bundle) if e.startswith("frontmatter: ")]


LONG_WORDS = " ".join(["word"] * 220)  # 1099 characters
LONG_LINES = textwrap.fill(LONG_WORDS, 70, initial_indent="  ", subsequent_indent="  ")


@pytest.mark.parametrize(
    ("header", "length"),
    [(">", 1100), ("|", 1100), (">-", 1099), ("|+", 1100)],
    ids=["folded", "literal", "folded-strip", "literal-keep"],
)
def test_rejects_overlong_block_scalar_description(
    copied_bundle: Path, header: str, length: int
) -> None:
    set_description(copied_bundle, f"description: {header}\n{LONG_LINES}\n")
    assert frontmatter_errors(copied_bundle) == [
        f"frontmatter: `description` has {length} characters (max 1024)"
    ]


def test_rejects_overlong_multiline_plain_description(copied_bundle: Path) -> None:
    lines = textwrap.fill(LONG_WORDS, 70, subsequent_indent="  ")
    set_description(copied_bundle, f"description: {lines}\n")
    assert frontmatter_errors(copied_bundle) == [
        "frontmatter: `description` has 1099 characters (max 1024)"
    ]


def test_accepts_block_scalar_description_within_limit(copied_bundle: Path) -> None:
    skill = copied_bundle / "SKILL.md"
    parsed = check_bundle.parse_frontmatter(skill.read_text(encoding="utf-8"))
    assert parsed is not None
    description = parsed[0]["description"]
    folded = textwrap.fill(
        description,
        70,
        initial_indent="  ",
        subsequent_indent="  ",
        break_on_hyphens=False,
    )
    set_description(copied_bundle, f"description: >-\n{folded}\n")
    assert frontmatter_errors(copied_bundle) == []
    parsed = check_bundle.parse_frontmatter(skill.read_text(encoding="utf-8"))
    assert parsed is not None
    assert parsed[0]["description"] == description


@pytest.mark.parametrize(
    ("yaml", "value"),
    [
        ("description: >\n  one\n  two\n\n  three\n", "one two\nthree\n"),
        ("description: >-\n  one\n  two\n", "one two"),
        ("description: > # folded\n  one\n    more\n  two\n", "one\n  more\ntwo\n"),
        ("description: |\n  one\n  two\n", "one\ntwo\n"),
        ("description: |-\n  one\n    two\n", "one\n  two"),
        ("description: |+\n  one\n\n", "one\n\n"),
        ("description: |2-\n    one\n  two\n", "  one\ntwo"),
        ("description: plain text\n  continued here\n", "plain text continued here"),
        ("description: 'quoted'\n", "quoted"),
    ],
    ids=[
        "folded",
        "folded-strip",
        "folded-more-indented",
        "literal",
        "literal-strip",
        "literal-keep",
        "literal-indent-indicator",
        "plain-continued",
        "quoted",
    ],
)
def test_frontmatter_scalar_values(yaml: str, value: str) -> None:
    parsed = check_bundle.parse_frontmatter(
        f"---\nname: x\n{yaml}metadata:\n  key: value\n---\nBody\n"
    )
    assert parsed is not None
    fields, body = parsed
    assert fields == {"name": "x", "description": value, "metadata": ""}
    assert body == "Body\n"
