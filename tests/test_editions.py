"""
Local edition build and checks with KPress: tabbed views, Markdown, PDF, data, FAQ
opt-out, private-data absence, and staging at a project base path.

PDF and browser tests need Chromium. They use `UE_CHROMIUM` or the preinstalled
Playwright Chromium and skip when neither is available.
"""

from __future__ import annotations

import os
import re
import shutil
import sys
from collections.abc import Callable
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

yaml = YAML()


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
    monkeypatch.setattr(records, "scan_private", lambda *_args: records.Result())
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
def test_browser_checks_at_project_base_path(built: Path, cfg_path: Callable[..., Path]) -> None:
    cfg = check.load_config(cfg_path(base_path="/explainers/demo-sort/"))
    res = check.check_browser(cfg, built, CHROMIUM, None)
    assert res.errors == []


@needs_chromium
def test_browser_catches_request_outside_base_path(
    built: Path, tmp_path: Path, cfg_path: Callable[..., Path]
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
    res = check.check_browser(cfg, out, CHROMIUM, None)
    assert any("request outside the base path: /logo.svg" in e for e in res.errors)


@needs_chromium
def test_browser_catches_an_anchor_that_fails_without_scripts(
    built: Path, tmp_path: Path, cfg_path: Callable[..., Path]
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
    res = check.check_browser(check.load_config(cfg_path()), out, CHROMIUM, None)
    assert any(
        e.startswith("glossary.html#stable-sort 360px no-script: the target") for e in res.errors
    ), res.errors
    assert not any("demo-sort-ordering" in e for e in res.errors), res.errors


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
needs_layer2_scan = pytest.mark.xfail(
    strict=True, reason="needs layer-2 records.scan_private contract (ue-ryid)"
)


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


@needs_layer2_scan
def test_mistyped_work_blocks_promotion(tmp_path: Path, cfg_path: Callable[..., Path]) -> None:
    cfg, out, edition = small_edition(tmp_path, cfg_path, "Records with equal keys keep order.")
    code = check.main(
        [str(cfg), str(out), "--work", str(tmp_path / "work-typo"), "--promote", str(edition)]
    )
    assert code == 1
    assert (edition / "index.html").read_text(encoding="utf-8") == "prior"


@needs_layer2_scan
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
