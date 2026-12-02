# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "kpress[pdf]==0.3.13",
#   "ruamel.yaml==0.19.1",
#   "markdown-it-py==4.3.0",
#   "pypdf==7.1.0",
#   "playwright==1.65.2",
# ]
# ///
"""
Check a built edition before promotion.

    uv run check.py edition.yaml out/staging
    uv run check.py edition.yaml out/staging --browser --chromium /path/to/chrome
    uv run check.py edition.yaml out/staging --browser --promote out/edition

Static checks: every enabled view has HTML and Markdown, tabs mark exactly the current
view, no page repeats an id, relative links and fragments resolve, no root-absolute
URLs break a project base path, a disabled FAQ leaves no page, tab, Markdown, or data
file, `noindex` is present when configured, build digests match and cover every file,
PDFs have pages, an outline, every section and the final text of their Markdown, and a
link annotation for every external URL in it, and no PDF link points at a private
origin or local file.

The private-data scan from `../scripts/records.py` always runs, against the run's
clarification register in `--work`, else in the config's `records` directory, and for
the `--sentinel` strings. The config's `records` directory holds the public records,
whose identifiers (record IDs, revisions, URLs, file locators, source titles) the
register may name; a register there is scanned too, so with `--work` naming another one,
both are scanned. A record file never makes register text public; a quote the register
declares must appear in those records or in an authored view source. A run that kept no
register declares `register: none` in the config, which is refused when a register sits
under or beside the config's folder or the records folder. Without a register,
promotion is an error and a check without `--promote` is not run. A file under
`_kpress/` that the scan cannot read as text, such as a font, is exempt only when its
bytes match a file the installed KPress ships and that KPress is the release
`build.json` records and editions pin; anything else stays not run.

Browser checks (`--browser`) serve the bundle under `base_path` without a server and
check each view at phone and wide widths in light and dark themes, with and without
scripts: no horizontal overflow, visible tabs, no failed requests or console errors,
and, with scripts disabled, readable content and a deep link to each view's last
heading that lands with the heading displayed, in view, and uncovered.

With `--promote EDITION`, a clean run copies the output beside EDITION, scans that copy
and checks its build.json digests, and renames it into place, keeping the prior edition
beside it; the published bytes are exactly the bytes checked. Promotion depends on the
checks this command just ran, not on statuses recorded in a manifest. A PDF check that
could not run (no text extractor) also blocks promotion.

Exit status: 0 when every check passes, 1 when a check fails or promotion is refused,
2 for usage or input errors, and 3 when nothing failed but something was not run.
"""

from __future__ import annotations

import argparse
import base64
import functools
import hashlib
import json
import math
import mimetypes
import re
import sys
import time
from collections import Counter, deque
from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass, field
from html.parser import HTMLParser
from importlib import metadata
from pathlib import Path
from typing import Any, override
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token
from ruamel.yaml import YAML

HERE = Path(__file__).resolve().parent
# Importing the sibling script must not write bytecode into an installed skill.
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "scripts"))
import records  # noqa: E402

ORIGIN = "http://edition-check.invalid"
# The KPress release editions render with; build.py's script header pins the same.
KPRESS_PIN = "0.3.13"
# Where build.py writes KPress's browser assets.
RENDERER = "_kpress"
WIDTHS = (360, 1280)
SCHEMES = ("light", "dark")
PRIVATE_PDF_LINK = re.compile(r"^(file:|https?://(localhost|127\.0\.0\.1|[^/]*\.invalid)(/|:|$))")
MD_URL = re.compile(r"\]\((https?://[^)\s]+)\)")
MD_H2 = re.compile(r"(?m)^## (.+?)\s*#*\s*$")
FOOTNOTE_DEF = re.compile(r"^\[\^[^\]]+\]:\s*")
# Inline text the PDF does not reproduce letter for letter: footnote references print
# as numbers, and math prints as typeset symbols.
NOT_VERBATIM = re.compile(r"\[\^[^\]]+\]|\$\$.+?\$\$|\$[^$]+\$|\\\(.+?\\\)")

_yaml = YAML(typ="safe")


class Page(HTMLParser):
    """Collect ids, links, resource references, and nav state from one HTML page."""

    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.id_counts: Counter[str] = Counter()
        self.refs: list[str] = []
        self.tabs: list[tuple[str, bool]] = []
        self.formats: list[str] = []
        self.robots: list[str] = []
        self._nav: str | None = None

    @override
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if "id" in a:
            self.ids.add(a["id"])
            self.id_counts[a["id"]] += 1
        if tag == "a" and "name" in a:
            self.ids.add(a["name"])
        if tag == "nav" and "edition-tabs" in a.get("class", ""):
            self._nav = "tabs"
        elif tag == "nav" and "edition-formats" in a.get("class", ""):
            self._nav = "formats"
        if tag == "meta" and a.get("name") == "robots":
            self.robots.append(a.get("content", ""))
        for attr in ("href", "src"):
            if attr in a and tag in {"a", "link", "img", "script", "source"}:
                self.refs.append(a[attr])
        if tag == "a" and self._nav == "tabs":
            self.tabs.append((a.get("href", ""), a.get("aria-current") == "page"))
        elif tag == "a" and self._nav == "formats":
            self.formats.append(a.get("href", ""))

    @override
    def handle_endtag(self, tag: str) -> None:
        if tag == "nav":
            self._nav = None


def parse(path: Path) -> Page:
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def load_config(path: Path) -> dict[str, Any]:
    cfg = _yaml.load(path.read_text(encoding="utf-8"))
    cfg["_root"] = path.parent
    return cfg


def enabled_views(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    faq = cfg.get("faq_enabled", True)
    views = []
    for v in cfg["views"]:
        if v.get("kind") == "faq" and not faq:
            continue
        stem = Path(v.get("source") or f"{cfg['slug']}-{v['id']}.md").stem
        views.append({**v, "stem": stem})
    return views


def disabled_stems(cfg: dict[str, Any]) -> set[str]:
    on = {v["stem"] for v in enabled_views(cfg)}
    return {Path(v.get("source") or f"{cfg['slug']}-{v['id']}.md").stem for v in cfg["views"]} - on


def records_dir(cfg: dict[str, Any]) -> Path | None:
    """The config's working records directory, resolved as build.py resolves it."""
    return cfg["_root"] / cfg["records"] if cfg.get("records") else None


def installed_kpress_version() -> str | None:
    """The version of the installed KPress distribution, or None when there is none."""
    try:
        return metadata.version("kpress")
    except metadata.PackageNotFoundError:
        return None


@functools.cache
def kpress_shipped_digests() -> frozenset[str]:
    """SHA-256 digests of every file the installed KPress distribution ships.

    The files are those the distribution's RECORD lists, and each counts only while its
    bytes still match the digest RECORD gives, so a file added to or changed in the
    installed package matches nothing. Computed once per run.
    """
    try:
        shipped = metadata.distribution("kpress").files or []
    except metadata.PackageNotFoundError:
        return frozenset()
    found: set[str] = set()
    for f in shipped:
        if f.hash is None or f.hash.mode != "sha256":
            continue
        try:
            digest = hashlib.sha256(f.read_binary()).digest()
        except OSError:
            continue
        if base64.urlsafe_b64encode(digest).rstrip(b"=").decode() == f.hash.value:
            found.add(digest.hex())
    return frozenset(found)


def recorded_kpress_version(out: Path) -> str | None:
    """The KPress version the output's build.json records, or None."""
    try:
        value = json.loads((out / "build.json").read_text(encoding="utf-8")).get("kpress")
    except (OSError, ValueError, AttributeError):
        return None
    return value if isinstance(value, str) else None


def through_link(path: Path, root: Path) -> bool:
    """Whether `path`, or any directory between `root` and it, is a symbolic link."""
    return any(p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root))


def file_digest(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def kpress_vouched(out: Path, not_run: Iterable[str]) -> tuple[set[str], dict[str, str]]:
    """The not-run entries for KPress assets the installed package ships unchanged, and
    every other `_kpress/` entry with the reason it was not vouched for.

    The scan reports every file it cannot read as text as not run, and every KPress
    edition ships binary fonts under `_kpress/`. Such a file is vouched for only when it
    is a regular file reached through no link, its bytes match a file the installed
    KPress distribution ships, and that KPress is the version `build.json` records and
    KPRESS_PIN names. The reference is the installed package, never the output, so
    nothing a build writes can excuse itself. Text files under `_kpress/` are scanned
    like any other file and never reach this list.
    """
    root = out / RENDERER
    entries = set(not_run)
    unreadable: dict[str, Path] = {}
    for path in sorted(root.rglob("*")):
        text, why = records.output_text(path)
        entry = f"{path.relative_to(out)}: {why}"
        if text is None and entry in entries:
            unreadable[entry] = path
    if not unreadable:
        return set(), {}
    installed, recorded = installed_kpress_version(), recorded_kpress_version(out)
    if installed is None:
        problem = "KPress is not installed here"
    elif not installed == recorded == KPRESS_PIN:
        problem = (
            f"installed KPress is {installed}, build.json records {recorded or 'none'},"
            f" and editions pin {KPRESS_PIN}"
        )
    else:
        problem = ""
    shipped = kpress_shipped_digests() if not problem else frozenset()
    kept: dict[str, str] = {}
    for entry, path in unreadable.items():
        if problem:
            kept[entry] = problem
        elif through_link(path, root):
            kept[entry] = "it is reached through a link"
        elif file_digest(path) not in shipped:
            kept[entry] = f"no file KPress {installed} ships has these bytes"
    return set(unreadable) - set(kept), kept


def promote_exemption(out: Path, not_run: tuple[str, ...]) -> set[str]:
    """records.promote's exemption hook: the KPress assets this command can vouch for."""
    return kpress_vouched(out, not_run)[0]


def exempt_renderer_assets(out: Path, scan: records.Result) -> None:
    """Clear from `scan.not_run` the KPress assets the installed package ships unchanged
    (see kpress_vouched); every other `_kpress/` entry stays, with its reason."""
    vouched, kept = kpress_vouched(out, scan.not_run)
    scan.not_run = [
        f"{n}; not exempted: {kept[n]}" if n in kept else n
        for n in scan.not_run
        if n not in vouched
    ]
    if vouched:
        scan.warnings.append(
            f"{len(vouched)} files under {RENDERER}/ the scan cannot read as text match"
            f" files KPress {installed_kpress_version()} ships, byte for byte, so they were"
            " not scanned"
        )


def public_sources(cfg: dict[str, Any]) -> tuple[list[Path], list[Path]]:
    """The edition's authored view sources, which a declared quote may come from, and
    the record files it publishes as data, which never vouch for register text."""
    root: Path = cfg["_root"]
    views = [
        root / v["source"]
        for v in cfg["views"]
        if v.get("source") and not v.get("from_records") and (root / v["source"]).is_file()
    ]
    return views, [root / item["path"] for item in cfg.get("data") or []]


# How messages name the edition config's declaration that the run kept no register.
DECLARED_NO_REGISTER = "`register: none` in the edition config"


def declares_no_register(cfg: dict[str, Any]) -> bool:
    """Whether the edition config declares that the run kept no clarification register."""
    return cfg.get("register") == "none"


def scan_scope(cfg: dict[str, Any], work: Path | None) -> tuple[list[Path], list[Path]]:
    """The directories that must hold the run's register, and the public records.

    The register is in `--work` if given, else in the config's `records` directory. The
    config's `records` directory holds the public records, and a register there is
    scanned too, so a `--work` that names another register never hides this one.
    """
    public = records_dir(cfg)
    work = work or public
    return ([work] if work else []), ([public] if public else [])


def private_scan(
    cfg: dict[str, Any],
    out: Path,
    work: Path | list[Path] | None,
    sentinels: list[str],
    *,
    public: list[Path] | None = None,
    promoting: bool = False,
) -> records.Scan:
    """Scan the output for private working text and the sentinels.

    See records.scan_private for which registers count and when a missing one is an
    error. A `work` that does not exist is an error, and anything the scan could not read
    is reported as not run, so a mistyped path or a missing tool can never pass as a
    clean scan. `public` defaults to the config's `records` directory. Only the config
    can declare that the run kept no register (`register: none`), and a register under
    or beside the config's folder or the records folder contradicts it. The only
    exception is a KPress asset the installed package ships unchanged (see
    exempt_renderer_assets). A PDF the config selects counts as not run whenever its
    text cannot be extracted here, whatever the scan reported.
    """
    if public is None:
        public = scan_scope(cfg, None)[1]
    views, published = public_sources(cfg)
    scan = records.scan_private(
        out,
        work,
        sentinels,
        public=public,
        public_texts=views,
        published=published,
        no_register=declares_no_register(cfg),
        near=[cfg["_root"]],
        declaration=DECLARED_NO_REGISTER,
        promoting=promoting,
    )
    exempt_renderer_assets(out, scan)
    for v in enabled_views(cfg):
        pdf = f"{v['stem']}.pdf"
        if v.get("pdf") and (out / pdf).is_file() and records.pdf_text(out / pdf) is None:
            if not any(n.startswith(f"{pdf}:") for n in scan.not_run):
                scan.not_run.append(
                    f"{pdf}: no PDF text extractor for the private-data scan"
                    " (install poppler's pdftotext)"
                )
    return scan


def check_digests(out: Path) -> list[str]:
    """Whether build.json's digests match the output and list every file in it."""
    build = out / "build.json"
    if not build.is_file():
        return ["build.json is missing"]
    problems: list[str] = []
    record = json.loads(build.read_text(encoding="utf-8"))
    for rel, digest in record["files"].items():
        p = out / rel
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            problems.append(f"build.json digest does not match {rel}")
    # The record lists every file the build wrote, so anything else was added later.
    for p in sorted(out.rglob("*")):
        rel = p.relative_to(out).as_posix()
        if p.is_file() and rel != "build.json" and rel not in record["files"]:
            problems.append(f"{rel} is not listed in build.json; it was added after the build")
    return problems


def check_static(cfg: dict[str, Any], out: Path) -> records.Result:
    res = records.Result()
    views = enabled_views(cfg)
    pages = {f"{v['stem']}.html" for v in views}
    parsed: dict[str, Page] = {}
    for v in views:
        for ext in ("html", "md"):
            if not (out / f"{v['stem']}.{ext}").is_file():
                res.error(f"{v['stem']}.{ext} is missing")
    for html in sorted(out.rglob("*.html")):
        parsed[html.relative_to(out).as_posix()] = parse(html)

    for name in sorted(pages & parsed.keys()):
        page = parsed[name]
        hrefs = [h for h, _ in page.tabs]
        current = [h for h, cur in page.tabs if cur]
        if set(hrefs) != pages:
            res.error(
                f"{name}: tabs {sorted(hrefs)} do not match the enabled views {sorted(pages)}"
            )
        if current != [name]:
            res.error(
                f"{name}: exactly one tab must be current and it must be this page (found {current})"
            )
        md = name.removesuffix(".html") + ".md"
        if md not in page.formats:
            res.error(f"{name}: the Markdown format link should point to {md}")
        if cfg.get("noindex") and "noindex" not in " ".join(page.robots):
            res.error(f"{name}: missing robots noindex")

    for name, page in parsed.items():
        for repeated, count in sorted(page.id_counts.items()):
            if count > 1:
                res.error(
                    f"{name}: id {repeated!r} appears {count} times; fragments may land on either"
                )
        base = (out / name).parent
        for ref in page.refs:
            if re.match(r"^[a-z][a-z0-9+.-]*:", ref) or ref.startswith("//"):
                continue
            if ref.startswith("/"):
                res.error(f"{name}: root-absolute URL {ref} breaks under a project base path")
                continue
            path_part, _, frag = ref.partition("#")
            target = (base / unquote(path_part)).resolve() if path_part else (out / name).resolve()
            if not target.is_relative_to(out.resolve()):
                res.error(f"{name}: {ref} leaves the edition")
            elif not target.exists():
                res.error(f"{name}: {ref} points to a missing file")
            elif frag and target.suffix == ".html":
                key = target.relative_to(out.resolve()).as_posix()
                if key in parsed and unquote(frag) not in parsed[key].ids:
                    res.error(f"{name}: {ref} points to a missing anchor")

    for stem in disabled_stems(cfg):
        for leftover in (f"{stem}.html", f"{stem}.md", f"data/{stem}.yaml"):
            if (out / leftover).exists():
                res.error(f"{leftover} exists although its view is disabled")
        for name, page in parsed.items():
            if any(r.split("#")[0] in {f"{stem}.html", f"{stem}.md"} for r in page.refs):
                res.error(f"{name}: links to the disabled view {stem}")
    if not cfg.get("faq_enabled", True) and (out / "data" / "faq.yaml").exists():
        res.error("data/faq.yaml is published although the FAQ is disabled")

    res.errors.extend(check_digests(out))

    for v in views:
        if v.get("pdf"):
            res.errors.extend(check_pdf(out / f"{v['stem']}.pdf", out / f"{v['stem']}.md"))
    return res


def squash(s: str) -> str:
    return "".join(ch for ch in s.casefold() if ch.isalnum())


def inline_text(token: Token) -> str:
    parts = []
    for child in token.children or []:
        if child.type in {"text", "code_inline"}:
            parts.append(child.content)
        elif child.type in {"softbreak", "hardbreak"}:
            parts.append(" ")
    return "".join(parts)


def final_texts(source: str) -> list[str]:
    """The last words of the last body paragraph and of the last footnote.

    These print last, so a PDF that lost its last page lacks them even when every
    heading made it. Each is the run of words after anything the PDF does not print
    verbatim, such as a footnote reference or math.
    """
    if source.startswith("---\n") and (end := source.find("\n---\n", 4)) > 0:
        source = source[end + 5 :]
    tokens = MarkdownIt("commonmark").parse(source)
    last = {"body": "", "note": ""}
    for prev, token in zip(tokens, tokens[1:], strict=False):
        if token.type != "inline" or prev.type != "paragraph_open":
            continue
        text = inline_text(token)
        kind = "note" if FOOTNOTE_DEF.match(text) else "body"
        runs = [r for r in NOT_VERBATIM.split(FOOTNOTE_DEF.sub("", text)) if len(squash(r)) >= 12]
        if runs:
            last[kind] = " ".join(runs[-1].split()[-10:])
    return [t for t in last.values() if t]


def check_pdf(pdf: Path, markdown: Path) -> list[str]:
    from pypdf import PdfReader

    if not pdf.is_file():
        return [f"{pdf.name} is missing"]
    reader = PdfReader(pdf)
    problems: list[str] = []
    if not reader.pages:
        problems.append(f"{pdf.name} has no pages")
    if not reader.outline:
        problems.append(f"{pdf.name} has no outline")
    uris: set[str] = set()
    for page in reader.pages:
        for annot in page.get("/Annots") or []:
            action = annot.get_object().get("/A") or {}
            if "/URI" in action:
                uris.add(str(action["/URI"]))
    for uri in sorted(uris):
        if PRIVATE_PDF_LINK.match(uri):
            problems.append(f"{pdf.name}: link {uri} points at a private origin or local file")
    if markdown.is_file():
        source = markdown.read_text(encoding="utf-8")
        for url in sorted(set(MD_URL.findall(source))):
            if url not in uris:
                problems.append(f"{pdf.name}: no clickable link annotation for {url}")
        # Truncation: every section heading in the Markdown must reach the PDF text.
        # Compare letters and digits only, so typographic quotes, dashes, and line
        # breaks in the rendered text do not matter.
        text = squash(" ".join(page.extract_text() or "" for page in reader.pages))
        for heading in MD_H2.findall(source):
            plain = " ".join(re.sub(r"[*_`]|\[([^\]]*)\]\([^)]*\)", r"\1", heading).split())
            if squash(plain) and squash(plain) not in text:
                problems.append(
                    f"{pdf.name}: section {plain!r} is missing; the PDF may be truncated"
                )
        # A cut inside the last section leaves every heading, so the final text of the
        # body and of the footnotes must reach the PDF too.
        for final in final_texts(source):
            if squash(final) not in text:
                problems.append(
                    f"{pdf.name}: the final text {final!r} is missing; the PDF may be truncated"
                )
    return problems


# The last heading with an id in the article: reaching it needs the most scrolling.
LAST_HEADING = """() => {
  const found = document.querySelectorAll('article :is(h2, h3, h4, h5, h6)[id]');
  return found.length ? found[found.length - 1].id : null;
}"""
# Where the fragment target sits in the viewport, to tell when scrolling has stopped.
TARGET_TOP = """(id) => {
  const el = document.getElementById(id);
  return el ? el.getBoundingClientRect().top : null;
}"""
# How often, and for how long at most, to wait for a fragment's scrolling to stop.
SETTLE_STEP_MS = 100
SETTLE_LIMIT_MS = 10_000
# Why the fragment target is not readable where the browser put it, or null. A covering
# element is named as a selector (tag, id, classes), so the report says what covers it.
TARGET_PROBLEM = """(id) => {
  const el = document.getElementById(id);
  if (!el) return 'is missing';
  const r = el.getBoundingClientRect();
  if (r.width === 0 || r.height === 0) return 'is not displayed';
  if (r.bottom <= 0 || r.top >= window.innerHeight)
    return `is out of view (top at ${Math.round(r.top)}px)`;
  const x = Math.min(Math.max(r.left + 4, 0), window.innerWidth - 1);
  const hit = document.elementFromPoint(x, r.top + r.height / 2);
  const selector = (n) => n.tagName.toLowerCase() + (n.id ? `#${n.id}` : '')
    + Array.from(n.classList, (c) => `.${c}`).join('');
  if (!hit || !(hit === el || el.contains(hit)))
    return `is covered by ${hit ? selector(hit) : 'nothing'}`;
  return null;
}"""


def wait_until_settled(page: Any, target: str) -> None:
    """Wait until the fragment target stops moving: two reads in a row agree.

    KPress scrolls to a fragment smoothly, even without scripts, so a long view is still
    scrolling well after load. The wait is bounded; a target still moving at the limit
    is then judged where it is, so the check itself is never relaxed.
    """
    last = page.evaluate(TARGET_TOP, target)
    for _ in range(SETTLE_LIMIT_MS // SETTLE_STEP_MS):
        page.wait_for_timeout(SETTLE_STEP_MS)
        now = page.evaluate(TARGET_TOP, target)
        if now == last:
            return
        last = now


def follow_deep_link(page: Any, url: str, target: str) -> tuple[str | None, str | None]:
    """Open `url` at `target` in a fresh page; return why the target was not readable at
    the first landing, and why it is not readable in the end, each None when it was.

    The page waits until scrolling stops, then the target must exist, be displayed, be
    in view, and be uncovered. Routing disables the browser cache, so each load fetches
    the web fonts again, and they can arrive after the browser's first scroll to the
    fragment and move the target. Only when the first landing fails, the link is
    followed again on the same, settled page, without a reload, and judged by the same
    test; a target that cannot be shown either way fails.
    """
    link = f"{url}#{quote(target)}"
    page.goto(link, wait_until="load")
    wait_until_settled(page, target)
    first = page.evaluate(TARGET_PROBLEM, target)
    if not first:
        return None, None
    page.evaluate("() => document.fonts.ready.then(() => true)")
    page.goto(link, wait_until="load")
    wait_until_settled(page, target)
    return first, page.evaluate(TARGET_PROBLEM, target)


# What a page shows once it has settled: horizontal overflow, whether the view tabs fit,
# and how much article text a reader gets.
PAGE_STATE = """() => {
  const tabs = document.querySelector('.edition-tabs');
  const rect = tabs ? tabs.getBoundingClientRect() : null;
  const article = document.querySelector('article');
  return {
    overflow: document.scrollingElement.scrollWidth - window.innerWidth,
    tabsVisible: !!rect && rect.width > 0 && rect.right <= window.innerWidth + 1,
    text: article ? article.innerText.trim().length : 0,
  };
}"""
# KPress's CSS transitions (up to 0.4 s; reduced motion shortens only those of elements
# with a class) can be under way at the load event and change what PAGE_STATE reads: in
# a quarter of the demo's settings the article text differs between load and 0.5 s
# later. So each page is judged LOAD_SETTLE_MS after its load event: never sooner, and
# no later than browse's scheduling allows (see check_browser).
LOAD_SETTLE_MS = 500
# At most this many loaded pages wait to be judged at once.
PAGES_AHEAD = 4


@dataclass
class LoadedPage:
    """One view loaded in one browser setting, and what judging it found."""

    order: int  # the setting's position in the matrix
    stem: str
    width: int
    scheme: str
    scripts: bool
    ctx: Any
    page: Any
    # Console errors and uncaught exceptions, recorded until the page is judged.
    errors: list[str]
    # time.monotonic() when the load event had fired.
    loaded_at: float = 0.0
    found: records.Result = field(default_factory=records.Result)

    @property
    def name(self) -> str:
        return f"{self.stem}.html"

    @property
    def setting(self) -> str:
        return f"{self.width}px {self.scheme}{'' if self.scripts else ' no-script'}"

    def age_ms(self) -> float:
        return (time.monotonic() - self.loaded_at) * 1000


def select_views(cfg: dict[str, Any], ids: Collection[str] | None) -> list[dict[str, Any]]:
    """The enabled views with these ids, in config order; every enabled view for None."""
    views = enabled_views(cfg)
    if ids is None:
        return views
    if not ids:
        raise ValueError("check_browser needs at least one view")
    unknown = sorted(set(ids) - {v["id"] for v in views})
    if unknown:
        raise ValueError(
            f"no enabled view has the id {', '.join(unknown)};"
            f" the enabled views are {', '.join(v['id'] for v in views)}"
        )
    return [v for v in views if v["id"] in ids]


def check_settings(widths: Sequence[int], schemes: Sequence[str]) -> None:
    """Refuse widths that are not whole pixels above 0 and schemes outside SCHEMES."""
    if not widths:
        raise ValueError("check_browser needs at least one width")
    for width in widths:
        if type(width) is not int or width <= 0:
            raise ValueError(f"width {width!r} is not a whole number of pixels above 0")
    if not schemes:
        raise ValueError("check_browser needs at least one color scheme")
    for scheme in schemes:
        if scheme not in SCHEMES:
            raise ValueError(
                f"unknown color scheme {scheme!r}; the schemes are {', '.join(SCHEMES)}"
            )


def check_browser(
    cfg: dict[str, Any],
    out: Path,
    chromium: str | None,
    shots: Path | None,
    *,
    browser: Any = None,
    views: Collection[str] | None = None,
    widths: Sequence[int] = WIDTHS,
    schemes: Sequence[str] = SCHEMES,
) -> records.Result:
    """Check each enabled view in Chromium at every width and theme, with and without
    scripts (see the module docstring for what is checked).

    Each view and setting is loaded in a fresh browser context, and the report lists what
    each found in matrix order. A page is judged (its layout read, its console errors
    taken) no sooner than LOAD_SETTLE_MS after its own load event. To save time, the next
    page loads while earlier ones wait, but only while that load, estimated by the
    previous one, would end before the oldest waiting page is due. So a page is judged
    late only by as much as a load overran the one before it, plus the time spent judging
    the pages ahead of it, such as taking screenshots. A deep link is followed in its
    page's context only once no loaded page is waiting, so it never delays a judgment.

    `views` (view ids), `widths`, and `schemes` narrow the matrix for a caller that needs
    one setting; the defaults, which the command line always uses, check all of it. An
    unknown view or scheme, or a width that is not whole pixels above 0, raises ValueError
    before any page loads. `browser` is a launched Playwright browser to run in, left open
    afterwards; without one, Chromium (`chromium`, else Playwright's own) is launched for
    this call.
    """
    selected = select_views(cfg, views)
    check_settings(widths, schemes)
    if browser is not None:
        return browse(cfg, out, browser, shots, selected, widths, schemes)
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        launched = (
            pw.chromium.launch(executable_path=chromium) if chromium else pw.chromium.launch()
        )
        try:
            return browse(cfg, out, launched, shots, selected, widths, schemes)
        finally:
            launched.close()


def browse(
    cfg: dict[str, Any],
    out: Path,
    browser: Any,
    shots: Path | None,
    views: list[dict[str, Any]],
    widths: Sequence[int],
    schemes: Sequence[str],
) -> records.Result:
    """Run check_browser's checks in `browser`, scheduled as check_browser describes."""
    res = records.Result()
    base = "/" + str(cfg.get("base_path", "/")).strip("/") + "/"
    base = "/" if base == "//" else base
    root = out.resolve()
    # Each failed request, keyed by what failed and the page that asked for it, with
    # the settings in which that page asked, by their position in the matrix.
    failed: dict[tuple[str, str], dict[int, str]] = {}

    def serving(p: LoadedPage) -> Callable[[Any], None]:
        def fail(failure: str) -> None:
            failed.setdefault((failure, p.name), {})[p.order] = p.setting

        def serve(route: Any) -> None:
            url = urlsplit(route.request.url)
            path = unquote(url.path)
            if f"{url.scheme}://{url.netloc}" != ORIGIN:
                fail(f"external request {route.request.url}")
                route.abort()
                return
            if not path.startswith(base):
                fail(f"request outside the base path: {path}")
                route.fulfill(status=404)
                return
            target = (root / path[len(base) :]).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                fail(f"missing file: {path}")
                route.fulfill(status=404)
                return
            route.fulfill(
                path=target,
                content_type=mimetypes.guess_type(target)[0] or "application/octet-stream",
            )

        return serve

    def load(order: int, stem: str, width: int, scheme: str, scripts: bool) -> LoadedPage:
        # Reduced motion lands a fragment at once instead of after a smooth scroll, as
        # readers who ask for it see the page.
        ctx = browser.new_context(
            viewport={"width": width, "height": 900},
            color_scheme=scheme,
            java_script_enabled=scripts,
            reduced_motion="reduce",
        )
        try:
            page = ctx.new_page()
            loaded = LoadedPage(order, stem, width, scheme, scripts, ctx, page, [])
            # Record console errors (not warnings or logs) and uncaught exceptions.
            errors = loaded.errors
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route("**/*", serving(loaded))
            page.goto(f"{ORIGIN}{base}{loaded.name}", wait_until="load")
        except BaseException:
            ctx.close()
            raise
        loaded.loaded_at = time.monotonic()
        return loaded

    def judge(p: LoadedPage) -> str | None:
        """Read the page once LOAD_SETTLE_MS have passed since its load event. Return the
        last heading when a deep link to it is to be followed, keeping the context open
        for that; otherwise close the context."""
        target: str | None = None
        try:
            # Whole milliseconds, rounded up, until the floor has passed by this clock.
            while (short_ms := LOAD_SETTLE_MS - p.age_ms()) > 0:
                p.page.wait_for_timeout(math.ceil(short_ms))
            label = f"{p.name} {p.setting}"
            state = p.page.evaluate(PAGE_STATE)
            if state["overflow"] > 1:
                p.found.error(f"{label}: horizontal overflow of {state['overflow']}px")
            if not state["tabsVisible"]:
                p.found.error(f"{label}: view tabs are not fully visible")
            if state["text"] < 20:
                p.found.error(f"{label}: article text is not readable")
            for e in p.errors:
                p.found.error(f"{label}: console error {e}")
            if shots is not None and p.scripts:
                shots.mkdir(parents=True, exist_ok=True)
                p.page.screenshot(path=shots / f"{p.stem}-{p.width}-{p.scheme}.png")
            # Deep links must work without scripts; see follow.
            if not p.scripts and p.scheme == "light":
                target = p.page.evaluate(LAST_HEADING) or None
            return target
        finally:
            if target is None:
                p.ctx.close()

    def follow(p: LoadedPage, target: str) -> None:
        """Open a fresh page at the last heading, beside the judged page in its context,
        and check the browser scrolled the heading into view."""
        try:
            deep = p.ctx.new_page()
            deep.route("**/*", serving(p))
            first, problem = follow_deep_link(deep, f"{ORIGIN}{base}{p.name}", target)
            where = f"{p.name}#{target} {p.setting}"
            if problem:
                p.found.error(f"{where}: the target {problem}")
            elif first:
                # Keep a cold-load miss visible though the retry landed.
                p.found.warnings.append(
                    f"{where}: the first landing {first}; the target"
                    " landed when the link was followed again"
                )
        finally:
            p.ctx.close()

    matrix = [
        (v["stem"], width, scheme, scripts)
        for v in views
        for width in widths
        for scheme in schemes
        for scripts in (True, False)
    ]
    pages: list[LoadedPage] = []
    waiting: deque[LoadedPage] = deque()  # loaded, not yet judged
    linked: deque[tuple[LoadedPage, str]] = deque()  # judged, with a deep link to follow

    def judge_next() -> None:
        p = waiting.popleft()
        if target := judge(p):
            linked.append((p, target))

    load_ms = 0.0  # how long the last load took
    try:
        for order, setting in enumerate(matrix):
            # Before loading another page, judge each waiting page that would be due
            # before that load ends, and every waiting page before a deep link is
            # followed, so that no page is judged late.
            while waiting and (
                linked
                or len(waiting) >= PAGES_AHEAD
                or waiting[0].age_ms() + load_ms >= LOAD_SETTLE_MS
            ):
                judge_next()
            while linked:
                follow(*linked.popleft())
            started = time.monotonic()
            p = load(order, *setting)
            load_ms = (p.loaded_at - started) * 1000
            pages.append(p)
            waiting.append(p)
        while waiting:
            judge_next()
        while linked:
            follow(*linked.popleft())
    finally:
        for p in waiting:
            p.ctx.close()
        for p, _ in linked:
            p.ctx.close()
    for p in pages:
        res.errors.extend(p.found.errors)
        res.warnings.extend(p.found.warnings)
    for (failure, name), settings in sorted(failed.items()):
        listed = ", ".join(settings[order] for order in sorted(settings))
        res.error(f"browser: {failure} (requested by {name} at {listed})")
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("config", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--work",
        type=Path,
        help="directory holding the run's clarifications.md (default: the config's `records`)",
    )
    parser.add_argument("--sentinel", action="append", help="extra private string; repeatable")
    parser.add_argument(
        "--browser", action="store_true", help="also run layout and no-script checks"
    )
    parser.add_argument("--chromium", help="Chromium executable for browser checks")
    parser.add_argument("--screenshots", type=Path, help="write screenshots here")
    parser.add_argument(
        "--promote",
        type=Path,
        metavar="EDITION",
        help="after every check passes, replace EDITION with the checked output",
    )
    parser.add_argument(
        "--manifest", type=Path, help="run manifest whose recorded checks must also pass"
    )
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    if cfg.get("register", "none") != "none":
        print(
            "✘ edition config: `register` may only be `none`, which declares that the run"
            " kept no clarification register; to scan a register, pass --work or set"
            " `records`",
            file=sys.stderr,
        )
        return 2
    res = check_static(cfg, args.out)
    # The scan runs on every call, with or without --work and --promote.
    work, public = scan_scope(cfg, args.work)
    sentinels = args.sentinel or []
    scan = private_scan(
        cfg,
        args.out,
        work,
        sentinels,
        public=public,
        promoting=args.promote is not None,
    )
    res.errors.extend(scan.errors)
    res.warnings.extend(scan.warnings)
    res.not_run.extend(scan.not_run)
    if args.browser:
        b = check_browser(cfg, args.out, args.chromium, args.screenshots)
        res.errors.extend(b.errors)
        res.warnings.extend(b.warnings)
    code = res.report(f"edition checks for {args.out}")
    if args.promote is None:
        return code
    if code != 0 or res.not_run:
        print(f"✘ not promoted: kept the last complete edition at {args.promote}")
        return 1
    # Every check above ran in this call, the private-data scan included, and none
    # failed or was left unrun; promotion does not rely on statuses recorded elsewhere.
    # records.promote copies the output beside the edition and checks that copy before
    # renaming it into place: it scans it against the same registers, refuses an empty
    # scan unless no register is declared, and runs this command's hooks, which vouch
    # only for the fonts KPress ships and add the digest checks.
    manifest = (
        records.load_payload(args.manifest) if args.manifest else {"checks": [], "artifacts": []}
    )
    views, published = public_sources(cfg)
    promoted = records.promote(
        args.out,
        args.promote,
        manifest,
        work,
        sentinels,
        public=public,
        public_texts=views,
        published=published,
        no_register=declares_no_register(cfg),
        near=[cfg["_root"]],
        declaration=DECLARED_NO_REGISTER,
        exempt=promote_exemption,
        verify=check_digests,
    )
    return promoted.report("promote")


if __name__ == "__main__":
    sys.exit(main())
