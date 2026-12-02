# Ultimate Explainer

**An agent skill that turns a difficult technical work into a first-principles
explainer, an independent critical review, and linked editions that let readers check
every claim against its evidence.**

Give it a paper, a software codebase, a Lean project, or a bundle of sources.
A full run produces:

- **Explainer:** a standalone paper that opens with the problem and a scoped result,
  teaches the prerequisites with a worked example, and gives experts direct routes to
  the exact statements, assumptions, and evidence
- **Critical review:** located findings for the original’s author, with what was
  checked, how, and what remains open
- **Cited glossary and FAQ:** defining sentences with source locators, and answers to
  first-read and technical questions with visible statuses for open items
- **Crosswalks:** claim-to-evidence maps into source passages, code at a pinned commit,
  Lean declarations, data, or experiments
- **Local editions:** a tabbed web edition, Markdown, a linked PDF, and approved data
  downloads, all built from the same inputs with
  [KPress](https://github.com/jlevy/kpress)
- **Run records:** structured source, claim, citation, and edition records so a later
  run can revise the edition after a source or guidance change

You can also run one recipe at a time: a glossary straight from a paper, a technical
review with no rewrite, an FAQ, or editions from Markdown you already have.
[`SKILL.md`](skills/ultimate-explainer/SKILL.md) lists all the recipes.

## Install

The skill is one directory, [`skills/ultimate-explainer/`](skills/ultimate-explainer/),
with no runtime dependencies.
Copy it, as a unit, into your project’s skill location:

| Host | Project location |
| --- | --- |
| Codex | `.agents/skills/ultimate-explainer/` |
| Claude Code | `.claude/skills/ultimate-explainer/` |

From the root of the project where you want to use it, set `ref` to a release tag or an
exact commit and `dest` to the location for your host:

```bash
ref=v0.1.0
dest=.claude/skills/ultimate-explainer   # or .agents/skills/ultimate-explainer
stage=$(mktemp -d)
curl -fsSL "https://github.com/jlevy/ultimate-explainer/archive/$ref.tar.gz" | tar -xz -C "$stage"
test ! -e "$dest" && mkdir -p "$(dirname "$dest")" && cp -R "$stage"/*/skills/ultimate-explainer "$dest"
```

The `test ! -e` guard refuses to overwrite an existing install; see [Upgrade](#upgrade)
to replace one. Start a new agent session in the project and ask for the skill by name,
as in the examples below.

## Examples

A full local run:

> Use Ultimate Explainer on this paper.
> Assume I know general mathematics but none of this field’s terminology.
> Build the first-principles explainer and cited glossary, run the full adversarial
> review, and give me local HTML, Markdown, and PDF. Keep publication local.

A glossary only:

> Use Ultimate Explainer to build a cited glossary for `paper.pdf`. Define every term
> the main theorem depends on, with page locators, and don’t write an explainer.

A rerun after the source changes:

> Use Ultimate Explainer to revise the edition in `explainer/` for version 2 of the
> paper at `paper-v2.pdf`. The previous edition was built from v1. Reconcile every
> claim, citation, glossary entry, and FAQ answer against v2, rebuild only what changed,
> and keep the v1 edition until the new one passes its checks.

## Optional Tools by Recipe

Reading, writing, and review need only the bundle.
The agent prefers compatible tools already installed in your project and records the
versions it used.

| Recipe | Optional tools |
| --- | --- |
| Prepare Sources | A layout-aware PDF extractor; OCR for scanned pages |
| Read a Repository | Git and the project’s own toolchain, including Lean and Lake, run only in an isolated environment you authorize |
| Evidence and run records | [Softschema](https://github.com/jlevy/softschema) for structural validation |
| Edit and Evaluate | [Practical Prose](https://github.com/jlevy/practical-prose) guidance and `pprose` |
| Build Local Editions | [KPress](https://github.com/jlevy/kpress) 0.3.13 through the packaged `assets/editions/build.py` (run with `uv`), and Chromium for PDF and browser checks |
| Publish to GitHub Pages | Git and the GitHub CLI, with your authorization for the destination |

A missing tool limits only the recipe that needs it.
For example, without KPress the agent still writes the explainer and glossary and
reports that editions were not built.

## Installed Revision

Each release note lists a digest of the bundle’s files.
Compute the same digest for an installed copy:

```bash
(cd .claude/skills/ultimate-explainer && find . -type f | LC_ALL=C sort | xargs sha256sum) | sha256sum
```

A match identifies the release.
A mismatch means the copy is a different revision or has local changes.

## Upgrade

Keep local changes recoverable before replacing an install.
Stage the new revision as in [Install](#install), then move the old copy outside every
skill location, so the host does not load two skills with the same name:

```bash
backup=../ultimate-explainer-skill-backup-$(date +%Y%m%d)
mv "$dest" "$backup" && cp -R "$stage"/*/skills/ultimate-explainer "$dest"
```

If the old copy’s digest did not match its release, diff it against that release to
recover your edits, and carry them forward deliberately.

## Learn More

- [Design](docs/ultimate-explainer-skill-design.md): architecture, data flow, evidence
  contracts, rendering, and ownership boundaries
- [Acceptance matrix](docs/acceptance-matrix.md): the status of each v0.1.0 acceptance
  gate, with every clause assigned to automated tests or manual review
- [Manual review runbook](docs/manual-review-runbook.md): how a person judges the
  skill’s output on real material and signs off, in parallel with other work
- [Agent guide](AGENTS.md): build, test, and contribution rules for this repository
- Upstream projects: [Practical Prose](https://github.com/jlevy/practical-prose)
  (editorial guidelines and assessment), [KPress](https://github.com/jlevy/kpress)
  (rendering), [Softschema](https://github.com/jlevy/softschema) (record validation),
  and the [Agent Skills specification](https://agentskills.io/specification)

## License

Code is MIT licensed.
The skill instructions, design, and other prose are
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE) for
details. The installed bundle carries the same file.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
