# /// script
# requires-python = ">=3.11"
# dependencies = ["ruamel.yaml==0.19.1", "markdown-it-py==4.3.0"]
# ///
"""
Cross-record checks for an ultimate-explainer working directory.

Softschema validates each record file's structure. This script checks what crosses
files and what a schema cannot express: ID uniqueness, reference integrity, glossary
emphasis, status rules, private-data leaks into public output, transitive invalidation
after a change, and safe promotion of a rebuilt edition.

    uv run records.py check work/
    uv run records.py scan-private out/edition --work work/ --sentinel "PRIVATE-123"
    uv run records.py invalidate work/manifest.yaml --previous old/manifest.yaml
    uv run records.py invalidate work/manifest.yaml --changed src-paper
    uv run records.py promote out/staging out/edition --manifest work/manifest.yaml --work work/
    uv run records.py promote out/staging out/edition --manifest work/manifest.yaml --no-register

Exit status: 0 when every check passes, 1 when a check fails, 2 for usage or input errors,
and 3 when nothing failed but some output could not be checked (reported as not run).
Judgment about whether evidence supports a claim stays with a reviewer.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from markdown_it import MarkdownIt
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

# File name -> (collection key inside the payload, kind label).
RECORD_FILES = {
    "sources.yaml": ("items", "source"),
    "claims.yaml": ("items", "claim"),
    "citation-checks.yaml": ("items", "citation-check"),
    "glossary.yaml": ("terms", "term"),
    "crosswalk.yaml": ("links", "crosswalk-link"),
    "findings.yaml": ("items", "finding"),
    "clarifications.md": ("items", "clarification"),
    "faq.yaml": ("entries", "faq-entry"),
}
MANIFEST = "manifest.yaml"
REGISTER = "clarifications.md"
REGISTER_CONTRACT = "ultimate_explainer:ClarificationRegister/v1"
ITEM_KINDS = {"clarification-needed", "review-needed", "research-needed", "check-blocked"}
ITEM_STATES = {"open", "resolved", "deferred"}
# Register fields that may hold only public record IDs, and whether a gate may stand in.
ID_FIELDS = {"affects": True, "evidence_checked": False, "blocks": True, "evidence_refs": False}
# Register fields that name a snapshot, which may be a revision the edition publishes.
SNAPSHOT_FIELDS = {"snapshot", "checked_snapshot"}
# Register fields whose every value is private text.
TEXT_FIELDS = {"question", "consequence", "request_ref", "revisit_when", "summary"}
ITEM_FIELDS = {
    "id",
    "kind",
    "state",
    "snapshot",
    "affects",
    "evidence_checked",
    "question",
    "consequence",
    "blocks",
    "request_ref",
    "resolution",
    "revisit_when",
    "reader_note",
    "reader_note_approved",
    "quotes",
}
RESOLUTION_FIELDS = {"summary", "evidence_refs", "checked_snapshot"}
# Names of register fields and sections, which are structure rather than private text.
REGISTER_KEYS = ITEM_FIELDS | RESOLUTION_FIELDS | {"items", "clarifications"}

# The renderer's asset folder in an edition: the only files a caller's exemption hook
# may vouch for (see promote).
RENDERER_DIR = "_kpress"

# Recipe IDs and gates a clarification may block besides record IDs.
GATE_IDS = {
    "release",
    "editions",
    "prepare-sources",
    "read-a-repository",
    "research-context-and-evidence",
    "write-the-explainer",
    "build-a-glossary",
    "build-a-crosswalk",
    "explain-visually",
    "build-an-faq",
    "review-technical-claims",
    "review-structure",
    "improve-by-adversarial-review",
    "edit-and-evaluate",
    "build-local-editions",
    "publish-to-github-pages",
}
EVIDENCE_VERDICTS = {"supported", "partial", "unsupported", "unverified"}
NAVIGATION_VERDICTS = {"reaches", "misses", "unverified"}
SUPPORTING_ROLES = {"supports", "partially-supports", "check"}
# A code or test end names a file path plus a line range or a qualified symbol.
CODE_LOCATOR_RE = re.compile(r"^[^\s#:]*/[^\s#:]+(#L\d+(-L\d+)?|::[\w.]+)$")

_yaml = YAML(typ="safe")
_md = MarkdownIt()


@dataclass
class Result:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    not_run: list[str] = field(default_factory=list)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def report(self, label: str) -> int:
        for e in self.errors:
            print(f"✘ {e}")
        for w in self.warnings:
            print(f"⚠ {w}")
        for n in self.not_run:
            print(f"∅ not run: {n}")
        status = "✘" if self.errors else "∅" if self.not_run else "✔︎"
        summary = f"{len(self.errors)} errors, {len(self.warnings)} warnings"
        if self.not_run:
            summary += f", {len(self.not_run)} not run"
        print(f"{status} {label}: {summary}")
        return self.exit_code()

    def exit_code(self) -> int:
        """1 when a check failed, else 3 when something could not be checked, else 0."""
        return 1 if self.errors else 3 if self.not_run else 0


class InputError(Exception):
    pass


# ---- Loading ----


def load_payload(path: Path) -> dict[str, Any]:
    """Read a softschema artifact and return its payload (the envelope value)."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        if not text.startswith("---\n"):
            raise InputError(f"{path}: expected YAML frontmatter")
        end = text.find("\n---\n", 4)
        if end < 0:
            raise InputError(f"{path}: unterminated frontmatter")
        doc = _yaml.load(text[4:end])
    else:
        doc = _yaml.load(text)
    if not isinstance(doc, dict):
        raise InputError(f"{path}: expected a mapping")
    meta = doc.get("softschema") or {}
    envelope = meta.get("envelope")
    if envelope:
        payload = doc.get(envelope)
    else:
        payload = {k: v for k, v in doc.items() if k != "softschema"}
    if not isinstance(payload, dict):
        raise InputError(f"{path}: payload under {envelope!r} is not a mapping")
    return payload


@dataclass
class Records:
    collections: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    payloads: dict[str, dict[str, Any]] = field(default_factory=dict)

    def items(self, name: str) -> list[dict[str, Any]]:
        return self.collections.get(name, [])

    def ids(self, name: str) -> set[str]:
        return {str(i["id"]) for i in self.items(name) if "id" in i}


def load_records(work: Path) -> Records:
    recs = Records()
    for name, (key, _) in RECORD_FILES.items():
        path = work / name
        if not path.is_file():
            continue
        payload = load_payload(path)
        recs.payloads[name] = payload
        coll = payload.get(key) or []
        if not isinstance(coll, list):
            raise InputError(f"{path}: {key!r} is not a list")
        recs.collections[name] = coll
    return recs


# ---- Glossary emphasis ----


def expected_bold(term: dict[str, Any]) -> str:
    """
    The single bold span a defining sentence must contain.

    An abbreviation displays as `(ABBR)` and each synonym as `or X`, so a term with an
    abbreviation and a synonym displays as `Label (ABBR or X)` and a term with one
    synonym as `Label (or X)`.
    """
    parts: list[str] = []
    if term.get("abbreviation"):
        parts.append(str(term["abbreviation"]))
    parts += [f"or {s}" for s in term.get("synonyms") or []]
    label = str(term["label"])
    return f"{label} ({' '.join(parts)})" if parts else label


def bold_spans(markdown: str) -> tuple[list[str], list[str]]:
    """Return plain-text bold spans and any problems with their markup."""
    problems: list[str] = []
    spans: list[str] = []
    tokens = _md.parseInline(markdown)[0].children or []
    for i, tok in enumerate(tokens):
        if tok.type != "strong_open":
            continue
        inner, close = (tokens[i + 1 : i + 3] + [None, None])[:2]
        if tok.markup != "**":
            problems.append("use ** for bold, not __")
        if inner is None or close is None or inner.type != "text" or close.type != "strong_close":
            problems.append("use plain text inside each bold span")
            continue
        spans.append(inner.content)
    if re.search(r"<(?:b|strong)\b", markdown, re.IGNORECASE):
        problems.append("use Markdown ** rather than HTML bold")
    return spans, problems


def check_definition(term: dict[str, Any]) -> list[str]:
    tid = term.get("id", "?")
    definition = str(term.get("definition", ""))
    spans, problems = bold_spans(definition)
    want = expected_bold(term)
    out = [f"glossary {tid}: {p}" for p in problems]
    if [s.casefold() for s in spans] != [want.casefold()]:
        found = ", ".join(f"**{s}**" for s in spans) or "none"
        out.append(
            f"glossary {tid}: bold exactly **{want}** in the defining sentence (found {found})"
        )
    for fname in ("detail", "example"):
        extra, _ = bold_spans(str(term.get(fname, "")))
        if extra:
            out.append(f"glossary {tid}: reserve bold for the defining sentence (found in {fname})")
    if term.get("exception"):
        return []  # A recorded editorial exception replaces the style checks.
    return out


# ---- Cross-record checks ----


def check_records(work: Path) -> Result:
    res = Result()
    recs = load_records(work)
    if not recs.collections:
        res.error(f"{work}: no record files found ({', '.join(RECORD_FILES)})")
        return res

    # Unique IDs within each collection and across the shared ID space.
    owner: dict[str, str] = {}
    for name, items in recs.collections.items():
        seen: set[str] = set()
        for item in items:
            iid = item.get("id")
            if iid is None:
                continue
            iid = str(iid)
            if iid in seen:
                res.error(f"{name}: duplicate ID {iid}")
            seen.add(iid)
            if iid in owner and owner[iid] != name:
                res.error(f"ID {iid} is used in both {owner[iid]} and {name}")
            owner.setdefault(iid, name)
    known = set(owner)

    def ref(where: str, value: Any, pool: set[str], what: str, why: str = "") -> None:
        if value is not None and str(value) not in pool:
            res.error(f"{where}: unknown {what} {value}" + (f" ({why})" if why else ""))

    def index_ref(name: str, what: str) -> Callable[[str, Any], None]:
        """Check references into a record file; with the file absent, every one fails."""
        pool = recs.ids(name)
        why = "" if name in recs.collections else f"{name} is missing"
        return lambda where, value: ref(where, value, pool, what, why)

    source_ref = index_ref("sources.yaml", "source")
    claim_ref = index_ref("claims.yaml", "claim")
    term_ref = index_ref("glossary.yaml", "term")
    check_ref = index_ref("citation-checks.yaml", "citation check")

    def group_ref(where: str, value: Any, payload: dict[str, Any], name: str) -> None:
        groups = set((payload.get("groups") or {}).keys())
        ref(where, value, groups, "group", "" if groups else f"{name} has no groups map")

    for src in recs.items("sources.yaml"):
        for rel in src.get("relationships") or []:
            source_ref(f"source {src.get('id')}", rel.get("source_id"))

    for c in recs.items("claims.yaml"):
        where = f"claim {c.get('id')}"
        for ev in c.get("evidence") or []:
            source_ref(where, ev.get("source_id"))
        for dep in c.get("depends_on") or []:
            claim_ref(where, dep)
        status = c.get("evidence_status")
        roles = {ev.get("role") for ev in c.get("evidence") or []}
        if status != "unresolved" and not roles & SUPPORTING_ROLES:
            res.error(f"{where}: evidence status {status} needs a supporting evidence item")
        if status in {"reproduced", "formally-checked"} and "check" not in roles:
            res.error(f"{where}: evidence status {status} needs a recorded check (role: check)")
        if c.get("rung") in {"judgment", "interpretation", "implication"} and not (
            c.get("warrant") or c.get("assumptions")
        ):
            res.error(f"{where}: rung {c.get('rung')} needs a warrant or named assumptions")

    for chk in recs.items("citation-checks.yaml"):
        where = f"citation check {chk.get('id')}"
        purpose, verdict = chk.get("purpose"), chk.get("verdict")
        if purpose == "evidence":
            if verdict not in EVIDENCE_VERDICTS:
                res.error(f"{where}: evidence verdict must be one of {sorted(EVIDENCE_VERDICTS)}")
            if not chk.get("claim_id"):
                res.error(f"{where}: an evidence check names its claim_id")
            if chk.get("target_kind") != "internal-anchor" and not chk.get("source_id"):
                res.error(f"{where}: external evidence names its source_id")
            if chk.get("method") in {"resolver", "structural"} and verdict in {
                "supported",
                "partial",
            }:
                res.error(
                    f"{where}: a {chk.get('method')} check establishes reachability, not support"
                )
        elif purpose == "navigation" and verdict not in NAVIGATION_VERDICTS:
            res.error(f"{where}: navigation verdict must be one of {sorted(NAVIGATION_VERDICTS)}")
        claim_ref(where, chk.get("claim_id"))
        source_ref(where, chk.get("source_id"))

    gloss = recs.payloads.get("glossary.yaml", {})
    for t in recs.items("glossary.yaml"):
        where = f"glossary {t.get('id')}"
        res.errors.extend(check_definition(t))
        for s in t.get("sources") or []:
            source_ref(where, s.get("source_id"))
        for r in t.get("related") or []:
            term_ref(where, r)
        group_ref(where, t.get("group"), gloss, "glossary.yaml")

    for link in recs.items("crosswalk.yaml"):
        where = f"crosswalk {link.get('id')}"
        claim_ref(where, link.get("claim_id"))
        for end_name in ("from", "to"):
            end = link.get(end_name) or {}
            source_ref(f"{where} {end_name}", end.get("source_id"))
        for cid in link.get("check_ids") or []:
            check_ref(where, cid)
        kinds = {(link.get("from") or {}).get("kind"), (link.get("to") or {}).get("kind")}
        relation = link.get("relation")
        if relation == "imports" and "lean-declaration" in kinds:
            res.error(f"{where}: `imports` relates modules; use proof-depends-on for declarations")
        if relation == "proof-depends-on" and kinds != {"lean-declaration"}:
            res.error(f"{where}: proof-depends-on needs a Lean declaration at both ends")
        if link.get("coverage") == "full" and link.get("scope_difference"):
            res.error(f"{where}: full coverage conflicts with the recorded scope difference")
        if link.get("explicitness") == "inferred" and not link.get("basis"):
            res.error(f"{where}: an inferred link needs its basis")
        if link.get("status") == "checked" and not link.get("check_ids"):
            res.error(f"{where}: a checked link names the checks that support it")
        for end_name in ("from", "to"):
            end = link.get(end_name) or {}
            if end.get("kind") in {"code", "test"} and not CODE_LOCATOR_RE.match(
                str(end.get("locator", ""))
            ):
                res.error(
                    f"{where} {end_name}: a {end.get('kind')} locator names a path and a line range "
                    "(path#L10-L20) or qualified symbol (path::module.name)"
                )

    for f in recs.items("findings.yaml"):
        where = f"finding {f.get('id')}"
        for a in f.get("affected") or []:
            ref(where, a, known | GATE_IDS, "record")
        retest = f.get("retest") or {}
        if f.get("disposition") == "fixed" and retest.get("result") != "pass":
            res.error(f"{where}: a fixed finding needs a passing retest")

    clar_ids = recs.ids("clarifications.md")
    for q in recs.items("clarifications.md"):
        where = f"clarification {q.get('id')}"
        state = q.get("state")
        if state == "resolved" and not q.get("resolution"):
            res.error(f"{where}: a resolved item needs a resolution")
        if state == "deferred" and not q.get("revisit_when"):
            res.error(f"{where}: a deferred item needs revisit_when")
        if state == "open" and q.get("resolution"):
            res.error(f"{where}: an open item has a resolution; resolve it or reopen deliberately")
        for a in q.get("affects") or []:
            ref(where, a, known | GATE_IDS, "record")
        for e in q.get("evidence_checked") or []:
            ref(where, e, known, "record")
        for b in q.get("blocks") or []:
            ref(where, b, known | GATE_IDS, "record or gate")
        for e in (q.get("resolution") or {}).get("evidence_refs") or []:
            ref(where, e, known, "record")
        if q.get("reader_note") and not q.get("reader_note_approved"):
            res.warnings.append(f"{where}: reader note is not approved and will not be exported")

    faq = recs.payloads.get("faq.yaml", {})
    for e in recs.items("faq.yaml"):
        where = f"faq {e.get('id')}"
        if e.get("status") != "answered" and not e.get("outstanding"):
            res.error(f"{where}: an open status needs the outstanding point")
        if e.get("id") in clar_ids:
            res.error(f"{where}: public FAQ ID reuses a private clarification ID")
        group_ref(where, e.get("group"), faq, "faq.yaml")
        for loc in e.get("locators") or []:
            source_ref(where, loc.get("source_id"))
        for cid in e.get("claim_ids") or []:
            claim_ref(where, cid)

    manifest = work / MANIFEST
    if manifest.is_file():
        res.errors.extend(check_manifest(load_payload(manifest)))
    return res


# ---- Manifest, invalidation, and promotion ----


def graph_nodes(m: dict[str, Any]) -> dict[str, dict[str, Any]]:
    nodes: dict[str, dict[str, Any]] = {}
    for section in ("inputs", "artifacts", "checks"):
        for item in m.get(section) or []:
            nodes[str(item["id"])] = {**item, "_section": section}
    return nodes


def check_manifest(m: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    nodes = graph_nodes(m)
    count = sum(len(m.get(s) or []) for s in ("inputs", "artifacts", "checks"))
    if len(nodes) != count:
        problems.append("manifest: inputs, artifacts, and checks must have unique IDs")
    for nid, node in nodes.items():
        for dep in node.get("depends_on") or []:
            if dep not in nodes:
                problems.append(f"manifest {nid}: depends on unknown {dep}")
    # Cycle detection.
    state: dict[str, int] = {}

    def visit(n: str, path: list[str]) -> None:
        if state.get(n) == 1:
            problems.append(f"manifest: dependency cycle {' -> '.join([*path, n])}")
            return
        if state.get(n) == 2:
            return
        state[n] = 1
        for d in nodes.get(n, {}).get("depends_on") or []:
            if d in nodes:
                visit(d, [*path, n])
        state[n] = 2

    for n in nodes:
        visit(n, [])
    for recipe in m.get("recipes") or []:
        for rid in recipe.get("reused") or []:
            if rid not in nodes:
                problems.append(
                    f"manifest recipe {recipe.get('id')}: reused {rid} is not an input, "
                    "artifact, or check"
                )
    for item in m.get("checks") or []:
        if item.get("reused_from") and not item.get("note"):
            problems.append(f"manifest {item['id']}: a reused check records the reason in note")
    if m.get("faq_enabled") is False:
        for a in m.get("artifacts") or []:
            if a.get("public") and "faq" in str(a.get("path", "")).lower():
                problems.append(f"manifest {a['id']}: FAQ is disabled but {a['path']} is public")
    return problems


def dependents(m: dict[str, Any], changed: Iterable[str]) -> list[str]:
    """Return every artifact and check that transitively depends on a changed node."""
    nodes = graph_nodes(m)
    users: dict[str, set[str]] = {n: set() for n in nodes}
    for nid, node in nodes.items():
        for dep in node.get("depends_on") or []:
            users.setdefault(dep, set()).add(nid)
    affected: set[str] = set()
    frontier = [c for c in changed]
    while frontier:
        cur = frontier.pop()
        for u in users.get(cur, ()):
            if u not in affected:
                affected.add(u)
                frontier.append(u)
    order = list(nodes)
    return sorted(affected, key=lambda n: order.index(n) if n in order else len(order))


def changed_inputs(current: dict[str, Any], previous: dict[str, Any]) -> list[str]:
    cur = {i["id"]: i.get("fingerprint") for i in current.get("inputs") or []}
    old = {i["id"]: i.get("fingerprint") for i in previous.get("inputs") or []}
    changed = [i for i in cur if old.get(i) != cur[i]]
    removed = [i for i in old if i not in cur]
    return changed + removed


def cmd_invalidate(args: argparse.Namespace) -> int:
    m = load_payload(args.manifest)
    changed = list(args.changed or [])
    if args.previous:
        changed += changed_inputs(m, load_payload(args.previous))
    nodes = graph_nodes(m)
    unknown = [c for c in changed if c not in nodes]
    affected = dependents(m, changed)
    report = {
        "changed": changed,
        "unknown": unknown,
        "stale_artifacts": [a for a in affected if nodes[a]["_section"] == "artifacts"],
        "stale_checks": [c for c in affected if nodes[c]["_section"] == "checks"],
    }
    print(json.dumps(report, indent=2))
    return 2 if unknown and not args.previous else 0


def promote(
    staging: Path,
    edition: Path,
    manifest: dict[str, Any],
    work: Path | Sequence[Path] | None,
    sentinels: Sequence[str] | None = None,
    *,
    public: Sequence[Path] = (),
    public_texts: Sequence[Path] = (),
    published: Sequence[Path] = (),
    no_register: bool = False,
    near: Sequence[Path] = (),
    declaration: str = "--no-register",
    exempt: Callable[[Path, tuple[str, ...]], Iterable[str] | None] | None = None,
    verify: Callable[[Path], Iterable[str]] | None = None,
) -> Result:
    """
    Replace the edition with staging only when every recorded check passed.

    Staging is first copied beside the edition, following links, and every check below
    reads that copy, never staging, so the published bytes are exactly the bytes checked;
    a write to staging during or after the copy cannot reach the edition unscanned. The
    private-data scan runs against the run's clarification register in each `work`
    directory (and in each `public` records directory that holds one) and for
    `sentinels`. Promotion needs a register: a missing `work`, or a working directory
    without one, is an error, never "nothing is private". Only `no_register=True`, which
    the operator's --no-register flag sets, declares that the run keeps none. Output the
    scan could not read blocks promotion, and its warnings are passed on.

    Two hooks let a caller check what it can vouch for, on the copy. `exempt(copy,
    not_run)` returns the not-run entries it vouches for, such as check.py for the fonts
    KPress ships; only entries for files under `_kpress/` leave the list, and the hook
    never sees the errors. `verify(copy)` returns errors to add, such as check.py's
    digest checks. A hook that fails vouches for nothing and blocks promotion.

    An empty `checks` list passes here, for a caller that ran its own checks;
    `cmd_promote`, which has only the manifest as evidence, requires checks.
    """
    res = Result()
    if not staging.is_dir():
        res.error(f"{staging}: staging directory is missing")
        return res
    src, dest = staging.resolve(), edition.resolve()
    if src == dest or src.is_relative_to(dest) or dest.is_relative_to(src):
        res.error(f"{staging} and {edition} overlap; build into a separate staging directory")
        return res
    # Promotion deletes and renames these folders, so staging inside one would be lost
    # along with the edition it replaces.
    for aside in swap_folders(edition):
        if src.is_relative_to(aside.resolve()):
            res.error(
                f"{staging} is inside {aside.name}, which promotion replaces;"
                " build into a separate staging directory"
            )
            return res
    bad = [c["id"] for c in manifest.get("checks") or [] if c.get("status") != "passed"]
    if bad:
        res.error(f"checks not passed: {', '.join(bad)}")
    res.errors.extend(check_manifest(manifest))
    if res.errors:
        res.error(f"kept the last complete edition at {edition}")
        return res
    incoming = copy_beside(staging, edition, res)
    if incoming is None:
        return res
    for a in manifest.get("artifacts") or []:
        if a.get("public"):
            rel = Path(str(a["path"]))
            if rel.is_absolute() or ".." in rel.parts:
                res.error(f"artifact {a['id']}: public path must be relative to the edition root")
            elif not (incoming / rel).exists():
                res.error(f"artifact {a['id']}: {rel} is missing from staging")
    leak = scan_private(
        incoming,
        work,
        sentinels or [],
        public=public,
        public_texts=public_texts,
        published=published,
        no_register=no_register,
        near=near,
        declaration=declaration,
        promoting=True,
    )
    if exempt is not None:
        try:
            vouched = set(exempt(incoming, tuple(leak.not_run)) or ())
        except Exception as e:  # A failing hook vouches for nothing.
            res.error(f"the exemption hook failed, so it vouches for nothing: {e!r}")
            vouched = set()
        cleared = [n for n in leak.not_run if n in vouched and n.startswith(f"{RENDERER_DIR}/")]
        leak.not_run = [n for n in leak.not_run if n not in cleared]
        if cleared:
            leak.warnings.append(
                f"{len(cleared)} files under {RENDERER_DIR}/ the scan cannot read as text"
                " were vouched for by the caller"
            )
    if verify is not None:
        try:
            res.errors.extend(str(e) for e in verify(incoming))
        except Exception as e:
            res.error(f"the verification hook failed: {e!r}")
    res.errors.extend(leak.errors)
    res.warnings.extend(leak.warnings)
    res.not_run.extend(leak.not_run)
    # The scan above already refuses a missing register. This check stands on its own,
    # so no later change to how registers are located can turn an empty scan into a pass.
    if not no_register and not leak.register_needles:
        res.error("no register text was scanned for; the run's register is required")
    if res.not_run:
        res.error("some output could not be scanned for private text (see not run)")
    if res.errors:
        shutil.rmtree(incoming, ignore_errors=True)
        res.error(f"kept the last complete edition at {edition}")
        return res
    placed, kept = swap_in(incoming, edition, res)
    if placed:
        shutil.rmtree(staging, ignore_errors=True)
        prior = f"prior edition kept at {kept}" if kept else "there was no prior edition to keep"
        print(f"promoted {staging} -> {edition}; {prior}")
    return res


def swap_folders(edition: Path) -> tuple[Path, Path, Path]:
    """The folders beside `edition` that promotion uses: incoming, outgoing, previous."""
    return (
        edition.with_name(f".{edition.name}.incoming"),
        edition.with_name(f".{edition.name}.outgoing"),
        edition.with_name(edition.name + ".previous"),
    )


def replace_folder(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    src.rename(dest)


def copy_beside(staging: Path, edition: Path, res: Result) -> Path | None:
    """
    Copy staging to `.<edition>.incoming` beside the edition and return the copy, or
    None when it fails. Links are followed, so the copy holds plain files, and every
    later rename stays on one filesystem even when staging is elsewhere. An interrupted
    earlier swap is finished first.
    """
    incoming, outgoing, previous = swap_folders(edition)
    try:
        if outgoing.exists() and edition.exists():  # An interrupted swap ended here.
            replace_folder(outgoing, previous)
        elif outgoing.exists():  # An interrupted swap set the last edition aside here.
            outgoing.rename(edition)
        if incoming.exists():
            shutil.rmtree(incoming)
        shutil.copytree(staging, incoming, symlinks=False)
    except OSError as e:
        shutil.rmtree(incoming, ignore_errors=True)
        res.error(f"could not copy {staging} beside {edition}: {e}")
        res.error(f"kept the last complete edition at {edition}")
        return None
    return incoming


def swap_in(incoming: Path, edition: Path, res: Result) -> tuple[bool, Path | None]:
    """
    Replace `edition` with the checked copy `incoming` and keep the replaced edition as
    `<edition>.previous`. Return whether the new edition is in place and where the
    replaced edition was kept, or None when there was none. If the final rename fails,
    the replaced edition is put back, so the edition path keeps the last complete edition.
    """
    _, outgoing, previous = swap_folders(edition)
    had_edition = edition.exists()
    try:
        if had_edition:
            edition.rename(outgoing)
        incoming.rename(edition)
    except OSError as e:
        res.error(f"could not move the new edition into place: {e}")
        try:
            if had_edition and not edition.exists():
                outgoing.rename(edition)
            res.error(f"kept the last complete edition at {edition}")
        except OSError as restore:
            res.error(f"the last complete edition is at {outgoing}; restore failed: {restore}")
        shutil.rmtree(incoming, ignore_errors=True)
        return False, None
    kept: Path | None = None
    if had_edition:
        try:
            replace_folder(outgoing, previous)
            kept = previous
        except OSError as e:
            res.warnings.append(f"the replaced edition stays at {outgoing}: {e}")
            kept = outgoing
    return True, kept


def cmd_promote(args: argparse.Namespace) -> int:
    if args.work is None and not args.no_register:
        # A missing flag must not read as "nothing is private": say where the register is.
        print(
            f"✘ promote needs --work DIR, the working directory that holds the run's {REGISTER}",
            file=sys.stderr,
        )
        return 2
    manifest = load_payload(args.manifest)
    if not manifest.get("checks"):
        # Here the manifest is the only evidence, so an empty list proves nothing.
        res = Result()
        res.error(f"{args.manifest}: records no checks, so nothing shows the edition passed")
        res.error(f"kept the last complete edition at {args.edition}")
        return res.report("promote")
    res = promote(
        args.staging,
        args.edition,
        manifest,
        args.work,
        args.sentinel or [],
        public=[args.records] if args.records else [],
        public_texts=args.public_text or [],
        no_register=args.no_register,
        near=[args.manifest.parent],
    )
    return res.report("promote")


# ---- Private-data scan ----


# Needles with at least this many letters and digits match anywhere in scanned text,
# even across word breaks and tags; shorter ones, such as IDs, match whole words only.
# It is also the shortest sentence, table cell, or line looked for on its own: a shorter
# fragment, such as a heading or "Notes", would match ordinary public text.
LONG_NEEDLE = 20

_TAG_RE = re.compile(r"<[^>]*>")
_JSON_UNICODE_RE = re.compile(r"\\u([0-9a-fA-F]{4})")
_JSON_SPACE_RE = re.compile(r"\\[nrt]")
# A Markdown link or image: its text, then its target and an optional title.
_MD_LINK_RE = re.compile(r"!?\[([^\]]*)\]\(\s*<?([^)\s>]*)>?(?:\s+[^)]*)?\)")
# An autolink or a bracketed address, such as <https://...> or <name@example.org>.
_AUTOLINK_RE = re.compile(
    r"<((?:[a-z][a-z0-9+.-]*:|www\.)[^<>\s]+|[^<>\s@]+@[^<>\s]+)>", re.IGNORECASE
)
_URL_RE = re.compile(r"(?:\b[a-z][a-z0-9+.-]*://|\bwww\.)[^\s<>()\[\]\"'`]+", re.IGNORECASE)
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Letters and digits, in any script.
_WORD_RE = re.compile(r"[^\W_]+")
# The end of a sentence: its mark, any closing quotes, brackets, or emphasis, and a space.
_SENTENCE_END_RE = re.compile(r"(?<=[.?!;])[\"'\u201d\u2019)\]*_]*\s+")
_TYPOGRAPHY = str.maketrans(
    {
        **dict.fromkeys("\u2018\u2019\u201a\u201b\u2032", "'"),
        **dict.fromkeys("\u201c\u201d\u201e\u201f\u2033", '"'),
        **dict.fromkeys("\u2010\u2011\u2012\u2013\u2014\u2015\u2212", "-"),
        **dict.fromkeys("\u00ad\u200b\u200c\u200d\u2060\ufeff"),
    }
)


def fold(text: str) -> str:
    """
    Decode HTML entities and JSON `\\uXXXX` escapes, fold Unicode compatibility forms
    (NFKC), drop invisible characters such as soft hyphens, and fold case.
    """
    s = html.unescape(text)
    s = _JSON_UNICODE_RE.sub(lambda m: chr(int(m[1], 16)), s)
    s = _JSON_SPACE_RE.sub(" ", s)
    return unicodedata.normalize("NFKC", s).translate(_TYPOGRAPHY).casefold()


def words(text: str) -> str:
    """
    The letters and digits of `text`, folded, as space-separated words.

    Needles and scanned text are compared in this form, so punctuation, dashes, quotes,
    markup characters, line breaks, and spacing never decide a match.
    """
    return " ".join(_WORD_RE.findall(fold(text)))


def link_text(text: str) -> str:
    """`text` without HTML tags or autolinks, and with each Markdown link reduced to its text."""
    return _MD_LINK_RE.sub(r" \1 ", _AUTOLINK_RE.sub(" ", _TAG_RE.sub(" ", text)))


def link_targets(text: str) -> list[str]:
    """Every Markdown link target, autolink, URL, and email address in `text`."""
    found = [m[2] for m in _MD_LINK_RE.finditer(text) if m[2]]
    return found + _AUTOLINK_RE.findall(text) + _URL_RE.findall(text) + _EMAIL_RE.findall(text)


def fragments(text: str) -> list[str]:
    """
    Each line, sentence, and table cell of `text` with at least LONG_NEEDLE letters and
    digits. A sentence may wrap across lines; a blank line ends a paragraph.
    """
    lines = text.splitlines()
    parts = list(lines)
    for paragraph in re.split(r"\n[ \t]*\n", text):
        parts += _SENTENCE_END_RE.split(" ".join(paragraph.split()))
    parts += [cell for line in lines if "|" in line for cell in line.split("|")]
    return [part for part in parts if len(words(part).replace(" ", "")) >= LONG_NEEDLE]


@dataclass(frozen=True)
class Private:
    """
    One piece of private text. A `whole` piece is looked for as itself, at any length, as
    well as by its sentences, cells, and lines; other text only by those. An `always`
    piece, such as an ID or a sentinel, is looked for even when it matches a public
    identifier or a declared quote.
    """

    text: str
    whole: bool = True
    always: bool = False


@dataclass(frozen=True)
class Needle:
    """One form of a private string the scan looks for."""

    words: str
    text: str
    source: str

    @property
    def key(self) -> str:
        return self.words.replace(" ", "")


def needles_for(
    private: Private, public: PublicRecords, quotes: Sequence[str] = ()
) -> tuple[list[Needle], list[tuple[str, str]]]:
    """
    The forms of one piece of private text the scan looks for, and those it does not.

    A whole piece is looked for as itself and with its links reduced to their text, and
    every piece by each sentence, table cell, and line long enough to look for alone,
    and by each link target, autolink, URL, and email address in it. Markup and links
    are removed from needles only, never from scanned text, so a private URL inside a
    link still matches. Only two kinds of form are not looked for, each returned with
    its reason: a form that is exactly an identifier the public records hold, such as a
    record ID, revision, URL, file locator, or source title, and a form inside a quote
    the register declares. Prose in a record file never makes a form public.
    """
    text = private.text
    forms = [text, link_text(text)] if private.whole else []
    forms += [*fragments(text), *fragments(link_text(text)), *link_targets(text)]
    found: list[Needle] = []
    skipped: list[tuple[str, str]] = []
    for form in dict.fromkeys(" ".join(f.split()) for f in forms):
        w = words(form)
        if not w:
            continue
        if not private.always and public.identifier(w):
            skipped.append((form, "a public identifier"))
        elif not private.always and any(f" {w} " in f" {q} " for q in quotes):
            skipped.append((form, "a declared quote"))
        else:
            found.append(Needle(w, form, text))
    return found, skipped


class Haystack:
    """Scanned text in the forms needles are compared with."""

    def __init__(self, text: str) -> None:
        raw = fold(text)
        # The raw form keeps tags, attributes, and link targets, so a leak in any of them
        # shows; the second form also drops tags and link targets, so text a tag or link
        # interrupts still matches.
        self.bounded: list[str] = [
            f" {' '.join(_WORD_RE.findall(v))} " for v in (raw, link_text(raw))
        ]
        self.squashed: list[str] = [b.replace(" ", "") for b in self.bounded]

    def holds(self, needle: Needle) -> bool:
        if len(needle.key) >= LONG_NEEDLE:
            return any(needle.key in s for s in self.squashed)
        return any(f" {needle.words} " in b for b in self.bounded)


def scalar_strings(value: Any) -> list[str]:
    """
    Every string, number, or date in `value`, at any depth, and every mapping key other
    than a register field name, such as an ID used as a key.
    """
    if isinstance(value, dict):
        return [
            s
            for k, v in value.items()
            for s in [*([] if k in REGISTER_KEYS else [str(k)]), *scalar_strings(v)]
        ]
    if isinstance(value, list):
        return [s for v in value for s in scalar_strings(v)]
    if value is None or isinstance(value, bool):
        return []
    return [str(value)]


# Record fields whose values are identifiers rather than prose: IDs and references to
# them, revisions, fingerprints, locators, paths, and URLs.
_IDENTIFIER_KEY_RE = re.compile(
    r"(?:^|_)(?:id|ids|revision|version|fingerprint|checksum|locators?|path|ref|url)$"
)
# Identifiers inside any record value: file paths, file names, SHAs, and line ranges.
_PATH_RE = re.compile(r"[\w.~-]+(?:/[\w.~-]+)+")
_FILE_RE = re.compile(
    r"[\w.~-]+\.(?:md|markdown|py|tex|pdf|ya?ml|json|lean|txt|html?|ipynb|bib|csv|rst"
    r"|toml|svg|png|jpe?g|rs|ts|js|go|java|c|h|cpp|sh)\b",
    re.IGNORECASE,
)
_HEX_RE = re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,}\b", re.IGNORECASE)
_LINES_RE = re.compile(r"\bL\d+(?:-L\d+)?\b")
_PUNCTUATION = ".,;:()[]{}'\""
# Records an edition publishes as files: output to scan, never a source of public text.
PUBLISHED_RECORDS = {"faq.yaml", "glossary.yaml"}


@dataclass
class PublicRecords:
    """
    What the run's public records declare public: the identifiers they hold, and their
    text, which a quote the register declares must come from.
    """

    ids: set[str] = field(default_factory=set)
    # The words of each whole identifier: record IDs, revisions and SHAs, URLs and their
    # path segments (such as a repository or file name), file paths, line ranges, and
    # identifier fields such as locators and snapshots.
    names: set[str] = field(default_factory=set)
    titles: set[str] = field(default_factory=set)
    hexes: set[str] = field(default_factory=set)
    snapshots: list[str] = field(default_factory=list)
    # Public source text, as space-bounded words, for checking declared quotes.
    texts: list[str] = field(default_factory=list)

    def identifier(self, w: str) -> bool:
        """Whether these words are exactly one identifier the public records hold."""
        return w in self.names or w in self.titles

    def holds_quote(self, w: str) -> bool:
        """Whether public source text holds these words, on word boundaries."""
        return bool(w) and any(f" {w} " in t for t in self.texts)

    def names_run(self, run: list[str]) -> bool:
        """
        Whether a run of a snapshot's words names one public identifier: exactly an
        identifier (a source title does not count), an abbreviation of a revision or SHA,
        or a run a public record's own snapshot holds together with a revision or a line
        range, as in `repo <sha> explainer L490-L559`.
        """
        w = words(" ".join(run))
        if not w or w in self.names:
            return True
        tokens = [t.strip(_PUNCTUATION) for t in run]
        if len(run) == 1 and re.fullmatch(r"[0-9a-fA-F]{7,}", tokens[0]):
            return any(h.startswith(tokens[0].casefold()) for h in self.hexes)
        anchored = any(_HEX_RE.fullmatch(t) or _LINES_RE.search(t) for t in tokens)
        return len(run) > 1 and anchored and any(f" {w} " in f" {s} " for s in self.snapshots)

    def snapshot_public(self, value: str) -> bool:
        """Whether a snapshot consists only of public identifiers, word for word."""
        ws = value.split()
        covered = [True] + [False] * len(ws)
        for i in range(1, len(ws) + 1):
            covered[i] = any(covered[j] and self.names_run(ws[j:i]) for j in range(i))
        return covered[-1]


def public_records(
    dirs: Iterable[Path],
    res: Result,
    *,
    published: Iterable[Path] = (),
    texts: Iterable[Path] = (),
) -> PublicRecords:
    """
    The identifiers and public text of the record files, other than a register, in the
    public records directories `dirs`; never a working directory or the register's own
    folder unless it is also declared public.

    Record IDs come from every file. A file the edition publishes, such as faq.yaml,
    glossary.yaml, or a file in `published`, is output to scan, so it contributes only
    its record IDs. `texts` are other public source text, such as the edition's view
    sources, that a declared quote may come from.
    """
    pub = PublicRecords()
    seen: set[Path] = set()
    outputs = {p.resolve() for p in published}

    def add_name(text: str) -> None:
        if w := words(text):
            pub.names.add(w)

    def walk(value: Any, key: str, name: str, ids_only: bool) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                walk(v, str(k), name, ids_only)
        elif isinstance(value, list):
            for v in value:
                walk(v, key, name, ids_only)
        elif value is not None and not isinstance(value, bool):
            text = str(value)
            if key == "id":
                pub.ids.add(text)
                add_name(text)
            if ids_only:
                return
            pub.texts.append(f" {words(text)} ")
            if _IDENTIFIER_KEY_RE.search(key) or key in SNAPSHOT_FIELDS:
                add_name(text)
            if key in SNAPSHOT_FIELDS:
                pub.snapshots.append(words(text))
            if "revision" in key or key == "version":
                pub.hexes.add(text.casefold())
            if key == "title" and name == "sources.yaml":
                pub.titles.add(words(text))
            for url in _URL_RE.findall(text):
                add_name(url)
                for part in re.split(r"[/#?&=]", url):
                    add_name(part)
            for path in _PATH_RE.findall(text):
                add_name(path)
                for part in path.split("/"):
                    add_name(part)
            for token in [*_FILE_RE.findall(text), *_LINES_RE.findall(text)]:
                add_name(token)
            for sha in _HEX_RE.findall(text):
                pub.hexes.add(sha.casefold())
                add_name(sha)

    for d in dirs:
        for name in [*RECORD_FILES, MANIFEST]:
            path = d / name
            if name == REGISTER or not path.is_file() or path.resolve() in seen:
                continue
            seen.add(path.resolve())
            ids_only = name in PUBLISHED_RECORDS or path.resolve() in outputs
            try:
                walk(load_payload(path), "", name, ids_only)
            except (InputError, OSError, UnicodeDecodeError, YAMLError) as e:
                res.warnings.append(f"{path}: unreadable, so nothing in it counts as public: {e}")
    for path in texts:
        try:
            pub.texts.extend(Haystack(path.read_text(encoding="utf-8")).bounded)
        except (OSError, UnicodeDecodeError) as e:
            res.warnings.append(f"{path}: unreadable public source text: {e}")
    return pub


_YAML_COMMENT_RE = re.compile(r"(?:^|\s)#(.*)$", re.MULTILINE)


def label_like(word: str) -> bool:
    """Whether a word reads as a label, such as `draft-v3-private` or `rc2-final`: two or
    more parts, or letters with digits, and at least six letters and digits."""
    parts = words(word).split()
    key = "".join(parts)
    mixed = any(c.isdigit() for c in key) and any(c.isalpha() for c in key)
    return len(key) >= 6 and (len(parts) > 1 or mixed)


def register_text(
    path: Path, public: PublicRecords, res: Result
) -> tuple[list[Private], list[str]]:
    """
    The private text in a clarification register, after checking its structure, and the
    words of each quote it declares.

    The structure decides what counts as public, so it is checked first and each problem
    is an error; anything a problem leaves in doubt stays private. A register must
    declare the ClarificationRegister contract and hold only an `items` list of mappings
    with IDs and known fields. Item IDs and every text field are private. `kind` and
    `state` are public only with a value the contract allows, an ID field only for
    entries that name a public record (or, for `affects` and `blocks`, a gate), and a
    reader note only when `reader_note_approved` is the boolean true. A snapshot is
    looked for as a whole unless every word in it belongs to a public identifier; each
    label-like word that does not, such as `draft-v3-private`, is looked for too. Each
    declared quote must appear in public source text, or it is an error and stays
    private. YAML comments, the title, and the Markdown body are private too.
    """
    found: list[Private] = []
    quotes: list[str] = []

    def add(*texts: str, whole: bool = True, always: bool = False) -> None:
        found.extend(Private(t, whole, always) for t in texts if t.strip())

    def problem(msg: str) -> None:
        res.error(f"{path}: {msg}")

    text = path.read_text(encoding="utf-8")
    end = text.find("\n---\n", 4)
    if not text.startswith("---\n") or end < 0:
        raise InputError(f"{path}: expected YAML frontmatter between --- lines")
    front, body = text[4:end], text[end + 5 :]
    doc = _yaml.load(front)
    if not isinstance(doc, dict):
        raise InputError(f"{path}: expected a mapping")
    meta = doc.get("softschema")
    meta = meta if isinstance(meta, dict) else {}
    if meta.get("contract") != REGISTER_CONTRACT:
        problem(f"declares contract {meta.get('contract')!r}, not {REGISTER_CONTRACT}")
    envelope = str(meta.get("envelope") or "clarifications")
    for k, v in doc.items():
        if k not in {"title", "softschema", envelope}:
            problem(f"unknown key {k!r}")
            add(*scalar_strings(v))
    payload = doc.get(envelope)
    if not isinstance(payload, dict):
        problem(f"{envelope!r} must be a mapping holding the items list")
        add(*scalar_strings(payload))
        payload = {}
    for k, v in payload.items():
        if k != "items":
            problem(f"unknown key {k!r} under {envelope!r}")
            add(*scalar_strings(v))
    items: Any = payload.get("items")
    if "items" not in payload:
        problem("no items list")
    elif not isinstance(items, list):
        problem("items must be a list of mappings, each with an id")
        if isinstance(items, dict) and all(isinstance(v, dict) for v in items.values()):
            # Items keyed by ID: read each as an item, so its text is looked for as text.
            items = [{**v, "id": v.get("id", k)} for k, v in items.items()]
            add(*(str(k) for k in payload["items"]), always=True)
        else:
            add(*scalar_strings(items))
    entries = [q for q in items if isinstance(q, dict)] if isinstance(items, list) else []
    private_ids = {str(q["id"]) for q in entries if q.get("id") is not None}
    known = public.ids - private_ids

    def id_list(where: str, name: str, value: Any) -> None:
        allowed = known | GATE_IDS if ID_FIELDS[name] else known
        if not isinstance(value, list):
            problem(f"{where} {name} must be a list of record IDs")
            add(*scalar_strings(value))
            return
        for entry in value:
            if isinstance(entry, str) and entry in allowed:
                continue
            res.warnings.append(
                f"{path}: {where} {name} entry {entry!r} names no public record"
                f"{' or gate' if ID_FIELDS[name] else ''}, so it is treated as private text"
            )
            add(*scalar_strings(entry))

    def snapshot(value: Any) -> None:
        if isinstance(value, bool) or not isinstance(value, str | int):
            add(*scalar_strings(value))
            return
        text = str(value)
        if public.snapshot_public(text):
            res.warnings.append(
                f"{path}: not looked for, a snapshot that names only public identifiers:"
                f" {text[:60]!r}"
            )
            return
        # The whole snapshot stays a needle. A label-like word that names nothing public,
        # such as `draft-v3-private`, is looked for alone too; a plain word or number
        # alone, such as `guide` or `2`, would match ordinary text everywhere.
        labels = [w for w in text.split() if label_like(w) and not public.names_run([w])]
        add(text, *labels, always=True)

    def declared_quotes(where: str, value: Any) -> None:
        if not isinstance(value, list) or not all(isinstance(q, str) for q in value):
            problem(f"{where} quotes must be a list of text")
            add(*scalar_strings(value))
            return
        for quote in value:
            if public.holds_quote(words(quote)):
                quotes.append(words(quote))
                continue
            problem(
                f"{where} quote {quote[:60]!r} appears in no public source text: the"
                " public records (other than published files such as faq.yaml) or the"
                " edition's view sources"
            )
            add(quote)

    def text_field(where: str, name: str, value: Any) -> None:
        if isinstance(value, bool) or isinstance(value, dict | list):
            problem(f"{where} {name} must be text")
        add(*scalar_strings(value))

    for i, q in enumerate(items if isinstance(items, list) else []):
        if not isinstance(q, dict) or q.get("id") in (None, ""):
            problem(f"item {i + 1} must be a mapping with an id")
            add(*scalar_strings(q))
            continue
        where = str(q["id"])
        add(where, always=True)
        approved = q.get("reader_note_approved", False)
        if not isinstance(approved, bool):
            problem(
                f"{where} reader_note_approved must be true or false, not {approved!r};"
                " the note is treated as unapproved"
            )
        for name, value in q.items():
            if name == "id":
                continue
            if name not in ITEM_FIELDS:
                problem(f"{where} has unknown field {name!r}")
                add(*scalar_strings(value))
            elif name in {"kind", "state"}:
                if value not in (ITEM_KINDS if name == "kind" else ITEM_STATES):
                    problem(f"{where} {name} {value!r} is not one the contract allows")
                    add(*scalar_strings(value))
            elif name in ID_FIELDS:
                id_list(where, name, value)
            elif name in SNAPSHOT_FIELDS:
                snapshot(value)
            elif name == "quotes":
                declared_quotes(where, value)
            elif name == "reader_note":
                if approved is not True:
                    text_field(where, name, value)
            elif name == "resolution":
                if not isinstance(value, dict):
                    problem(f"{where} resolution must be a mapping")
                    add(*scalar_strings(value))
                    continue
                for rname, rvalue in value.items():
                    if rname not in RESOLUTION_FIELDS:
                        problem(f"{where} resolution has unknown field {rname!r}")
                        add(*scalar_strings(rvalue))
                    elif rname in ID_FIELDS:
                        id_list(f"{where} resolution", rname, rvalue)
                    elif rname in SNAPSHOT_FIELDS:
                        snapshot(rvalue)
                    else:
                        text_field(f"{where} resolution", rname, rvalue)
            elif name in TEXT_FIELDS:
                text_field(where, name, value)
    # The title, YAML comments (which the loader drops), and the Markdown body are
    # private too, looked for by each sentence, table cell, and line of at least
    # LONG_NEEDLE letters and digits, and by their link targets and addresses. Shorter
    # fragments, such as headings or "Notes", would match ordinary public text. Put
    # anything shorter but sensitive in a record field or pass it as --sentinel.
    comments = [m[1] for m in _YAML_COMMENT_RE.finditer(front)]
    add(str(doc.get("title") or ""), *comments, body, whole=False)
    return list(dict.fromkeys(found)), quotes


@dataclass
class Scan(Result):
    """A private-data scan's result, with the registers it scanned for."""

    registers: list[Path] = field(default_factory=list)
    register_needles: int = 0


def as_dirs(value: Path | Sequence[Path] | None) -> list[Path]:
    if value is None:
        return []
    return [value] if isinstance(value, Path) else list(value)


# The Softschema header that marks a file as a clarification register, whatever its
# name: a top-level `softschema:` mapping that declares the register's contract. A schema
# file declares the contract under `x-softschema:` and is not a register.
_REGISTER_HEADER_RE = re.compile(
    r"(?m)^softschema:[ \t]*\n(?:[ \t]+.*\n)*?[ \t]+contract:[ \t]*['\"]?"
    r"ultimate_explainer:ClarificationRegister/"
)
# Folders a search for registers never enters: tool state, not run records.
_SKIPPED_FOLDERS = {"node_modules", "__pycache__", ".git", ".venv", "venv"}


def registers_near(roots: Iterable[Path]) -> list[Path]:
    """
    Every clarification register under each root or beside it: a file named
    clarifications.md, or a Markdown or YAML file whose header declares the
    ClarificationRegister contract. Beside means under the root's parent, three levels
    deep.
    """
    found: dict[Path, Path] = {}

    def search(top: Path, depth: int | None) -> None:
        for folder, dirs, files in os.walk(top):
            level = len(Path(folder).relative_to(top).parts)
            dirs[:] = [
                d for d in dirs if d not in _SKIPPED_FOLDERS and (depth is None or level < depth)
            ]
            for name in files:
                path = Path(folder) / name
                if name != REGISTER and path.suffix.lower() not in {".md", ".yaml", ".yml"}:
                    continue
                try:
                    with path.open("rb") as f:
                        head = f.read(64 * 1024).decode("utf-8", "replace")
                except OSError:
                    continue
                if name == REGISTER or _REGISTER_HEADER_RE.search(head):
                    found.setdefault(path.resolve(), path)

    for root in roots:
        if root.is_dir():
            search(root, None)
            search(root.resolve().parent, 3)
    return sorted(found.values())


def locate_registers(
    res: Result,
    work: list[Path],
    public: list[Path],
    *,
    no_register: bool,
    promoting: bool,
    near: Sequence[Path] = (),
    declaration: str = "--no-register",
) -> list[Path]:
    """
    The clarification registers that belong to this run, failing closed.

    Each `work` directory must exist and hold a register. Without one it is an error when
    promoting, since a mistyped path or a missing flag must never pass as "nothing is
    private", and not run otherwise, so a scan never passes without one. A register in a
    `public` records directory is scanned too, so a register beside the public records is
    never missed. `no_register` is the operator's declaration that the run keeps no
    register, named in messages as `declaration`; a register under or beside any folder
    involved, the `near` folders included, contradicts it.
    """
    found: dict[Path, Path] = {}
    report = res.error if promoting else res.not_run.append
    for d in work:
        if not d.is_dir():
            res.error(f"{d}: working directory is missing")
        elif (d / REGISTER).is_file():
            found.setdefault((d / REGISTER).resolve(), d / REGISTER)
        elif not no_register:
            report(
                f"{d}: no {REGISTER} here; pass --work with the directory that holds the"
                " run's register"
            )
    for d in public:
        if not d.is_dir():
            res.error(f"{d}: public records directory is missing")
        elif (d / REGISTER).is_file():
            found.setdefault((d / REGISTER).resolve(), d / REGISTER)
    if no_register:
        for path in registers_near([*work, *public, *near]):
            found.setdefault(path.resolve(), path)
        for path in found.values():
            res.error(f"{declaration} declares that the run keeps no register, but {path} is one")
        res.warnings.append(
            f"no register: declared with {declaration}, so only sentinels are scanned for"
        )
        return []
    if not found and not work:
        report(
            f"no register located: pass --work with the directory that holds the run's"
            f" {REGISTER}, kept outside any public repository"
        )
    return list(found.values())


def private_needles(
    res: Scan, registers: list[Path], public: PublicRecords, sentinels: Sequence[str]
) -> list[Needle]:
    """
    Everything the scan looks for: each register's private text and the sentinels.

    Each form that is not looked for, a public identifier or a declared quote, is
    reported as a warning. A register that yields nothing to look for, or cannot be read,
    means the scan cannot show the output is clean, and so does a sentinel with no
    letters or digits.
    """
    found: list[Needle] = []
    for sentinel in sentinels:
        if sentinel and not words(sentinel):
            res.not_run.append(f"private string {sentinel!r} has no text to scan for")
        found += needles_for(Private(sentinel, always=True), public)[0]
    for path in registers:
        try:
            pieces, quotes = register_text(path, public, res)
        except (InputError, OSError, UnicodeDecodeError, YAMLError) as e:
            res.error(f"{path}: cannot read the register: {e}")
            continue
        needles: list[Needle] = []
        skipped: dict[str, str] = {}
        for piece in pieces:
            looked_for, not_looked_for = needles_for(piece, public, quotes)
            needles += looked_for
            skipped.update(not_looked_for)
        for form, why in skipped.items():
            res.warnings.append(f"{path}: not looked for, {why}: {form[:60]!r}")
        if not needles:
            res.not_run.append(f"{path}: the register yields no private text to scan for")
        res.registers.append(path)
        res.register_needles += len(needles)
        found += needles
    if not found:
        res.warnings.append("no private strings or sentinels to scan for")
    return found


def pdf_text(path: Path) -> str | None:
    """A PDF's text from poppler's pdftotext, or None when it is missing or fails."""
    exe = shutil.which("pdftotext")
    if exe is None:
        return None
    # Trusted here: the pdftotext found on PATH, as the user's own tool, and the PDF,
    # which this run built. The command runs without a shell, so a file name cannot
    # inject a command, and a timeout bounds a PDF that stalls the extractor.
    # pdftotext writes UTF-8 by default; "replace" only guards against a stray byte.
    try:
        out = subprocess.run(
            [exe, "-layout", str(path), "-"], capture_output=True, check=False, timeout=300
        )
    except subprocess.TimeoutExpired:
        return None
    return out.stdout.decode("utf-8", "replace") if out.returncode == 0 else None


def output_text(path: Path) -> tuple[str | None, str]:
    """The text of one output file, or None and the reason it cannot be scanned."""
    if path.is_symlink() and path.is_dir():
        return None, "linked directory is not followed"
    if not path.is_file():
        return None, "not a regular file"
    if path.suffix.lower() == ".pdf":
        if shutil.which("pdftotext") is None:
            return None, "no PDF text extractor (install poppler's pdftotext)"
        text = pdf_text(path)
        return (text, "") if text is not None else (None, "pdftotext could not read it")
    try:
        return path.read_text(encoding="utf-8"), ""
    except UnicodeDecodeError:
        return None, "not UTF-8 text"
    except OSError as e:
        return None, f"cannot be read ({e.strerror})"


def output_entries(output: Path, res: Result) -> list[Path]:
    """
    Every file, link, and other non-folder entry under `output`, sorted.

    Linked folders are listed but not entered, so output_text reports them. A folder
    that cannot be listed is reported as not run, never skipped.
    """
    found: list[Path] = []

    def unlisted(e: OSError) -> None:
        where = Path(e.filename).relative_to(output) if e.filename else Path(".")
        res.not_run.append(f"{where}: folder cannot be listed ({e.strerror})")

    for top, dirs, files in os.walk(output, onerror=unlisted):
        base = Path(top)
        found += [base / d for d in dirs if (base / d).is_symlink()]
        found += [base / f for f in files]
    return sorted(found)


def scan_private(
    output: Path,
    work: Path | Sequence[Path] | None,
    sentinels: Sequence[str],
    *,
    public: Sequence[Path] = (),
    public_texts: Sequence[Path] = (),
    published: Sequence[Path] = (),
    no_register: bool = False,
    near: Sequence[Path] = (),
    declaration: str = "--no-register",
    promoting: bool = False,
) -> Scan:
    """
    Scan built output for private working text; see locate_registers for which registers
    count and private_needles for what is looked for.

    `public` names the public records directories, whose identifiers the register may
    name; `public_texts` and the public records are the text a declared quote may come
    from; `published` lists record files the edition publishes (see public_records).

    With `promoting`, the run's register must be located or `no_register` declared;
    otherwise a missing register is not run, so the scan cannot pass. Every file is read as UTF-8 text, and
    PDFs through pdftotext. A file that cannot be read, or a folder that cannot be
    listed, is reported as not run, never skipped. When there is nothing private to
    look for, file contents are not read.
    """
    res = Scan()
    if not output.is_dir():
        res.error(f"{output}: output to scan is missing")
        return res
    registers = locate_registers(
        res,
        as_dirs(work),
        list(public),
        no_register=no_register,
        promoting=promoting,
        near=near,
        declaration=declaration,
    )
    known = public_records(
        [d for d in public if d.is_dir()], res, published=published, texts=public_texts
    )
    needles: dict[str, Needle] = {}
    for needle in private_needles(res, registers, known, sentinels):
        needles.setdefault(needle.words, needle)
    for path in output_entries(output, res):
        rel = path.relative_to(output)
        # Judge a link by the file it reaches, since promotion copies that file.
        if REGISTER in {path.name, path.resolve().name}:
            res.error(f"{rel}: the private register is in the output")
        if not needles:
            continue
        # A file's path is published too, so it is scanned with its contents.
        name = Haystack(rel.as_posix())
        found = [n for n in needles.values() if name.holds(n)]
        text, why = output_text(path)
        if text is None:
            res.not_run.append(f"{rel}: {why}")
        else:
            hay = Haystack(text)
            found += [n for n in needles.values() if hay.holds(n)]
        # Report each private string once per file, by the first form that matched.
        for needle in {n.source: n for n in reversed(found)}.values():
            res.error(f"{rel}: contains private text {needle.text[:60]!r}")
    return res


def cmd_scan(args: argparse.Namespace) -> int:
    res = scan_private(
        args.output,
        args.work,
        args.sentinel or [],
        public=[args.records] if args.records else [],
        public_texts=args.public_text or [],
        no_register=args.no_register,
    )
    code = res.report(f"private-data scan of {args.output}")
    return code


def cmd_check(args: argparse.Namespace) -> int:
    return check_records(args.work).report(f"cross-record checks in {args.work}")


def add_scan_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--work", type=Path, help="working directory holding the run's clarifications.md"
    )
    p.add_argument(
        "--records",
        type=Path,
        help="public records directory, whose identifiers the register may name; a register"
        " found here is scanned too",
    )
    p.add_argument(
        "--public-text",
        type=Path,
        action="append",
        help="public source text, such as a view source, that a declared quote may come"
        " from; repeatable",
    )
    p.add_argument(
        "--no-register",
        action="store_true",
        help="declare that the run kept no clarification register at all; refused when one"
        " is found under or beside the folders involved",
    )
    p.add_argument("--sentinel", action="append", help="extra private string; repeatable")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("check", help="cross-record checks for a working directory")
    p.add_argument("work", type=Path)
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("scan-private", help="scan built output for private working text")
    p.add_argument("output", type=Path)
    add_scan_arguments(p)
    p.set_defaults(func=cmd_scan)

    p = sub.add_parser("invalidate", help="list artifacts and checks a change makes stale")
    p.add_argument("manifest", type=Path)
    p.add_argument("--changed", action="append", help="changed input ID; repeatable")
    p.add_argument("--previous", type=Path, help="prior manifest to compare fingerprints with")
    p.set_defaults(func=cmd_invalidate)

    p = sub.add_parser("promote", help="replace an edition only after its checks pass")
    p.add_argument("staging", type=Path)
    p.add_argument("edition", type=Path)
    p.add_argument("--manifest", type=Path, required=True)
    add_scan_arguments(p)
    p.set_defaults(func=cmd_promote)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (InputError, OSError, KeyError) as e:
        print(f"✘ {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
