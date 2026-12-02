"""
Local edition build and checks with KPress: tabbed views, Markdown, PDF, data, FAQ
opt-out, private-data absence, and staging at a project base path.

PDF and browser tests need Chromium. They use `UE_CHROMIUM` or the preinstalled
Playwright Chromium and skip when neither is available. Browser tests share one Chromium
(the `check_browser` fixture), and a test that seeds one defect checks only the views,
widths, and themes it asserts on; the demo is checked across the whole matrix once.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import shutil
import sys
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML

REPO = Path(__file__).resolve().parents[1]
EDITIONS = REPO / "skills" / "ultimate-explainer" / "assets" / "editions"
DEMO = REPO / "tests" / "fixtures" / "edition-demo"
WORK = REPO / "skills" / "ultimate-explainer" / "assets" / "work"
sys.path.insert(0, str(EDITIONS))

import build  # noqa: E402
import check  # noqa: E402

sys.path.insert(0, str(EDITIONS.parent / "scripts"))
import records  # noqa: E402

CHROMIUM = os.environ.get("UE_CHROMIUM") or next(
    (p for p in ("/opt/pw-browsers/chromium",) if Path(p).exists()), None
)
needs_chromium = pytest.mark.skipif(
    CHROMIUM is None, reason="no Chromium for PDF and browser checks"
)
# The single setting a test that seeds one defect checks: phone width, light theme, with
# and without scripts. The no-script deep-link check runs in the light theme.
ONE_SETTING: dict[str, Any] = {"widths": [360], "schemes": ["light"]}

yaml = YAML()


@pytest.fixture(scope="module")
def check_browser() -> Iterator[Callable[..., records.Result]]:
    """check.check_browser, run in one Chromium that this module's browser tests share.

    Starting Playwright and launching Chromium costs about half a second per call.
    Playwright's sync API allows one instance per thread, and printing a PDF starts
    KPress's own on the test thread, so the shared browser lives on a worker thread and
    every check runs there.
    """
    from playwright.sync_api import sync_playwright

    run = check.check_browser  # the real one, should a test replace check.check_browser
    worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="shared-chromium")

    def start() -> tuple[Any, Any]:
        pw = sync_playwright().start()
        try:
            return pw, pw.chromium.launch(executable_path=CHROMIUM)
        except BaseException:
            pw.stop()
            raise

    def stop(pw: Any, browser: Any) -> None:
        try:
            browser.close()
        finally:
            pw.stop()

    try:
        pw, browser = worker.submit(start).result()

        def check_in_shared_browser(
            cfg: dict[str, Any], out: Path, **narrow: Any
        ) -> records.Result:
            if not worker.submit(browser.is_connected).result():
                pytest.fail(
                    "the shared Chromium disconnected during an earlier browser test in"
                    " this module; the first such failure shows why"
                )
            return worker.submit(run, cfg, out, None, None, browser=browser, **narrow).result()

        try:
            yield check_in_shared_browser
        finally:
            worker.submit(stop, pw, browser).result()
    finally:
        worker.shutdown()


def absolute(value: str) -> str:
    return str((DEMO / value).resolve())


def config(tmp_path: Path, **changes: Any) -> Path:
    """A copy of the demo edition config with changes, written under tmp_path.

    Relative paths are resolved against the demo fixture so the copy can live anywhere.
    """
    doc = yaml.load((DEMO / "edition.yaml").read_text(encoding="utf-8"))
    doc.update(changes)
    if doc.get("records"):
        doc["records"] = absolute(doc["records"])
    else:
        doc.pop("records", None)
    for view in doc["views"]:
        view["source"] = (
            absolute(view["source"]) if not Path(view["source"]).is_absolute() else view["source"]
        )
    doc["static"] = [absolute(s) for s in doc.get("static") or []]
    for item in doc.get("data") or []:
        item["path"] = absolute(item["path"])
    path = tmp_path / "configs" / f"edition-{len(list(tmp_path.glob('configs/*')))}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.dump(doc, f)
    return path


@pytest.fixture
def cfg_path(tmp_path: Path) -> Callable[..., Path]:
    def make(**changes: Any) -> Path:
        return config(tmp_path, **changes)

    return make


def static_errors(cfg: Path, out: Path) -> list[str]:
    return check.check_static(check.load_config(cfg), out).errors


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("edition") / "out"
    build.build(DEMO / "edition.yaml", out, pdf=CHROMIUM is not None, chromium=CHROMIUM)
    return out


def test_build_produces_every_view_and_format(built: Path) -> None:
    for name in (
        "index.html",
        "demo-sort-ordering.html",
        "demo-sort-ordering.md",
        "demo-sort-ordering-review.html",
        "glossary.html",
        "glossary.md",
        "faq.html",
        "faq.md",
        "data/index.md",
        "data/glossary.yaml",
        "figures/ties.svg",
        "build.json",
        "_kpress/licenses/source.txt",
    ):
        assert (built / name).is_file(), name


def test_static_checks_pass(built: Path) -> None:
    cfg = DEMO / "edition.yaml"
    if CHROMIUM is None:
        pytest.skip("PDF not built without Chromium")
    assert static_errors(cfg, built) == []


def test_private_register_does_not_leak(built: Path) -> None:
    if any(built.glob("*.pdf")) and shutil.which("pdftotext") is None:
        pytest.skip("pdftotext is not installed, so the PDF private-data scan cannot run")
    cfg = check.load_config(DEMO / "edition.yaml")
    res = check.private_scan(cfg, built, WORK, ["PRIVATE-SENTINEL"])
    assert res.errors == []
    assert res.not_run == []


@needs_chromium
def test_unscanned_pdf_blocks_promotion(
    built: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = copy(built, tmp_path)
    edition = tmp_path / "edition"
    edition.mkdir()
    (edition / "index.html").write_text("prior", encoding="utf-8")
    # No PDF text extractor here, and a scanner that skips the PDF without saying so.
    monkeypatch.setattr(records, "pdf_text", lambda _path: None)
    monkeypatch.setattr(records, "scan_private", lambda *_args, **_kwargs: records.Scan())
    cfg = check.load_config(DEMO / "edition.yaml")
    assert check.private_scan(cfg, out, WORK, []).not_run == [
        "demo-sort-ordering.pdf: no PDF text extractor for the private-data scan"
        " (install poppler's pdftotext)"
    ]
    code = check.main(
        [str(DEMO / "edition.yaml"), str(out), "--work", str(WORK), "--promote", str(edition)]
    )
    assert code == 1
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"


def test_generated_glossary_and_faq_keep_stable_anchors(built: Path) -> None:
    glossary = (built / "glossary.html").read_text(encoding="utf-8")
    faq = (built / "faq.html").read_text(encoding="utf-8")
    # Each term and question heading carries its record ID, so deep links such as
    # glossary.md#stable-sort and faq.md#faq-ties keep resolving.
    assert '<h3 id="stable-sort">stable sort</h3>' in glossary
    assert '<h3 id="sort-key">sort key</h3>' in glossary
    assert '<h3 id="faq-ties">Will records with equal keys' in faq
    assert "<strong>Incomplete.</strong>" in faq
    assert "<strong>stable sort (or order-preserving sort)</strong>" in glossary
    # The headings still reach the table of contents.
    assert '<a class="toc-link" href="#stable-sort">stable sort</a>' in glossary
    assert '<a class="toc-link" href="#faq-ties">' in faq


def test_generated_views_have_unique_ids(built: Path) -> None:
    for name in ("glossary.html", "faq.html"):
        ids = re.findall(r'\sid="([^"]*)"', (built / name).read_text(encoding="utf-8"))
        repeated = sorted({i for i in ids if ids.count(i) > 1})
        assert repeated == [], f"{name} repeats ids {repeated}"


def test_same_definition_in_glossary_markdown_and_records(built: Path) -> None:
    md = (built / "glossary.md").read_text(encoding="utf-8")
    assert (
        "A **stable sort (or order-preserving sort)** keeps records with equal keys in their input order."
        in md
    )


def test_links_to_a_disabled_faq_are_refused(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    cfg = cfg_path(faq_enabled=False)
    explainer = (DEMO / "demo-sort-ordering.md").read_text(encoding="utf-8")
    assert "faq.md#faq-ties" in explainer
    with pytest.raises(build.BuildError, match="disabled view faq.md"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_config_with_no_enabled_view_is_refused(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    faq_only = [
        {"id": "faq", "label": "FAQ", "kind": "faq", "from_records": True, "source": "faq.md"}
    ]
    cfg = cfg_path(faq_enabled=False, views=faq_only)
    with pytest.raises(build.BuildError, match="no enabled view"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)
    assert build.main([str(cfg), "--out", str(tmp_path / "cli")]) == 1


def make_opt_out(tmp_path: Path, cfg_path: Callable[..., Path]) -> tuple[Path, Path]:
    src = tmp_path / "optout-demo.md"
    src.write_text(
        "# Opt-Out Demo\n\n## Ties\n\nSee the [glossary](glossary.md#stable-sort).\n",
        encoding="utf-8",
    )
    base_views = [
        v
        for v in yaml.load((DEMO / "edition.yaml").read_text(encoding="utf-8"))["views"]
        if v["id"] not in {"explainer", "review"}
    ]
    cfg = cfg_path(
        faq_enabled=False,
        slug=src.stem,
        views=[{"id": "explainer", "label": "Explainer", "source": str(src)}, *base_views],
    )
    out = tmp_path / "out"
    build.build(cfg, out, pdf=False, chromium=None)
    return cfg, out


def test_faq_opt_out_build_has_no_faq(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    cfg, out = make_opt_out(tmp_path, cfg_path)
    assert not (out / "faq.html").exists() and not (out / "faq.md").exists()
    assert "faq.html" not in (out / "glossary.html").read_text(encoding="utf-8")
    assert static_errors(cfg, out) == []
    (out / "faq.html").write_text("<p>stale</p>", encoding="utf-8")
    assert any(
        "faq.html exists although its view is disabled" in e for e in static_errors(cfg, out)
    )


def copy(built: Path, tmp_path: Path) -> Path:
    out = tmp_path / "out"
    shutil.copytree(built, out)
    return out


def test_broken_anchor_is_reported(built: Path, tmp_path: Path) -> None:
    out = copy(built, tmp_path)
    page = out / "demo-sort-ordering.html"
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            "glossary.html#stable-sort", "glossary.html#unstable"
        ),
        encoding="utf-8",
    )
    assert any(
        "glossary.html#unstable points to a missing anchor" in e
        for e in static_errors(DEMO / "edition.yaml", out)
    )


def test_repeated_id_is_reported(built: Path, tmp_path: Path) -> None:
    out = copy(built, tmp_path)
    page = out / "glossary.html"
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            '<h3 id="stable-sort">', '<p><a id="stable-sort"></a></p><h3 id="stable-sort">'
        ),
        encoding="utf-8",
    )
    assert any(
        "glossary.html: id 'stable-sort' appears 2 times" in e
        for e in static_errors(DEMO / "edition.yaml", out)
    )


def test_root_absolute_url_is_reported(built: Path, tmp_path: Path) -> None:
    out = copy(built, tmp_path)
    page = out / "glossary.html"
    page.write_text(
        page.read_text(encoding="utf-8").replace('href="edition.css"', 'href="/edition.css"'),
        encoding="utf-8",
    )
    assert any(
        "root-absolute URL /edition.css" in e for e in static_errors(DEMO / "edition.yaml", out)
    )


def test_missing_markdown_and_tampered_file_are_reported(built: Path, tmp_path: Path) -> None:
    out = copy(built, tmp_path)
    (out / "demo-sort-ordering-review.md").unlink()
    (out / "edition.css").write_text("/* changed */", encoding="utf-8")
    found = static_errors(DEMO / "edition.yaml", out)
    assert any("demo-sort-ordering-review.md is missing" in e for e in found)
    assert any("digest does not match edition.css" in e for e in found)


def test_files_added_after_the_build_are_reported(built: Path, tmp_path: Path) -> None:
    out = copy(built, tmp_path)
    (out / "notes-for-me.txt").write_text("remember to check ties", encoding="utf-8")
    (out / "data" / "raw-dump.csv").write_text("key,value\n", encoding="utf-8")
    found = static_errors(DEMO / "edition.yaml", out)
    assert any("notes-for-me.txt is not listed in build.json" in e for e in found)
    assert any("data/raw-dump.csv is not listed in build.json" in e for e in found)


def test_unapproved_data_is_refused(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    cfg = cfg_path(data=[{"path": "../../../skills/ultimate-explainer/assets/work/claims.yaml"}])
    with pytest.raises(build.BuildError, match="not approved"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_private_register_cannot_be_published(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    cfg = cfg_path(
        data=[
            {
                "path": "../../../skills/ultimate-explainer/assets/work/clarifications.md",
                "approved": True,
            }
        ]
    )
    with pytest.raises(build.BuildError, match="private"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_private_register_cannot_be_published_under_another_name(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    cfg = cfg_path(
        data=[
            {
                "path": "../../../skills/ultimate-explainer/assets/work/clarifications.md",
                "approved": True,
                "publish_as": "notes.md",
            }
        ]
    )
    with pytest.raises(build.BuildError, match="private"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_renamed_copy_of_the_private_register_cannot_be_published(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    notes = tmp_path / "notes.md"
    shutil.copyfile(WORK / "clarifications.md", notes)
    cfg = cfg_path(data=[{"path": str(notes), "approved": True}])
    with pytest.raises(build.BuildError, match="private"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_static_folder_cannot_carry_the_private_register(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    extras = tmp_path / "extras"
    extras.mkdir()
    shutil.copyfile(WORK / "clarifications.md", extras / "open-questions.md")
    cfg = cfg_path(static=["figures", str(extras)])
    with pytest.raises(build.BuildError, match="private"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


@needs_chromium
def test_pdf_has_clickable_external_links_and_no_private_origin(built: Path) -> None:
    assert check.check_pdf(built / "demo-sort-ordering.pdf", built / "demo-sort-ordering.md") == []


@needs_chromium
def test_pdf_missing_annotation_is_reported(built: Path, tmp_path: Path) -> None:
    md = tmp_path / "with-extra.md"
    md.write_text(
        (built / "demo-sort-ordering.md").read_text(encoding="utf-8")
        + "\n[More](https://example.org/not-in-pdf)\n",
        encoding="utf-8",
    )
    problems = check.check_pdf(built / "demo-sort-ordering.pdf", md)
    assert problems == [
        "demo-sort-ordering.pdf: no clickable link annotation for https://example.org/not-in-pdf"
    ]


@needs_chromium
def test_browser_checks_at_project_base_path(
    built: Path, cfg_path: Callable[..., Path], check_browser: Callable[..., records.Result]
) -> None:
    # Every view, width, theme, and script setting, as the command line checks them.
    cfg = check.load_config(cfg_path(base_path="/explainers/demo-sort/"))
    res = check_browser(cfg, built)
    assert res.errors == []


@needs_chromium
def test_browser_catches_request_outside_base_path(
    built: Path,
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    check_browser: Callable[..., records.Result],
) -> None:
    out = copy(built, tmp_path)
    page = out / "demo-sort-ordering-review.html"
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            "</article>", '<img src="/logo.svg" alt="logo"></article>', 1
        ),
        encoding="utf-8",
    )
    cfg = check.load_config(cfg_path(base_path="/explainers/demo-sort/"))
    res = check_browser(cfg, out, views=["review"], **ONE_SETTING)
    assert (
        "browser: request outside the base path: /logo.svg (requested by"
        " demo-sort-ordering-review.html at 360px light, 360px light no-script)"
    ) in res.errors, res.errors


@needs_chromium
def test_browser_catches_an_anchor_that_fails_without_scripts(
    built: Path,
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    check_browser: Callable[..., records.Result],
) -> None:
    out = copy(built, tmp_path)
    page = out / "glossary.html"
    # A rule that applies only with scripts off hides the last term's heading.
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            "</head>", "<noscript><style>article h3 { display: none; }</style></noscript></head>", 1
        ),
        encoding="utf-8",
    )
    # The explainer, checked beside it, must stay clean: only the glossary is blamed.
    cfg = check.load_config(cfg_path())
    res = check_browser(cfg, out, views=["explainer", "glossary"], **ONE_SETTING)
    assert res.errors == [
        "glossary.html#stable-sort 360px light no-script: the target is not displayed"
    ]


def test_publish_as_must_be_a_plain_file_name(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    cfg = cfg_path(
        data=[
            {
                "path": "../../../skills/ultimate-explainer/assets/work/glossary.yaml",
                "approved": True,
                "publish_as": "../escape.yaml",
            }
        ]
    )
    with pytest.raises(build.BuildError, match="plain file name"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_static_cannot_overwrite_generated_files(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    kpress_dir = tmp_path / "_kpress"
    kpress_dir.mkdir()
    cfg = cfg_path(static=[str(kpress_dir)])
    with pytest.raises(build.BuildError, match="generated"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


@pytest.mark.parametrize(
    "name",
    ["glossary.md", "glossary.html", "demo-sort-ordering.html", "faq.md", "Glossary.MD"],
)
def test_static_cannot_replace_a_generated_view(
    tmp_path: Path, cfg_path: Callable[..., Path], name: str
) -> None:
    fake = tmp_path / "static" / name
    fake.parent.mkdir()
    fake.write_text("# Not the generated view\n", encoding="utf-8")
    cfg = cfg_path(static=[str(fake)])
    with pytest.raises(build.BuildError, match="generated"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_static_cannot_replace_a_view_pdf(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    fake = tmp_path / "static" / "demo-sort-ordering.pdf"
    fake.parent.mkdir()
    fake.write_bytes(b"%PDF-1.7 not the printed view")
    cfg = cfg_path(static=[str(fake)])
    with pytest.raises(build.BuildError, match="generated"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_data_cannot_replace_the_data_index(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    cfg = cfg_path(
        data=[
            {
                "path": "../../../skills/ultimate-explainer/assets/work/glossary.yaml",
                "approved": True,
                "publish_as": "index.md",
            }
        ]
    )
    with pytest.raises(build.BuildError, match="generated"):
        build.build(cfg, tmp_path / "out", pdf=False, chromium=None)


def test_two_outputs_cannot_share_a_name(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    other = tmp_path / "other" / "figures"
    other.mkdir(parents=True)
    with pytest.raises(build.BuildError, match="repeats the name figures"):
        build.build(
            cfg_path(static=["figures", str(other)]), tmp_path / "a", pdf=False, chromium=None
        )
    glossary = "../../../skills/ultimate-explainer/assets/work/glossary.yaml"
    faq = "../../../skills/ultimate-explainer/assets/work/faq.yaml"
    data = [
        {"path": glossary, "approved": True},
        {"path": faq, "approved": True, "publish_as": "glossary.yaml"},
    ]
    with pytest.raises(build.BuildError, match="repeats the name data/glossary.yaml"):
        build.build(cfg_path(data=data), tmp_path / "b", pdf=False, chromium=None)


@needs_chromium
def test_browser_catches_a_covered_deep_link_target(
    built: Path,
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    check_browser: Callable[..., records.Result],
) -> None:
    """Following the link again after the page settles never excuses a target that stays
    covered."""
    out = copy(built, tmp_path)
    page = out / "glossary.html"
    overlay = "body::after { content: ''; position: fixed; inset: 0; z-index: 9999; }"
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            "</head>", f"<noscript><style>{overlay}</style></noscript></head>", 1
        ),
        encoding="utf-8",
    )
    res = check_browser(check.load_config(cfg_path()), out, views=["glossary"], **ONE_SETTING)
    # The overlay is the body's ::after box, so the browser reports the body as on top.
    assert res.errors == [
        "glossary.html#stable-sort 360px light no-script: the target is covered by body.kpress-frame"
    ]
    assert res.warnings == []


@needs_chromium
def test_a_first_landing_that_misses_is_a_warning(
    built: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When only the retry lands the target, the cold-load miss stays visible (N6)."""
    if shutil.which("pdftotext") is None:
        pytest.skip("pdftotext is not installed, so the PDF private-data scan cannot run")
    monkeypatch.setattr(
        check, "follow_deep_link", lambda *_args: ("is out of view (top at 999px)", None)
    )
    # The command runs end to end and launches its own Chromium from --chromium. It must
    # ask for the whole matrix; the test then narrows it to the page the warning is about.
    real = check.check_browser
    asked: list[tuple[Any, ...]] = []

    def narrowed(
        cfg: dict[str, Any], out: Path, chromium: str | None, shots: Path | None, **narrowing: Any
    ) -> records.Result:
        asked.append((chromium, shots, narrowing))
        return real(cfg, out, chromium, shots, views=["glossary"], **ONE_SETTING)

    monkeypatch.setattr(check, "check_browser", narrowed)
    out = copy(built, tmp_path)
    args = [str(DEMO / "edition.yaml"), str(out), "--work", str(WORK)]
    code = check.main([*args, "--browser", "--chromium", str(CHROMIUM)])
    printed = capsys.readouterr().out
    assert asked == [(str(CHROMIUM), None, {})], (
        f"check.py called check_browser with {asked}; it must call it once, unnarrowed"
    )
    assert code == 0, printed
    warnings = [line for line in printed.splitlines() if line.startswith("⚠ glossary.html#")]
    assert warnings == [
        "⚠ glossary.html#stable-sort 360px light no-script: the first landing is out of view"
        " (top at 999px); the target landed when the link was followed again"
    ], printed


def seed(out: Path, name: str, *edits: tuple[str, str]) -> None:
    """Apply each (old, new) replacement once to the page `name` in `out`."""
    page = out / name
    html = page.read_text(encoding="utf-8")
    for old, new in edits:
        assert old in html, f"{name} has no {old!r} to replace"
        html = html.replace(old, new, 1)
    page.write_text(html, encoding="utf-8")


# Hides the view tabs from the start and shows them again 800 ms after the load event.
TABS_SHOWN_LATE = """<script>
document.addEventListener("DOMContentLoaded", () => {
  const tabs = document.querySelector(".edition-tabs");
  tabs.style.display = "none";
  addEventListener("load", () => setTimeout(() => { tabs.style.display = ""; }, 800));
});
</script></head>"""


@needs_chromium
def test_browser_judges_each_page_soon_after_its_load(
    built: Path,
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    check_browser: Callable[..., records.Result],
) -> None:
    """Loading pages ahead let a page wait up to 2 s before it was judged, so tabs hidden
    until 800 ms after load went unreported (review A1). A page is judged about 500 ms
    after its load, as when each page was loaded and judged alone."""
    out = copy(built, tmp_path)
    seed(out, "glossary.html", ("</head>", TABS_SHOWN_LATE))
    # The explainer's pages load first, so the glossary's are judged mid-pipeline.
    res = check_browser(check.load_config(cfg_path()), out, views=["explainer", "glossary"])
    assert res.errors == [
        f"glossary.html {width}px {scheme}: view tabs are not fully visible"
        for width in (360, 1280)
        for scheme in ("light", "dark")
    ]


NOT_FOUND = "Failed to load resource: the server responded with a status of 404 (Not Found)"


@needs_chromium
def test_browser_reports_failures_against_the_page_that_caused_them(
    built: Path,
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    check_browser: Callable[..., records.Result],
) -> None:
    """Several pages are open at once, so a console error and a failed request must be
    reported against the page and setting that caused them, and a clean view checked
    beside them must stay clean (review A4)."""
    out = copy(built, tmp_path)
    # Logged from the head, the error raced the image's 404, which the browser reports on
    # another channel; logged after the load event, it comes after the 404.
    late_error = (
        '<script>addEventListener("load",'
        ' () => setTimeout(() => console.error("seeded console error"), 100));</script></head>'
    )
    seed(
        out,
        "demo-sort-ordering-review.html",
        ("</head>", late_error),
        ("</article>", '<img src="/logo.svg" alt="logo"></article>'),
    )
    cfg = check.load_config(cfg_path(base_path="/explainers/demo-sort/"))
    res = check_browser(cfg, out, views=["explainer", "review"], **ONE_SETTING)
    review = "demo-sort-ordering-review.html"
    assert res.errors == [
        f"{review} 360px light: console error {NOT_FOUND}",
        f"{review} 360px light: console error seeded console error",
        f"{review} 360px light no-script: console error {NOT_FOUND}",
        "browser: request outside the base path: /logo.svg"
        f" (requested by {review} at 360px light, 360px light no-script)",
    ]


@needs_chromium
def test_browser_lists_the_settings_of_a_failed_request_in_matrix_order(
    built: Path,
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    check_browser: Callable[..., records.Result],
) -> None:
    """The settings that made a failed request are listed in matrix order, whatever order
    the requests arrived in (review A2): here the no-script page asks first."""
    out = copy(built, tmp_path)
    late_fetch = (
        '<script>addEventListener("load", () => setTimeout(() => fetch("/late.svg"), 300));'
        "</script></head>"
    )
    seed(
        out,
        "glossary.html",
        ("</head>", late_fetch),
        ("</article>", '<noscript><img src="/late.svg" alt=""></noscript></article>'),
    )
    cfg = check.load_config(cfg_path(base_path="/explainers/demo-sort/"))
    res = check_browser(cfg, out, views=["glossary"], **ONE_SETTING)
    assert (
        "browser: request outside the base path: /late.svg"
        " (requested by glossary.html at 360px light, 360px light no-script)"
    ) in res.errors, res.errors


@pytest.mark.parametrize(
    ("narrowing", "problem"),
    [
        ({"views": ["appendix"]}, "no enabled view has the id appendix"),
        ({"views": []}, "check_browser needs at least one view"),
        ({"widths": []}, "check_browser needs at least one width"),
        ({"widths": [0]}, "width 0 is not a whole number of pixels above 0"),
        ({"widths": [-360]}, "width -360 is not a whole number of pixels above 0"),
        ({"widths": [360.5]}, "width 360.5 is not a whole number of pixels above 0"),
        ({"widths": [True]}, "width True is not a whole number of pixels above 0"),
        ({"schemes": []}, "check_browser needs at least one color scheme"),
        ({"schemes": ["no-preference"]}, "unknown color scheme 'no-preference'"),
        ({"schemes": ["light", "sepia"]}, "unknown color scheme 'sepia'"),
    ],
)
def test_browser_check_refuses_a_bad_narrowing_before_it_loads_a_page(
    tmp_path: Path, narrowing: dict[str, Any], problem: str
) -> None:
    """A narrowing that names nothing the command line checks is refused up front
    (review A3). The Chromium path does not exist, so a launch would fail otherwise."""
    cfg = check.load_config(DEMO / "edition.yaml")
    with pytest.raises(ValueError, match=re.escape(problem)):
        check.check_browser(cfg, tmp_path, str(tmp_path / "no-chromium"), None, **narrowing)


@pytest.fixture(scope="module")
def long_view(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """A one-view edition long enough that its last heading sits far below the viewport."""
    tmp = tmp_path_factory.mktemp("long-view")
    sections = "\n\n".join(
        f"## Section {i}\n\n" + " ".join(["Records with equal keys keep their order."] * 60)
        for i in range(1, 41)
    )
    src = tmp / "long-view.md"
    src.write_text(f"# A Long View\n\n{sections}\n\n## The Last Heading\n\nThe end.\n")
    views = [{"id": "explainer", "label": "Explainer", "source": str(src)}]
    cfg = config(tmp, slug="long-view", faq_enabled=False, views=views, data=[])
    out = tmp / "out"
    build.build(cfg, out, pdf=False, chromium=None)
    return cfg, out


@needs_chromium
def test_deep_link_to_the_last_heading_of_a_long_view_lands(
    long_view: tuple[Path, Path], check_browser: Callable[..., records.Result]
) -> None:
    """KPress scrolls smoothly to a fragment, even without scripts, so on a long view the
    target was still moving after the fixed 200 ms wait and every real edition failed
    the no-script deep-link check (G-P7-1)."""
    cfg, out = long_view
    res = check_browser(check.load_config(cfg), out)
    assert res.errors == [], res.errors


def test_tests_leave_the_fixture_directory_clean() -> None:
    assert sorted(p.name for p in DEMO.iterdir()) == [
        "demo-sort-ordering-review.md",
        "demo-sort-ordering.md",
        "edition.yaml",
        "figures",
    ]


CLOSING = "The last paragraph says the sort is stable and ends the document here."


@pytest.fixture(scope="module")
def long_edition(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A PDF edition whose closing section runs over several pages with no heading."""
    tmp = tmp_path_factory.mktemp("long")
    sections = "\n\n".join(
        f"## Section {i}\n\n" + " ".join(["Records with equal keys keep their order."] * 40)
        for i in range(1, 13)
    )
    closing = " ".join(["Ties stay in their input order."] * 300)
    src = tmp / "long-demo.md"
    src.write_text(
        f"# A Long Demo\n\n{sections}\n\n## Closing\n\n{closing}\n\n{CLOSING}\n",
        encoding="utf-8",
    )
    cfg = config(
        tmp,
        slug="long-demo",
        views=[{"id": "explainer", "label": "Explainer", "source": str(src), "pdf": True}],
        data=[],
    )
    out = tmp / "out"
    build.build(cfg, out, pdf=True, chromium=CHROMIUM)
    return out


@needs_chromium
def test_long_document_prints_every_page(long_edition: Path) -> None:
    from pypdf import PdfReader

    assert len(PdfReader(long_edition / "long-demo.pdf").pages) > 4
    assert check.check_pdf(long_edition / "long-demo.pdf", long_edition / "long-demo.md") == []


@needs_chromium
@pytest.mark.parametrize("dropped", [1, 2])
def test_pdf_missing_its_last_pages_is_reported(
    long_edition: Path, tmp_path: Path, dropped: int
) -> None:
    from pypdf import PdfReader, PdfWriter

    reader = PdfReader(long_edition / "long-demo.pdf")
    kept = reader.pages[:-dropped]
    # Every heading stays in the cut PDF, so only the final text can reveal the cut.
    assert "Closing" in " ".join(page.extract_text() for page in kept)
    writer = PdfWriter()
    for page in kept:
        writer.add_page(page)
    writer.add_outline_item(title="A Long Demo", page_number=0)
    cut = tmp_path / "long-demo.pdf"
    writer.write(cut)
    assert check.check_pdf(cut, long_edition / "long-demo.md") == [
        "long-demo.pdf: the final text 'says the sort is stable and ends the document here.'"
        " is missing; the PDF may be truncated"
    ]


@needs_chromium
def test_truncated_pdf_is_reported(built: Path, tmp_path: Path) -> None:
    md = tmp_path / "more.md"
    md.write_text(
        (built / "demo-sort-ordering.md").read_text(encoding="utf-8")
        + "\n## A Section the PDF Lacks\n",
        encoding="utf-8",
    )
    problems = check.check_pdf(built / "demo-sort-ordering.pdf", md)
    assert problems == [
        "demo-sort-ordering.pdf: section 'A Section the PDF Lacks' is missing; the PDF may be truncated"
    ]


def test_promote_runs_checks_instead_of_trusting_the_manifest(built: Path, tmp_path: Path) -> None:
    out = copy(built, tmp_path)
    page = out / "glossary.html"
    page.write_text(
        page.read_text(encoding="utf-8").replace('href="edition.css"', 'href="/edition.css"'),
        encoding="utf-8",
    )
    edition = tmp_path / "edition"
    edition.mkdir()
    (edition / "index.html").write_text("prior", encoding="utf-8")
    code = check.main(
        [str(DEMO / "edition.yaml"), str(out), "--work", str(WORK), "--promote", str(edition)]
    )
    assert code == 1
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"


PRIVATE_QUESTION = "Is preserving input order for tied keys part of the public API?"


def small_edition(
    tmp_path: Path, cfg_path: Callable[..., Path], body: str, **changes: Any
) -> tuple[Path, Path, Path]:
    """Build a one-view edition from `body`; return its config, output, and an edition dir."""
    src = tmp_path / "small-demo.md"
    src.write_text(f"# A Small Demo\n\n## Ties\n\n{body}\n", encoding="utf-8")
    views = [{"id": "explainer", "label": "Explainer", "source": str(src)}]
    cfg = cfg_path(slug="small-demo", faq_enabled=False, views=views, data=[], **changes)
    out = tmp_path / "out"
    build.build(cfg, out, pdf=False, chromium=None)
    assert static_errors(cfg, out) == []
    edition = tmp_path / "edition"
    edition.mkdir()
    (edition / "index.html").write_text("prior", encoding="utf-8")
    return cfg, out, edition


def test_promote_without_work_scans_the_config_records(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, out, edition = small_edition(tmp_path, cfg_path, f"We still ask: {PRIVATE_QUESTION}")
    assert check.main([str(cfg), str(out), "--promote", str(edition)]) == 1
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"
    assert (
        "small-demo.md: contains private text 'Is preserving input order" in capsys.readouterr().out
    )


def test_sentinel_without_work_is_scanned(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, out, _ = small_edition(tmp_path, cfg_path, "Filed as ticket ACME-1234 internally.")
    assert check.main([str(cfg), str(out), "--sentinel", "ACME-1234"]) == 1
    assert "contains private text 'ACME-1234'" in capsys.readouterr().out


def test_mistyped_work_blocks_promotion(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    cfg, out, edition = small_edition(tmp_path, cfg_path, "Records with equal keys keep order.")
    code = check.main(
        [str(cfg), str(out), "--work", str(tmp_path / "work-typo"), "--promote", str(edition)]
    )
    assert code == 1
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"


def test_sentinel_only_scan_runs_without_any_records(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, out, edition = small_edition(
        tmp_path, cfg_path, "Filed as ticket ACME-1234 internally.", records=None
    )
    code = check.main([str(cfg), str(out), "--sentinel", "ACME-1234", "--promote", str(edition)])
    assert code == 1
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"
    assert "contains private text 'ACME-1234'" in capsys.readouterr().out


# ---- Promotion scans against the run's own register (S1) ----


def prior_kept(edition: Path) -> bool:
    return (edition / "index.html").read_text(encoding="utf-8") == "prior"


def test_promote_with_no_register_anywhere_is_refused(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """No --work and no config `records`: no register was located, the scan had nothing
    to look for, and promotion published private text (S1, case E)."""
    cfg, out, edition = small_edition(
        tmp_path, cfg_path, f"We still ask: {PRIVATE_QUESTION}", records=None
    )
    assert check.main([str(cfg), str(out), "--promote", str(edition)]) == 1
    assert prior_kept(edition)
    assert "no register located" in capsys.readouterr().out


def test_work_without_a_register_blocks_promotion(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """--work naming an existing folder without the register overrode the config's
    correct `records` and published private text (S1, case N)."""
    cfg, out, edition = small_edition(tmp_path, cfg_path, f"We still ask: {PRIVATE_QUESTION}")
    code = check.main([str(cfg), str(out), "--work", str(tmp_path), "--promote", str(edition)])
    assert code == 1
    assert prior_kept(edition)
    printed = capsys.readouterr().out
    assert "no clarifications.md here" in printed
    assert "contains private text 'Is preserving input order" in printed


DECLARED = "`register: none` in the edition config"


def test_no_register_declared_in_the_config_promotes(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """A run that kept no register says so in edition.yaml, not with a flag (N2)."""
    cfg, out, edition = small_edition(
        tmp_path,
        cfg_path,
        "Records with equal keys keep their order.",
        records=None,
        register="none",
    )
    code = check.main([str(cfg), str(out), "--promote", str(edition)])
    printed = capsys.readouterr().out
    assert code == 0, printed
    assert f"⚠ no register: declared with {DECLARED}" in printed
    assert not prior_kept(edition)


def test_no_register_contradicts_the_config_register(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, out, edition = small_edition(
        tmp_path, cfg_path, "Records keep their order.", register="none"
    )
    code = check.main([str(cfg), str(out), "--promote", str(edition)])
    assert code == 1
    assert prior_kept(edition)
    assert f"{DECLARED} declares" in capsys.readouterr().out


def test_no_register_flag_is_gone(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """`check.py --no-register --promote` published the private question while the
    register sat in a private folder beside the config (N2, case Z)."""
    private = tmp_path / "private"
    private.mkdir()
    shutil.copy(WORK / "clarifications.md", private / "clarifications.md")
    cfg, out, edition = small_edition(
        tmp_path, cfg_path, f"We still ask: {PRIVATE_QUESTION}", records=None
    )
    with pytest.raises(SystemExit) as stop:
        check.main([str(cfg), str(out), "--no-register", "--promote", str(edition)])
    assert stop.value.code == 2
    assert "unrecognized arguments: --no-register" in capsys.readouterr().err
    assert prior_kept(edition)


@pytest.mark.parametrize("decoy", ["named", "header"])
def test_declared_no_register_is_refused_beside_a_register(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str], decoy: str
) -> None:
    """The declaration is refused when a register, by name or by its contract header,
    sits under or beside the config's folder or the records folder (N2, case Z)."""
    private = tmp_path / "private"
    private.mkdir()
    name = "clarifications.md" if decoy == "named" else "open-questions.md"
    shutil.copy(WORK / "clarifications.md", private / name)
    cfg, out, edition = small_edition(
        tmp_path, cfg_path, f"We still ask: {PRIVATE_QUESTION}", records=None, register="none"
    )
    code = check.main([str(cfg), str(out), "--promote", str(edition)])
    printed = capsys.readouterr().out
    assert code == 1, printed
    assert prior_kept(edition)
    assert f"{DECLARED} declares that the run keeps no register, but" in printed, printed
    assert name in printed


def test_register_declaration_takes_only_none(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, out, edition = small_edition(tmp_path, cfg_path, "Records keep order.", register="no")
    assert check.main([str(cfg), str(out), "--promote", str(edition)]) == 2
    assert prior_kept(edition)
    assert "`register` may only be `none`" in capsys.readouterr().err


def test_check_without_a_register_is_not_run(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """Without --promote, a check that located no register printed a passing summary
    and exited 0 (N2)."""
    cfg, out, _ = small_edition(tmp_path, cfg_path, "Records keep their order.", records=None)
    code = check.main([str(cfg), str(out)])
    printed = capsys.readouterr().out
    assert code == 3, printed
    assert "∅ not run: no register located" in printed


def test_work_and_config_registers_are_both_scanned(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """With --work naming another register, the config's register is still scanned (S1)."""
    other = tmp_path / "other-work"
    shutil.copytree(WORK, other)
    register = other / "clarifications.md"
    register.write_text(
        register.read_text(encoding="utf-8").replace("Is preserving", "Is keeping"),
        encoding="utf-8",
    )
    cfg, out, edition = small_edition(tmp_path, cfg_path, f"We still ask: {PRIVATE_QUESTION}")
    code = check.main([str(cfg), str(out), "--work", str(other), "--promote", str(edition)])
    assert code == 1
    assert prior_kept(edition)
    assert "contains private text 'Is preserving input order" in capsys.readouterr().out


REVISION = "0123456789abcdef0123456789abcdef01234567"


def test_register_kept_apart_from_the_public_records_promotes(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """A register kept outside a public repository, passed with --work, may name record
    IDs and a source revision the config's public records hold (G-P7-2)."""
    public = tmp_path / "public-records"
    shutil.copytree(WORK, public)
    (public / "clarifications.md").unlink()
    private = tmp_path / "private"
    private.mkdir()
    snapshot = f"demo-sort {REVISION} src/sort.py#L10-L42"
    (private / "clarifications.md").write_text(
        (WORK / "clarifications.md")
        .read_text(encoding="utf-8")
        .replace("snapshot: source-demo-v1", f"snapshot: {snapshot}"),
        encoding="utf-8",
    )
    body = f"Claim claim-api-order cites src-sort-entry, checked at {snapshot}."
    cfg, out, edition = small_edition(tmp_path, cfg_path, body, records=str(public))
    args = [str(cfg), str(out), "--work", str(private), "--sentinel", "PRIVATE-SENTINEL"]
    code = check.main([*args, "--promote", str(edition)])
    printed = capsys.readouterr().out
    assert code == 0, printed
    assert not prior_kept(edition)


# ---- Register leaks, end to end through check.py --promote (S2, S3, S4) ----

BODY_END = "This register is private working material and never ships in an edition.\n"
DASH_LINE = "The author thinks the bound is loose — see the email from 3 May for the details."
DRAFT_URL = "https://docs.example.com/d/SECRETTOKEN123/edit"
LEAKS = {
    "A-one-sentence": (
        (
            "Determines whether the guide can promise stable ordering.",
            "Determines whether the guide can promise stable ordering."
            " The maintainers privately plan to drop it in 2.0.",
        ),
        "As it stands, the maintainers privately plan to drop it in 2.0.",
    ),
    "B-punctuation": (
        None,
        "Open: is preserving input order for tied keys part of the public API.",
    ),
    "C-approved-no": (
        ("reader_note_approved: true", "reader_note_approved: no"),
        "> **Under construction.** The example preserves the input order of ties."
        " The API guarantee is unresolved.",
    ),
    "D2-dash-wrap": (
        (BODY_END, BODY_END + DASH_LINE + "\n"),
        "The author thinks the bound is loose\n— see the email from 3 May for the details.",
    ),
    "F-angle-email": (
        ("      blocks:", "      request_ref: Jane Doe <jane.doe@uni.example>\n      blocks:"),
        "Write to jane.doe@uni.example.",
    ),
    "H-table-cell": (
        (
            BODY_END,
            BODY_END + "\n| Q-007 | The referee report calls the tie rule unfixable | now |\n",
        ),
        "| Issue | Status |\n| --- | --- |\n| The referee report calls the tie rule unfixable | open |",
    ),
    "I-items-mapping": (
        ("  items:\n    - id: Q-007\n", "  items:\n    Q-007:\n"),
        f"We still ask: {PRIVATE_QUESTION}",
    ),
    "J-free-text-in-blocks": (
        (
            "blocks: [claim-api-order]",
            "blocks: [claim-api-order, the author asked us not to publish the counterexample]",
        ),
        "Note that the author asked us not to publish the counterexample.",
    ),
    "K-md-link-url": (
        (BODY_END, BODY_END + f"Draft shared at [the working copy]({DRAFT_URL}) for review.\n"),
        f"See [the latest draft]({DRAFT_URL}).",
    ),
}


@pytest.mark.parametrize("case", list(LEAKS))
def test_register_leak_blocks_promotion(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str], case: str
) -> None:
    """Each leak the security review published through check.py --promote now blocks it."""
    edit, body = LEAKS[case]
    work = tmp_path / "work"
    shutil.copytree(WORK, work)
    if edit:
        register = work / "clarifications.md"
        text = register.read_text(encoding="utf-8")
        assert edit[0] in text
        register.write_text(text.replace(edit[0], edit[1]), encoding="utf-8")
    cfg, out, edition = small_edition(tmp_path, cfg_path, body, records=str(work))
    code = check.main([str(cfg), str(out), "--promote", str(edition)])
    printed = capsys.readouterr().out
    assert code == 1, printed
    assert prior_kept(edition)
    assert "small-demo.md: contains private text" in printed, printed


def test_check_exits_3_when_output_is_not_run(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """Without --promote, output the scan could not read printed a passing summary and
    exited 0 (S6)."""
    cfg, out, _ = small_edition(tmp_path, cfg_path, "Records with equal keys keep their order.")
    (out / "data.json.gz").write_bytes(gzip.compress(PRIVATE_QUESTION.encode()))
    rerecord(out)
    code = check.main([str(cfg), str(out)])
    printed = capsys.readouterr().out
    assert code == 3, printed
    assert "∅ not run: data.json.gz: not UTF-8 text" in printed


# ---- KPress's renderer assets and the private-data scan ----

SENTINEL = "PRIVATE-SENTINEL"
FONT = "_kpress/fonts/pt-serif-latin-400-normal.woff2"


def kpress_fonts(out: Path) -> list[str]:
    return sorted(p.relative_to(out).as_posix() for p in out.glob("_kpress/**/*.woff2"))


def rerecord(out: Path) -> None:
    """Rewrite build.json's digests for the output as it now stands.

    A seeded defect then reaches the private-data scan with build.json vouching for it,
    as if the build had written it, so the static checks pass and only the scan can
    block it.
    """
    path = out / "build.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["files"] = {
        p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(out.rglob("*"))
        if p.is_file() and p.name != "build.json"
    }
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def scan(cfg: Path, out: Path) -> Any:
    loaded = check.load_config(cfg)
    return check.private_scan(loaded, out, check.records_dir(loaded), [SENTINEL])


def promotable(tmp_path: Path, cfg_path: Callable[..., Path]) -> tuple[Path, Path, Path]:
    """A small real edition that passes every check, its config's records holding a
    clarification register, scanned for the sentinel too. Each seeded defect starts here.
    """
    cfg, out, edition = small_edition(
        tmp_path, cfg_path, "Records with equal keys keep their input order."
    )
    assert kpress_fonts(out), "the edition should ship KPress's binary fonts"
    clean = scan(cfg, out)
    assert (clean.errors, clean.not_run) == ([], [])
    return cfg, out, edition


def refused(cfg: Path, out: Path, edition: Path, capsys: pytest.CaptureFixture[str]) -> str:
    """Check with promotion, assert the prior edition stayed, and return the report."""
    code = check.main([str(cfg), str(out), "--sentinel", SENTINEL, "--promote", str(edition)])
    printed = capsys.readouterr().out
    assert code == 1, printed
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"
    return printed


@needs_chromium
def test_demo_edition_with_a_register_promotes(
    built: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The whole demo, scanned for its clarification register and a sentinel, passes and
    replaces the prior edition: the binary fonts KPress ships are exempt from the scan.
    """
    if shutil.which("pdftotext") is None:
        pytest.skip("pdftotext is not installed, so the PDF private-data scan cannot run")
    out = copy(built, tmp_path)
    fonts = kpress_fonts(out)
    assert fonts
    edition = tmp_path / "edition"
    edition.mkdir()
    (edition / "index.html").write_text("prior", encoding="utf-8")
    args = [str(DEMO / "edition.yaml"), str(out), "--work", str(WORK), "--sentinel", SENTINEL]
    code = check.main([*args, "--promote", str(edition)])
    printed = capsys.readouterr().out
    assert code == 0, printed
    assert "∅ not run" not in printed
    assert f"{len(fonts)} files under _kpress/ the scan cannot read as text" in printed
    assert (edition / "index.html").read_text(encoding="utf-8") != "prior"
    assert all((edition / f).is_file() for f in [*fonts, "glossary.html", "faq.html"])
    assert (tmp_path / "edition.previous" / "index.html").read_text(encoding="utf-8") == "prior"


def test_small_edition_with_a_register_promotes(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, out, edition = promotable(tmp_path, cfg_path)
    code = check.main([str(cfg), str(out), "--sentinel", SENTINEL, "--promote", str(edition)])
    printed = capsys.readouterr().out
    assert code == 0, printed
    assert (edition / FONT).is_file()
    assert (tmp_path / "edition.previous" / "index.html").read_text(encoding="utf-8") == "prior"


def test_altered_font_stays_not_run_and_blocks_promotion(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, out, edition = promotable(tmp_path, cfg_path)
    font = out / FONT
    data = bytearray(font.read_bytes())
    data[len(data) // 2] ^= 0xFF
    font.write_bytes(bytes(data))
    rerecord(out)
    assert static_errors(cfg, out) == []
    not_run = scan(cfg, out).not_run
    assert not_run == [
        f"{FONT}: not UTF-8 text; not exempted:"
        f" no file KPress {check.KPRESS_PIN} ships has these bytes"
    ]
    printed = refused(cfg, out, edition, capsys)
    assert f"∅ not run: {FONT}: not UTF-8 text" in printed
    assert ": 0 errors," in printed


@pytest.mark.parametrize(
    ("kind", "reason"),
    [
        ("foreign", f"no file KPress {check.KPRESS_PIN} ships has these bytes"),
        ("link", "it is reached through a link"),
    ],
)
def test_file_kpress_does_not_ship_stays_not_run(
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    capsys: pytest.CaptureFixture[str],
    kind: str,
    reason: str,
) -> None:
    cfg, out, edition = promotable(tmp_path, cfg_path)
    extra = out / "_kpress" / "fonts" / "extra.woff2"
    if kind == "foreign":
        extra.write_bytes(b"wOF2" + bytes(range(256)))
    else:
        # Bytes KPress does ship, but reached through a link the edition would publish.
        extra.symlink_to(Path(FONT).name)
    rerecord(out)
    assert static_errors(cfg, out) == []
    not_run = scan(cfg, out).not_run
    assert not_run == [f"_kpress/fonts/extra.woff2: not UTF-8 text; not exempted: {reason}"]
    assert ": 0 errors," in refused(cfg, out, edition, capsys)


@pytest.mark.parametrize(
    ("mismatch", "reason"),
    [
        ("recorded", "installed KPress is 0.3.13, build.json records 0.3.12"),
        ("installed", "installed KPress is 0.3.14, build.json records 0.3.13"),
        ("unpinned", "build.json records 0.3.14, and editions pin 0.3.13"),
        ("not-installed", "KPress is not installed here"),
    ],
)
def test_kpress_version_mismatch_keeps_fonts_not_run(
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    mismatch: str,
    reason: str,
) -> None:
    cfg, out, edition = promotable(tmp_path, cfg_path)
    installed = {"installed": "0.3.14", "unpinned": "0.3.14", "not-installed": None}
    if mismatch in installed:
        monkeypatch.setattr(check, "installed_kpress_version", lambda: installed[mismatch])
    if mismatch in {"recorded", "unpinned"}:
        record = json.loads((out / "build.json").read_text(encoding="utf-8"))
        record["kpress"] = "0.3.12" if mismatch == "recorded" else "0.3.14"
        (out / "build.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    assert static_errors(cfg, out) == []
    not_run = scan(cfg, out).not_run
    assert sorted(n.split(": ")[0] for n in not_run) == kpress_fonts(out), not_run
    assert all(reason in n for n in not_run), not_run
    assert ": 0 errors," in refused(cfg, out, edition, capsys)


@pytest.mark.parametrize("target", ["_kpress/licenses/source.txt", "_kpress/fonts/notes.woff2"])
def test_private_text_in_a_kpress_text_file_is_an_error(
    tmp_path: Path, cfg_path: Callable[..., Path], capsys: pytest.CaptureFixture[str], target: str
) -> None:
    """The exemption never covers text: a text file under _kpress/ is scanned, whatever
    its name, and private text in it is an error."""
    cfg, out, edition = promotable(tmp_path, cfg_path)
    path = out / target
    before = path.read_text(encoding="utf-8") if path.exists() else ""
    path.write_text(f"{before}{PRIVATE_QUESTION}\n", encoding="utf-8")
    rerecord(out)
    assert static_errors(cfg, out) == []
    found = scan(cfg, out)
    assert found.not_run == []
    leak = f"{target}: contains private text 'Is preserving input order"
    assert found.errors and all(e.startswith(leak) for e in found.errors), found.errors
    assert leak in refused(cfg, out, edition, capsys)


def test_promotion_checks_digests_on_the_copy_it_publishes(
    tmp_path: Path,
    cfg_path: Callable[..., Path],
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A page changed in staging after check.py's static checks, but before the copy, was
    published although build.json no longer vouched for it (N3)."""
    cfg, out, edition = promotable(tmp_path, cfg_path)
    copytree = shutil.copytree

    def late_edit_then_copy(src: Any, dst: Any, *args: Any, **kwargs: Any) -> Any:
        page = Path(src) / "small-demo.md"
        if Path(src) == out:  # copytree recurses through itself for subfolders
            page.write_text(page.read_text(encoding="utf-8") + "\nEdited late.\n")
        return copytree(src, dst, *args, **kwargs)

    monkeypatch.setattr(shutil, "copytree", late_edit_then_copy)
    printed = refused(cfg, out, edition, capsys)
    assert "build.json digest does not match small-demo.md" in printed, printed


def test_promote_hook_vouches_for_kpress_fonts_only(
    tmp_path: Path, cfg_path: Callable[..., Path]
) -> None:
    """check.py's hook vouches only for fonts KPress ships, through promote's contract (N5)."""
    cfg, out, edition = promotable(tmp_path, cfg_path)
    loaded = check.load_config(cfg)
    work, public = check.scan_scope(loaded, None)
    (out / "_kpress" / "fonts" / "extra.woff2").write_bytes(b"wOF2" + bytes(range(256)))
    res = records.promote(
        out,
        edition,
        {"checks": [], "artifacts": []},
        work,
        [SENTINEL],
        public=public,
        exempt=check.promote_exemption,
    )
    assert res.not_run == ["_kpress/fonts/extra.woff2: not UTF-8 text"], res.not_run
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"
    (out / "_kpress" / "fonts" / "extra.woff2").unlink()
    res = records.promote(
        out,
        edition,
        {"checks": [], "artifacts": []},
        work,
        [SENTINEL],
        public=public,
        exempt=check.promote_exemption,
    )
    assert res.errors == [] and res.not_run == [], (res.errors, res.not_run)
    assert (edition / FONT).is_file()


def test_kpress_pin_matches_the_script_headers() -> None:
    """check.py exempts only the KPress release build.py renders with."""
    spec = f'"kpress[pdf]=={check.KPRESS_PIN}"'
    for script in (EDITIONS / "build.py", EDITIONS / "check.py"):
        header = script.read_text(encoding="utf-8").split("# ///", 2)[1]
        assert spec in header, script.name
