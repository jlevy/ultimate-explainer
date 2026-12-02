"""Tests for reviewed-copy extraction from the pinned Thinking plan."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))

import reviewed_copy  # noqa: E402


def make_plan(names: list[str]) -> bytes:
    parts = ["# Plan\n", "\n## Implementation-Ready Skill Copy\n"]
    for name in names:
        parts.append(f"\n### `{name}`\n\n~~~markdown\n# {name}\n\nBody.\n~~~\n")
    parts.append("\n## References\n")
    return "".join(parts).encode()


REFS = [f"references/ref-{i}.md" for i in range(19)]


def test_extracts_twenty_blocks_exactly() -> None:
    files = reviewed_copy.extract_blocks(make_plan(["SKILL.md", *REFS]))
    assert len(files) == 20
    assert files["SKILL.md"] == b"# SKILL.md\n\nBody.\n"


def test_rejects_missing_block() -> None:
    with pytest.raises(ValueError, match="19 distinct references"):
        reviewed_copy.extract_blocks(make_plan(["SKILL.md", *REFS[:-1]]))


def test_rejects_missing_section() -> None:
    with pytest.raises(ValueError, match="skill-copy section"):
        reviewed_copy.extract_blocks(b"# Plan\n\n## Other\n")


def test_compare_detects_difference(tmp_path: Path) -> None:
    files = reviewed_copy.extract_blocks(make_plan(["SKILL.md", *REFS]))
    for name, body in files.items():
        dest = tmp_path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)
    assert reviewed_copy.compare(files, tmp_path) == []
    (tmp_path / "SKILL.md").write_bytes(b"changed\n")
    assert reviewed_copy.compare(files, tmp_path) == ["SKILL.md differs from the reviewed copy"]
