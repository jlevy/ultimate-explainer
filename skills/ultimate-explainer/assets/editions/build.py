# /// script
# requires-python = ">=3.12"
# dependencies = ["kpress[pdf]==0.3.13", "ruamel.yaml==0.19.1", "jinja2==3.1.6"]
# ///
"""
Build local reading editions with KPress: one tabbed HTML page per view, the authored
Markdown, a linked PDF for selected views, and approved data downloads, all from the
same inputs.

    uv run build.py edition.yaml --out out/staging
    uv run build.py edition.yaml --out out/staging --pdf --chromium /path/to/chrome

The config names the views, which records generate the glossary and FAQ views, which
data files are approved for download, and whether the FAQ is enabled. See
`edition.example.yaml`. Build into a fresh staging directory, then promote with
`check.py ... --promote`, which runs every check and replaces the last complete edition
only when they all pass.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import re
import shutil
import sys
from dataclasses import dataclass, replace
from html import escape, unescape
from importlib.metadata import version
from importlib.resources import files
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from kpress.format import (
    DocumentInput,
    DocumentTree,
    Heading,
    RenderOptions,
    TocEntry,
    materialize_package_assets,
    render_page,
)
from markupsafe import Markup
from ruamel.yaml import YAML

HERE = Path(__file__).resolve().parent
ORIGIN = "http://edition.invalid"
STATUS_LABELS = {
    "incomplete": "Incomplete",
    "in-progress": "In progress",
    "needs-clarification": "Needs clarification",
}
KPRESS_LICENSES = (
    "github-slugger",
    "katex",
    "lucide",
    "pt-serif",
    "source-sans-3",
    "source-serif-4",
)

_yaml = YAML(typ="safe")
_jinja = Environment(
    loader=FileSystemLoader(HERE / "templates"),
    autoescape=True,
    undefined=StrictUndefined,
    keep_trailing_newline=True,
)


class BuildError(Exception):
    pass


@dataclass
class View:
    id: str
    label: str
    stem: str
    kind: str
    markdown_text: str
    pdf: bool
    generated: bool = False

    @property
    def html(self) -> str:
        return f"{self.stem}.html"

    @property
    def markdown(self) -> str:
        return f"{self.stem}.md"


# ---- Config and records ----


def load_yaml(path: Path) -> Any:
    return _yaml.load(path.read_text(encoding="utf-8"))


def payload(path: Path) -> dict[str, Any]:
    doc = load_yaml(path)
    envelope = (doc.get("softschema") or {}).get("envelope")
    return doc[envelope] if envelope else doc


def load_config(path: Path) -> dict[str, Any]:
    cfg = load_yaml(path)
    for key in ("slug", "title", "edition", "source_revision", "views"):
        if not cfg.get(key):
            raise BuildError(f"{path}: `{key}` is required")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(cfg["slug"])):
        raise BuildError(f"{path}: slug must be lowercase words joined by hyphens")
    cfg["_root"] = path.parent
    return cfg


def view_stem(cfg: dict[str, Any], view: dict[str, Any]) -> str:
    return Path(view.get("source") or f"{cfg['slug']}-{view['id']}.md").stem


# ---- Generated views ----


def source_links(sources_path: Path | None) -> dict[str, dict[str, Any]]:
    if sources_path is None or not sources_path.is_file():
        return {}
    return {s["id"]: s for s in payload(sources_path).get("items") or []}


def cite(src: dict[str, Any], sources: dict[str, dict[str, Any]]) -> str:
    record = sources.get(src["source_id"], {})
    label = f"{record.get('title', src['source_id'])}, {src['locator']}"
    url = record.get("url")
    return f"[{label}]({url})" if url else label


def anchored_heading(record_id: str, text: str) -> str:
    """One h3 whose id is the record's ID, so a deep link to the record resolves.

    A Markdown heading would also get KPress 0.3.13's slug id, so a separate anchor
    beside it repeats the id whenever the slug equals the record ID. Raw HTML headings
    skip the slugger; `toc_from_headings` puts them back in the table of contents.
    """
    return f'<h3 id="{escape(record_id)}">{escape(" ".join(text.split()))}</h3>'


def glossary_markdown(records: Path, sources: dict[str, dict[str, Any]], title: str) -> str:
    gloss = payload(records)
    groups = gloss.get("groups") or {}
    terms = gloss.get("terms") or []
    lines = [f"# {gloss.get('title') or title}", ""]
    ordered: list[tuple[str | None, list[dict[str, Any]]]] = []
    if groups:
        for key, heading in groups.items():
            ordered.append((heading, [t for t in terms if t.get("group") == key]))
        ungrouped = [t for t in terms if t.get("group") not in groups]
        if ungrouped:
            ordered.append(("Other Terms", ungrouped))
    else:
        ordered.append((None, terms))
    for heading, group_terms in ordered:
        if heading:
            lines += [f"## {heading}", ""]
        for term in sorted(group_terms, key=lambda t: str(t["label"]).casefold()):
            lines += [anchored_heading(str(term["id"]), str(term["label"])), ""]
            lines += [" ".join(str(term["definition"]).split()), ""]
            for field in ("notation", "detail", "example"):
                if term.get(field):
                    lines += [" ".join(str(term[field]).split()), ""]
            cites = "; ".join(cite(s, sources) for s in term["sources"])
            lines += [f"Source: {cites}", ""]
            if term.get("related"):
                labels = {t["id"]: t["label"] for t in terms}
                related = ", ".join(f"[{labels.get(r, r)}](#{r})" for r in term["related"])
                lines += [f"Related: {related}", ""]
    return "\n".join(lines).rstrip() + "\n"


def faq_markdown(
    records: Path, sources: dict[str, dict[str, Any]], title: str, stems: dict[str, str]
) -> str:
    faq = payload(records)
    groups = faq.get("groups") or {}
    entries = faq.get("entries") or []
    lines = [f"# {faq.get('title') or title}", ""]
    keys = list(groups) or sorted({e["group"] for e in entries})
    for key in keys:
        lines += [f"## {groups.get(key, key)}", ""]
        for e in (e for e in entries if e["group"] == key):
            lines += [anchored_heading(str(e["id"]), str(e["question"])), ""]
            answer = " ".join(str(e["answer"]).split())
            if e["status"] != "answered":
                answer = f"**{STATUS_LABELS[e['status']]}.** {answer} {' '.join(str(e['outstanding']).split())}"
            lines += [answer, ""]
            refs = []
            for loc in e["locators"]:
                target = loc["target"]
                if target == "source":
                    record = sources.get(loc.get("source_id", ""), {})
                    text = f"{record.get('title', 'Source')}, {loc['locator']}"
                    refs.append(f"[{text}]({record['url']})" if record.get("url") else text)
                elif target in stems:
                    refs.append(f"[{target.capitalize()}]({stems[target]}.md{loc['locator']})")
            if refs:
                lines += ["See: " + " · ".join(refs), ""]
    return "\n".join(lines).rstrip() + "\n"


def load_views(cfg: dict[str, Any]) -> list[View]:
    root: Path = cfg["_root"]
    faq_enabled = cfg.get("faq_enabled", True)
    records_dir = root / cfg["records"] if cfg.get("records") else None
    sources = source_links(records_dir / "sources.yaml" if records_dir else None)
    stems = {v["id"]: view_stem(cfg, v) for v in cfg["views"]}
    views: list[View] = []
    for v in cfg["views"]:
        kind = v.get("kind", "prose")
        if kind == "faq" and not faq_enabled:
            continue
        stem = stems[v["id"]]
        generated = kind in {"glossary", "faq"} and bool(v.get("from_records"))
        if kind == "glossary" and v.get("from_records"):
            if records_dir is None:
                raise BuildError("glossary from_records needs `records`")
            text = glossary_markdown(records_dir / "glossary.yaml", sources, v["label"])
        elif kind == "faq" and v.get("from_records"):
            if records_dir is None:
                raise BuildError("faq from_records needs `records`")
            text = faq_markdown(records_dir / "faq.yaml", sources, v["label"], stems)
        else:
            text = (root / v["source"]).read_text(encoding="utf-8")
        views.append(View(v["id"], v["label"], stem, kind, text, bool(v.get("pdf")), generated))
    if not views:
        raise BuildError("the config has no enabled view to build")
    if views[0].stem != cfg["slug"]:
        raise BuildError(f"the first view's file stem must be the slug {cfg['slug']!r}")
    return views


# ---- Rendering ----


def strip_frontmatter(text: str) -> tuple[str, dict[str, Any]]:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end > 0:
            return text[end + 5 :], _yaml.load(text[4:end]) or {}
    return text, {}


def link_rewriter(stems: set[str], disabled: set[str]):
    """Point links to authored Markdown views at their HTML pages."""
    pattern = re.compile(r'href="([a-z0-9-]+)\.md(?=["#])')

    def rewrite(tree: DocumentTree) -> DocumentTree:
        def sub(m: re.Match[str]) -> str:
            stem = m.group(1)
            if stem in disabled:
                raise BuildError(f"a page links to the disabled view {stem}.md")
            return f'href="{stem}.html' if stem in stems else m.group(0)

        return replace(tree, html=pattern.sub(sub, tree.html))

    return rewrite


HTML_HEADING = re.compile(r'<h([1-6])\b[^>]*?\bid="([^"]*)"[^>]*>(.*?)</h\1>', re.S)


def toc_from_headings(tree: DocumentTree) -> DocumentTree:
    """Rebuild the headings and TOC from every heading with an id in the page.

    KPress builds its TOC from Markdown headings only, before this transform runs, so a
    page whose headings are raw HTML must rebuild it. Nesting follows KPress: a lone
    leading h1 is the title and is left out, and each entry sits one level under the
    nearest preceding shallower heading.
    """
    headings = [
        Heading(
            level=int(level),
            title=" ".join(unescape(re.sub(r"<[^>]+>", "", text)).split()),
            id=unescape(hid),
        )
        for level, hid, text in HTML_HEADING.findall(tree.html)
    ]
    listed = headings
    if headings and headings[0].level == 1 and sum(h.level == 1 for h in headings) == 1:
        listed = headings[1:]
    toc: list[TocEntry] = []
    open_sections: list[tuple[int, int]] = []
    for h in listed:
        while open_sections and open_sections[-1][0] >= h.level:
            open_sections.pop()
        depth = open_sections[-1][1] + 1 if open_sections else 1
        open_sections.append((h.level, depth))
        toc.append(TocEntry(level=depth, title=h.title, href=f"#{h.id}"))
    return replace(tree, headings=headings, toc=toc)


def render_views(cfg: dict[str, Any], views: list[View], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    stems = {v.stem for v in views}
    all_stems = {view_stem(cfg, v) for v in cfg["views"]}
    pdf_view = next((v for v in views if v.pdf), None)
    data_index = "data/index.md" if cfg.get("data") else None
    rev = str(cfg["source_revision"])
    footer = _jinja.get_template("footer.html").render(
        title=cfg["title"],
        edition=cfg["edition"],
        source_revision_short=rev[:12],
        published=cfg.get("published"),
        credits_html=Markup(cfg.get("credits_html", "")),
        kpress_version=version("kpress"),
    )
    head = _jinja.get_template("head.html").render(
        stylesheet="edition.css",
        noindex=bool(cfg.get("noindex")),
        print_footer=f"{cfg['title']} · Edition {cfg['edition']}",
    )
    assets = None
    rewrite = link_rewriter(stems, all_stems - stems)

    def rewrite_with_toc(tree: DocumentTree) -> DocumentTree:
        return toc_from_headings(rewrite(tree))

    for view in views:
        body, frontmatter = strip_frontmatter(view.markdown_text)
        header = _jinja.get_template("header.html").render(
            views=views,
            current=view,
            pdf=f"{pdf_view.stem}.pdf" if pdf_view else None,
            data_index=data_index,
        )
        title = str(
            frontmatter.get("title") or next(iter(re.findall(r"(?m)^# (.+)$", body)), view.label)
        )
        page = render_page(
            DocumentInput(
                title=title,
                source_text=view.markdown_text,
                source_path=view.markdown,
                logical_path=view.html,
                body_markdown=body,
                frontmatter=frontmatter,
            ),
            RenderOptions(
                asset_mode="hashed",
                asset_url_prefix="./_kpress/",
                include_toc="on",
                toc_collapse_depth=1,
                show_doc_header=False,
                show_frontmatter=False,
                content_card=False,
                widgets={"settings": {"choosers": ["theme", "reading-font"]}},
                header_html=header,
                footer_html=footer,
                head_extra_html=head,
                transform_tree=rewrite_with_toc if view.generated else rewrite,
            ),
        )
        if page.diagnostics:
            raise BuildError(f"KPress diagnostics in {view.markdown}: {page.diagnostics}")
        (out / view.html).write_text(page.html, encoding="utf-8")
        (out / view.markdown).write_text(view.markdown_text, encoding="utf-8")
        assets = page.assets if assets is None else assets.merged(page.assets)

    # A real error, not an assert: `python -O` strips asserts.
    if assets is None:
        raise BuildError("no enabled view was rendered")
    materialize_package_assets(assets, out / "_kpress")
    licenses = out / "_kpress" / "licenses"
    licenses.mkdir(parents=True, exist_ok=True)
    package_licenses = files("kpress").joinpath("licenses")
    for name in KPRESS_LICENSES:
        res = package_licenses.joinpath(f"{name}.txt")
        if res.is_file():
            (licenses / f"{name}.txt").write_bytes(res.read_bytes())
    (licenses / "source.txt").write_text(
        f"KPress {version('kpress')} browser assets\n"
        f"Corresponding source: https://github.com/jlevy/kpress/tree/v{version('kpress')}\n",
        encoding="utf-8",
    )
    shutil.copyfile(HERE / "edition.css", out / "edition.css")
    (out / "index.html").write_text(
        _jinja.get_template("redirect.html").render(
            target=views[0].html, title=cfg["title"], noindex=bool(cfg.get("noindex"))
        ),
        encoding="utf-8",
    )


# Names the builder writes itself at the edition root and in data/; static files and
# data may not replace them. Each view also reserves its page, Markdown, and PDF.
GENERATED = {"_kpress", "data", "index.html", "edition.css", "build.json"}
GENERATED_DATA = {"index.md"}


def generated_names(cfg: dict[str, Any]) -> set[str]:
    """Casefolded names the builder writes at the edition root.

    Every configured view reserves its names, enabled or not, so a static file can
    never stand in for a view. Case is ignored because macOS and Windows file systems
    ignore it.
    """
    names = set(GENERATED)
    for v in cfg["views"]:
        stem = view_stem(cfg, v)
        names |= {f"{stem}.html", f"{stem}.md", f"{stem}.pdf"}
    return {n.casefold() for n in names}


def output_name(value: str, what: str) -> str:
    """A destination is a plain file name inside the edition, never a path."""
    name = Path(value).name
    if name != value.rstrip("/").split("/")[-1] or name in {"", ".", ".."}:
        raise BuildError(f"{what} {value!r} must end in a plain file name")
    return name


REGISTER_NAME = "clarifications.md"
REGISTER_CONTRACT = re.compile(
    r"(?m)^\s*contract:\s*['\"]?ultimate_explainer:ClarificationRegister/"
)


def is_private_register(src: Path) -> bool:
    """Whether a source file is the private clarification register or a copy of it.

    Judged by the source, never by the name it would be published under: the file
    (after following links) is named clarifications.md, or its Softschema header
    declares the register's contract. The header sits at the top, so only the start
    of the file is read.
    """
    if src.resolve().name == REGISTER_NAME:
        return True
    with src.open("rb") as f:
        head = f.read(64 * 1024).decode("utf-8", errors="replace")
    return bool(REGISTER_CONTRACT.search(head))


def refuse_private_register(src: Path, what: str) -> None:
    # Follow linked folders, because copytree copies what they point to.
    files = (
        sorted(Path(d) / f for d, _, names in os.walk(src, followlinks=True) for f in names)
        if src.is_dir()
        else [src]
    )
    for path in files:
        if is_private_register(path):
            raise BuildError(
                f"{what} {path} is the private clarifications register and cannot be published"
            )


def copy_static(cfg: dict[str, Any], out: Path) -> None:
    """Copy static files and folders by name into the edition root.

    Source paths come from the author's config and may point outside it; destinations
    are confined to the edition root and may not replace generated files.
    """
    root: Path = cfg["_root"]
    reserved = generated_names(cfg)
    taken: set[str] = set()
    for rel in cfg.get("static") or []:
        src = root / rel
        name = output_name(str(rel), "static path")
        if name.casefold() in reserved:
            raise BuildError(f"static {rel!r} would replace the generated {name}")
        if name.casefold() in taken:
            raise BuildError(f"static {rel!r} repeats the name {name}")
        taken.add(name.casefold())
        refuse_private_register(src, "static")
        dest = out / name
        if src.is_dir():
            shutil.copytree(src, dest)
        else:
            shutil.copyfile(src, dest)


def copy_data(cfg: dict[str, Any], out: Path) -> None:
    """Copy only data files the config marks approved, plus a readable index."""
    items = cfg.get("data") or []
    if not items:
        return
    root: Path = cfg["_root"]
    data = out / "data"
    data.mkdir()
    lines = [f"# Data for {cfg['title']}", "", "| File | Contents |", "| --- | --- |"]
    taken: set[str] = set()
    for item in items:
        if not item.get("approved"):
            raise BuildError(f"data file {item['path']} is not approved for publication")
        publish_as = item.get("publish_as")
        if publish_as is not None and ("/" in publish_as or publish_as in {"", ".", ".."}):
            raise BuildError(f"publish_as {publish_as!r} must be a plain file name")
        name = publish_as or Path(item["path"]).name
        if name.casefold() in GENERATED_DATA:
            raise BuildError(f"data file {item['path']} would replace the generated data/{name}")
        if name.casefold() in taken:
            raise BuildError(f"data file {item['path']} repeats the name data/{name}")
        taken.add(name.casefold())
        refuse_private_register(root / item["path"], "data file")
        shutil.copyfile(root / item["path"], data / name)
        lines.append(f"| [{name}]({name}) | {item.get('description', '')} |")
    (data / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---- PDF ----


def serve(route: Any, root: Path, base: str) -> None:
    """Serve the bundle at the base path without a server or network access."""
    url = urlsplit(route.request.url)
    path_part = unquote(url.path)
    if f"{url.scheme}://{url.netloc}" != ORIGIN or not path_part.startswith(base):
        route.abort()
        return
    path = (root / path_part[len(base) :]).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        route.fulfill(status=404)
        return
    route.fulfill(
        path=path, content_type=mimetypes.guess_type(path)[0] or "application/octet-stream"
    )


def build_pdfs(
    views: list[View], out: Path, chromium: str | None, published_url: str | None
) -> list[str]:
    from playwright.sync_api import sync_playwright

    portable_links = (HERE / "print-links.js").read_text(encoding="utf-8")
    pages = [v.html for v in views]
    made: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=chromium) if chromium else pw.chromium.launch()
        try:
            for view in (v for v in views if v.pdf):
                page = browser.new_page()
                page.route("**/*", lambda route: serve(route, out.resolve(), "/"))
                page.goto(f"{ORIGIN}/{view.html}", wait_until="networkidle")
                page.emulate_media(media="print")
                page.evaluate(
                    """async () => {
                      await document.fonts.ready;
                      const images = [...document.querySelectorAll('article img')];
                      for (const image of images) image.loading = 'eager';
                      await Promise.all(images.map(image => image.decode().catch(() => {})));
                    }"""
                )
                page.evaluate(portable_links, {"publishedUrl": published_url, "viewPages": pages})
                page.pdf(
                    path=out / f"{view.stem}.pdf",
                    format="Letter",
                    print_background=True,
                    prefer_css_page_size=True,
                    tagged=True,
                    outline=True,
                )
                page.close()
                made.append(f"{view.stem}.pdf")
        finally:
            browser.close()
    return made


def write_build_record(cfg: dict[str, Any], views: list[View], out: Path) -> None:
    """Public build record: edition identity and file digests, no local paths."""
    digests = {
        p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(out.rglob("*"))
        if p.is_file() and p.name != "build.json"
    }
    record = {
        "slug": cfg["slug"],
        "edition": str(cfg["edition"]),
        "source_revision": str(cfg["source_revision"]),
        "views": [v.id for v in views],
        "faq_enabled": cfg.get("faq_enabled", True),
        "kpress": version("kpress"),
        "files": digests,
    }
    (out / "build.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def build(config: Path, out: Path, pdf: bool, chromium: str | None) -> list[View]:
    cfg = load_config(config)
    views = load_views(cfg)
    if not pdf:
        views = [replace(v, pdf=False) for v in views]
    render_views(cfg, views, out)
    copy_static(cfg, out)
    copy_data(cfg, out)
    if pdf:
        build_pdfs(views, out, chromium, cfg.get("published_url"))
    write_build_record(cfg, views, out)
    return views


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("config", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="fresh output directory")
    parser.add_argument("--pdf", action="store_true", help="print PDFs for views marked pdf: true")
    parser.add_argument("--chromium", help="Chromium executable for PDF printing")
    args = parser.parse_args(argv)
    try:
        views = build(args.config, args.out, args.pdf, args.chromium)
    except (BuildError, FileNotFoundError, FileExistsError, KeyError) as e:
        print(f"✘ {e}", file=sys.stderr)
        return 1
    print(f"✔︎ built {', '.join(v.id for v in views)} into {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
