#!/usr/bin/env python3
"""
Extract the reviewed skill copy from the pinned Thinking plan and compare it with the
installable bundle.

The pinned plan's "Implementation-Ready Skill Copy" section holds one `SKILL.md` block
and 19 reference blocks. The bundle must match them byte for byte. Use `--write-sums` to
refresh `tests/reviewed-copy/sha256sums.txt` after a reviewed copy change lands in the
plan and the pin below is updated.

    python3 tests/tools/reviewed_copy.py --fetch            # download the pinned plan
    python3 tests/tools/reviewed_copy.py --plan PLAN.md     # use a local copy
    python3 tests/tools/reviewed_copy.py --plan PLAN.md --extract-to DIR
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

PLAN_REPO = "jlevy/thinking"
PLAN_COMMIT = "72f174710f53b79d5505b7a32a261c66ca357631"
PLAN_PATH = "docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md"
PLAN_SHA256 = "45ad62df74c6c0f10f4a0b5afd30605c69b0d93b2f3f598346020ce2995cf959"
PLAN_URL = f"https://raw.githubusercontent.com/{PLAN_REPO}/{PLAN_COMMIT}/{PLAN_PATH}"

REPO_ROOT = Path(__file__).resolve().parents[2]
BUNDLE = REPO_ROOT / "skills" / "ultimate-explainer"
SUMS = REPO_ROOT / "tests" / "reviewed-copy" / "sha256sums.txt"
EXPECTED_BLOCKS = 20


def extract_blocks(plan: bytes) -> dict[str, bytes]:
    """Extract the reviewed blocks exactly as the Thinking handoff specifies."""
    _, start, section = plan.partition(b"\n## Implementation-Ready Skill Copy\n")
    section, end, _ = section.partition(b"\n## References\n")
    if not start or not end:
        raise ValueError("expected the pinned plan's skill-copy section")
    blocks = re.findall(
        rb"^### `(SKILL\.md|references/[a-z0-9-]+\.md)`\n\n~~~markdown\n(.*?)^~~~\n",
        section + b"\n",
        re.MULTILINE | re.DOTALL,
    )
    files = {name.decode("ascii"): body for name, body in blocks}
    if len(blocks) != EXPECTED_BLOCKS or len(files) != EXPECTED_BLOCKS or "SKILL.md" not in files:
        raise ValueError("expected one SKILL.md and 19 distinct references")
    return files


def load_plan(path: Path | None, fetch: bool) -> bytes:
    if path is not None:
        data = path.read_bytes()
    elif fetch:
        with urllib.request.urlopen(PLAN_URL, timeout=60) as resp:
            data = resp.read()
    else:
        raise ValueError("pass --plan PATH or --fetch")
    digest = hashlib.sha256(data).hexdigest()
    if digest != PLAN_SHA256:
        raise ValueError(f"plan sha256 {digest} does not match the pin {PLAN_SHA256}")
    return data


def compare(files: dict[str, bytes], bundle: Path) -> list[str]:
    problems: list[str] = []
    for name, body in sorted(files.items()):
        path = bundle / name
        if not path.is_file():
            problems.append(f"{name} is missing from {bundle}")
        elif path.read_bytes() != body:
            problems.append(f"{name} differs from the reviewed copy")
    return problems


def sums_text(files: dict[str, bytes]) -> str:
    lines = [
        f"{hashlib.sha256(body).hexdigest()}  ./{name}" for name, body in sorted(files.items())
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--plan", type=Path, help="local copy of the pinned plan")
    parser.add_argument("--fetch", action="store_true", help="download the pinned plan")
    parser.add_argument("--bundle", type=Path, default=BUNDLE)
    parser.add_argument("--extract-to", type=Path, help="write the blocks to a new directory")
    parser.add_argument("--write-sums", action="store_true", help=f"rewrite {SUMS.name}")
    args = parser.parse_args(argv)

    try:
        files = extract_blocks(load_plan(args.plan, args.fetch))
    except (ValueError, OSError) as e:
        print(f"✘ {e}", file=sys.stderr)
        return 1

    if args.extract_to:
        args.extract_to.mkdir(parents=True, exist_ok=False)
        for name, body in files.items():
            dest = args.extract_to / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
        print(f"✔︎ extracted {len(files)} files to {args.extract_to}")
        return 0

    if args.write_sums:
        SUMS.write_text(sums_text(files), encoding="utf-8")
        print(f"✔︎ wrote {SUMS}")

    problems = compare(files, args.bundle)
    if SUMS.read_text(encoding="utf-8") != sums_text(files):
        problems.append(f"{SUMS.name} does not match the pinned plan")
    for p in problems:
        print(f"✘ {p}")
    status = "✔︎" if not problems else "✘"
    print(
        f"{status} reviewed copy at {PLAN_REPO}@{PLAN_COMMIT[:7]}: {len(files)} files, {len(problems)} problems"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
