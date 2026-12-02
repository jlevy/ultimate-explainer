# Glossary Conversion Record (ue-pilot)

This records a one-way conversion of `explorations/homotopical-encryption/glossary.yaml`
(legacy contract `thinking.homotopical_encryption:Glossary/v1`, 93 terms) to
`work/glossary.yaml` (`ultimate_explainer:Glossary/v1`). It was generated from the
converter’s loss file by `tools/loss_report.py`. The converter is
`<pilot>/tools/convert_glossary.py` in the pilot workspace.

## Kept Without Change

Term IDs and order, labels (legacy `term`), definitions, details, groups, related terms,
and abbreviations are identical for all 93 terms.
Legacy `aliases`, which the legacy builder displays in the bold parenthetical, became
`synonyms`, which Glossary/v1 also displays.
Glossary/v1 `aliases` are hidden search aliases, so none were written.
Legacy `see_in_paper` became `first_use` for 14 terms.
All 49 distinct glossary anchors linked from the Paper 1 explainer, and the 14 linked
from the Paper 2 explainer, remain term IDs.

## Lost Fields

| Field | Entries | What is lost |
| --- | --- | --- |
| `glossary.checked_on` | 1 | The legacy last-check date `2026-12-01`; Glossary/v1 has no date field. |
| `scope` | 93 | 52 `standard` and 41 `paper-specific`; the legacy builder prints *Paper usage* for paper-specific terms. |
| `see_in_paper2` | 13 | Links to sections of the Paper 2 explainer; `first_use` holds one locator and is used for Paper 1. |
| `defined_terms` | 6 | The list of terms a joint entry defines; these entries now carry a temporary `exception`. |
| source `label` | 31 | The short display label of each legacy source (for example `Paper 1`, `Shannon`); sources moved to `work/sources.yaml`, where the label is folded into `title`. |

### Terms With `see_in_paper2`

- `checked-transfer`:
  `homotopical-encryption-paper2-explainer.md#why-a-fresh-packet-still-cannot-spend-resource-0`
- `common-reference-string`:
  `homotopical-encryption-paper2-explainer.md#a-forgery-bound-for-the-raw-matrix-hash`
- `content-addressed-record`:
  `homotopical-encryption-paper2-explainer.md#what-the-recipient-needs-after-a-restart`
- `exact-artifact`:
  `homotopical-encryption-paper2-explainer.md#one-exact-component-three-ciphertexts`
- `modular-cochain-distance`:
  `homotopical-encryption-paper2-explainer.md#the-optional-paper-3-challenge`
- `original-observation-certificate`:
  `homotopical-encryption-paper2-explainer.md#two-slots-give-the-owner-something-precise-to-sign`
- `predecessor-gate`:
  `homotopical-encryption-paper2-explainer.md#what-the-proof-verifier-checks`
- `proof-subject`:
  `homotopical-encryption-paper2-explainer.md#what-the-proof-verifier-checks`
- `release-simulation`:
  `homotopical-encryption-paper2-explainer.md#can-an-observer-recover-the-whole-message`
- `scalar-fold`:
  `homotopical-encryption-paper2-explainer.md#the-optional-paper-3-challenge`
- `scoped-delivery-token`:
  `homotopical-encryption-paper2-explainer.md#which-bytes-the-recipient-can-read`
- `signed-intent`:
  `homotopical-encryption-paper2-explainer.md#what-the-owner-authorizes`
- `two-slot-manifest`:
  `homotopical-encryption-paper2-explainer.md#two-slots-give-the-owner-something-precise-to-sign`

### Joint Entries Given Temporary Exceptions

- `kernel-and-image`: defines **kernel**, **image**
- `exact-and-coexact`: defines **exact**, **coexact**
- `lossiness-and-kernel-ambiguity`: defines **lossiness**, **kernel ambiguity**
- `commitment-binding-and-hiding`: defines **commitment binding**, **hiding**
- `residual-and-closest-point-gap`: defines **residual**, **closest-point gap**
- `worst-case-and-average-case`: defines **worst-case**, **average-case**

Without the exception, `records.py check` reports one error per entry, for example
`bold exactly **Kernel and Image** in the defining sentence (found **kernel**, **image**)`.
A recorded exception switches off every style check for the entry, including the check
that keeps bold out of `detail`.

## Sources

Three legacy sources are the same documents as slice sources and map to them:
`construction` to `p1fs-src-tex-coupled`, `appendix` to `p1fs-src-tex-appendices`, and
`shannon` to `p1fs-src-shannon-virginia`.

The other 28 became `p1fs-gsrc-*` entries with `reading_status: cited-only`. This run
did not open them, so their citations are carried over, not rechecked.

## Locators Upgraded for the Six Slice Terms

| Term | Legacy citation | New locators |
| --- | --- | --- |
| `chordal-distance` | `construction`: Proposition 3.9 | `construction` L538-L559 (Proposition 3.9 and proof) |
| `fresh-sign-profile` | `construction`: §3.7 | `construction` L462-L474 (§3.7 parameters and key generation) |
| `sign-mask` | `construction`: §3.7 and Equation (3) | `construction` L478-L487 (§3.7 encryption: the mask and the normal form); `construction` L502-L506 (Equation (3)) |
| `one-time-pad` | `shannon`: §10 | `shannon` §10 Perfect Secrecy, PDF pp. 24-27 |
| `one-time-pad` | `construction`: §§3.7–3.8 | `construction` L584-L593 (§3.8 one-time pad paragraph) |
| `ciphertext-fiber` | `cvp`: Propositions 4.10 and 4.12 | `cvp` L440-L446 (Proposition 4.10); `cvp` L501-L512 (Proposition 4.12) |
| `perfect-secrecy` | `shannon`: §10 | `shannon` §10 Perfect Secrecy, PDF pp. 24-25 |
| `perfect-secrecy` | `construction`: §§3.7–3.8 | `construction` L587-L591 (§3.8 equal laws and perfect secrecy) |
| `perfect-secrecy` | `oracle`: Theorem 3.13 | `oracle` L41-L55 (Theorem 3.13) |

Each new TeX range and Shannon page range was printed from the pinned or fetched source
in transcripts p3-targets.txt and p4-locators.txt.
The recipe’s heading-hidden reading of each definition by a fresh reviewer was not run.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
