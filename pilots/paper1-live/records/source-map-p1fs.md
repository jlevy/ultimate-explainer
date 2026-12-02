# Source Map: Fresh-Sign Slice of Paper 1

This map covers the three Lean declarations that Paper 1’s parity table row P1-N05 names
for the fresh one-use family, and the manuscript passages they correspond to.
It was written by source inspection for the ue-pilot run with record IDs `p1fs-*`. No
Lean code was built or run for this map.

## Snapshot

| Item | Value |
| --- | --- |
| Repository | [what-social-construct/homotopical-encrypt](https://github.com/what-social-construct/homotopical-encrypt) |
| Revision | `eac922d4b54a6375f53bac0bb1522dec5c4dbd09` (checked out detached; no local edits) |
| Requested toolchain | `leanprover/lean4:v4.35.0` ([`lean/lean-toolchain`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/lean-toolchain)) |
| Library | `lean_lib Protocol` with `srcDir := "."` ([`lean/lakefile.lean#L79-L80`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/lakefile.lean#L79-L80)), so module names are paths under `lean/` |
| Mathlib pin | `56a005855ea17e0b0958f73ec801ae140b0a1679` ([`lean/lake-manifest.json`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/lake-manifest.json)) |
| Module system | Each file starts with `module` and `@[expose] public section`; imports are `public import` |
| Name abbreviation | The paper writes `HE` for `HomotopicalEncryption` ([`appendices.tex#L10-L11`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/papers/paper1/sections/appendices.tex#L10-L11)) |
| Paper row | P1-N05, “Fresh one-use family” ([`appendices.tex#L89-L95`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/papers/paper1/sections/appendices.tex#L89-L95), PDF p. 30) |

Each fully qualified name below was resolved from the single `namespace` line of its
file. None of the three files opens a nested namespace before the declaration.
The anonymous `noncomputable section` blocks do not change names.

## Declarations

### `ciphertextDistribution_eq`

- Fully qualified name:
  `HomotopicalEncryption.Protocol.Transfer.PathSignature.NativeSignSampler.ciphertextDistribution_eq`
- Module: `Protocol.Transfer.PathSignature.NativeSignSampler`
- Namespace line:
  [`NativeSignSampler.lean#L44`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer/PathSignature/NativeSignSampler.lean#L44)
- Declaration:
  [`NativeSignSampler.lean#L383-L388`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer/PathSignature/NativeSignSampler.lean#L383-L388)

Exact statement (L383-L386, with the file’s `variable {rows cols : ℕ}` at L49):

```lean
theorem ciphertextDistribution_eq (A : Matrix (Fin rows) (Fin cols) ℤ) (d a : ℤ)
    (orthogonal : A.transpose * A = d • (1 : Matrix (Fin cols) (Fin cols) ℤ))
    (first second : Fin cols → Bool) :
    ciphertextDistribution A d a first = ciphertextDistribution A d a second :=
```

Binders and hypotheses: implicit dimensions `rows cols`; a public integer matrix `A`;
integers `d` (scale) and `a` (exact coordinate); one hypothesis, `AᵀA = d·I`; two
Boolean messages.
There is no `0 < d` hypothesis and no typeclass assumption beyond those
of `Matrix`.

Conclusion: the two probability mass functions on `List UInt8` are equal.
`ciphertextDistribution A d a message` (L366-L368) is the image of `uniformKey cols`
(L345-L350, the uniform law on `Fin cols → Bool`) under
`fun key => ciphertextBytes A d a key message`.

Proof steps read from the source: both sides are rewritten by
`ciphertextDistribution_eq_normal` (L370-L379), which factors the byte map through
`mask key message` and uses `uniformKey_mask` (L356-L363), the fact that masking by a
fixed message permutes the uniform key law.

Prose correspondence, both directions:

- Paper to Lean.
  [`03-coupled-encryption.tex#L587-L591`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/papers/paper1/sections/03-coupled-encryption.tex#L587-L591)
  says the full ciphertext bytes “and their deterministic digests” have the same law for
  every message. The bytes part matches this declaration.
  The digests part matches `digestDistribution_eq` (L404-L411), which P1-N05 does not
  name. The sentence at L591-L593 about products of laws for a fixed sequence of messages
  under independent keys has no counterpart identified in the three files.
- Lean to paper. The declaration needs only `AᵀA = d·I`. The paper’s profile also assumes
  `d > 0` (L463), which is needed for recovery, not for the law equality.
  The module docstring (L33-L39) excludes the key-dependent presentation, its hash,
  credentials, storage records, key reuse, and encryption-oracle security from the
  claimed view.

### `ciphertext_guess_probability`

- Fully qualified name:
  `HomotopicalEncryption.Protocol.Transfer.PathSignature.NativeSignPrivacy.ciphertext_guess_probability`
- Module: `Protocol.Transfer.PathSignature.NativeSignPrivacy`
- Namespace line:
  [`NativeSignPrivacy.lean#L39`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer/PathSignature/NativeSignPrivacy.lean#L39)
- Declaration:
  [`NativeSignPrivacy.lean#L105-L111`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer/PathSignature/NativeSignPrivacy.lean#L105-L111)

Exact statement (L105-L109, with `variable {rows cols : ℕ}` at L44):

```lean
theorem ciphertext_guess_probability (A : Matrix (Fin rows) (Fin cols) ℤ) (d a : ℤ)
    (orthogonal : A.transpose * A = d • (1 : Matrix (Fin cols) (Fin cols) ℤ))
    (decoder : List UInt8 → (Fin cols → Bool)) :
    (jointLaw A d a).toOuterMeasure {outcome | decoder outcome.2 = outcome.1} =
      (1 : ℝ≥0∞) / (2 : ℝ≥0∞) ^ cols := by
```

Binders and hypotheses: the same `A`, `d`, `a`, and orthogonality hypothesis, and a
deterministic decoder from ciphertext bytes to a Boolean message.
`jointLaw A d a` (L48-L51) samples a message from `uniformKey cols` (used here as the
uniform message law), then an independent key from `uniformKey cols`, and releases
`(message, ciphertextBytes A d a key message)`.

Conclusion: the probability that the decoder returns the sampled message is exactly
`1 / 2^cols`.

Proof steps read from the source: `jointLaw_eq_independent` (L60-L78) rewrites the joint
law as a uniform message independent of the ciphertext, using
`ciphertextDistribution_eq_normal`; `independent_guess_probability` (L82-L101) then
gives inverse-cardinality mass.

Prose correspondence, both directions:

- Paper to Lean.
  [`03-coupled-encryption.tex#L595-L597`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/papers/paper1/sections/03-coupled-encryption.tex#L595-L597)
  covers decoders given “only the ciphertext and independent randomness.”
  This declaration covers deterministic decoders only.
  The randomized case is `randomized_guess_probability` (L221-L229), which P1-N05 does
  not name. The extractor bound at L597-L600 corresponds to
  `ciphertext_partial_coeff_guess_probability` (L183), also not named.
- Lean to paper. The uniform message law is a hypothesis built into `jointLaw`; the
  module docstring (L23-L27) says the uniform-plaintext hypothesis belongs to this
  quantitative statement and not to the law equality.

### `uniformSeed_recovery`

- Fully qualified name:
  `HomotopicalEncryption.Protocol.Transfer.PathSignature.NativeRecovery.uniformSeed_recovery`
- Module: `Protocol.Transfer.PathSignature.NativeRecovery`
- Namespace line:
  [`NativeRecovery.lean#L27`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer/PathSignature/NativeRecovery.lean#L27)
- Declaration:
  [`NativeRecovery.lean#L217-L237`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer/PathSignature/NativeRecovery.lean#L217-L237)

Exact statement (L217-L222):

```lean
theorem uniformSeed_recovery (saltBytes : ℕ) :
    (NativeSampler.uniformSeed 1 1 (scalarProfile saltBytes)).toOuterMeasure
      {seed | let witness := NativeSampler.decodeSeed seed
        predictScalar (Storage.CoupledCiphertext.sampleBytes
          witness.target witness.z witness.a witness.u) = some (witness.z 0)} =
      (7 : ℝ≥0∞) / 9 := by
```

Binders and hypotheses: one natural number `saltBytes`, the credential-salt length.
`scalarProfile saltBytes` (L150) is the profile with coordinate bound 1.
`NativeSampler.uniformSeed 1 1 _` is the uniform law on the full one-by-one seed (source
and target matrices, message, exact and coexact openings, and salt).

Conclusion: the public predictor `predictScalar` (L46-L49), applied to the canonical
sample bytes, returns the message coefficient with probability exactly 7/9.
`scalarGuess` (L40-L43) is the paper’s rule: `sign x` if `x ≠ 0`, `sign y` if `x = 0`
and `|y| = 2`, else 0.

Proof steps read from the source: `predictScalar_decodeSeed` (L202-L213) reduces the
event to `CoreSuccess` on the core triple; `uniformSeed_core` (L185-L198) shows the seed
law pushes forward to the uniform core law; `uniformCore_recovery` (L134-L147) uses
`successfulCores_card : successfulCores.card = 21` (L84) and
`scalarCore_card : Fintype.card ScalarCore = 27` (L86), both proved `by decide`, which
the comment at L83 says is kernel reduction rather than `native_decide`.

Prose correspondence, both directions:

- Paper to Lean.
  [`03-coupled-encryption.tex#L444-L454`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/papers/paper1/sections/03-coupled-encryption.tex#L444-L454)
  states probability exactly 7/9, correctness on 21 of 27 triples, and validity for
  every salt length. These match.
  The paper’s extension “also with an independent nonce or fixed cryptographic tape
  appended” matches `coins_recovery` (L241-L250), which P1-N05 does not name.
  The known-zero operator exposure at L455-L457 matches `zeroMessage_sampleBytes` and
  `zeroMessage_recovers_scalar` (L261-L279).
- Lean to paper. The declaration fixes bound 1 and the one-by-one case.
  It is a statement about this predictor, not about the optimum over predictors.
  The optimum 21/27 stated in the explainer comes from the local replay, not from this
  declaration.

## Imports and Build Targets

`Protocol/Transfer.lean` publicly imports all three modules
([`L26`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer.lean#L26),
[`L27`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer.lean#L27),
[`L30`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/lean/Protocol/Transfer.lean#L30)).
The upstream workflow builds `Protocol.Transfer` explicitly
([`ci.yml#L21-L23`](https://github.com/what-social-construct/homotopical-encrypt/blob/eac922d4b54a6375f53bac0bb1522dec5c4dbd09/.github/workflows/ci.yml#L21-L23)).
These are module imports.
The proof dependencies listed above were read from proof text and were not extracted by
Lean.

## Check Records

| Check | Status | What it establishes |
| --- | --- | --- |
| Local Lean build of the three modules | Not run | No Lean toolchain in the pilot environment. |
| `#print axioms` for the three declarations | Not run | Same reason. Axiom use, including any transitive `sorryAx`, is unknown to this run. |
| Upstream CI run [46356695423](https://github.com/what-social-construct/homotopical-encrypt/actions/runs/46356695423) | Inspected, not rerun | Head SHA `eac922d4…`, conclusion `success`. The log of `lean` job 141642364171 shows `✔ Built` lines for `NativeSignSampler` (log line 1117), `NativeRecovery` (1129), and `NativeSignPrivacy` (1132), and contains no `#print axioms` output. All 16 `sorry` warnings in that log name `Palomar/PaperOne/Mechanism/Challenge.lean`. |
| Token search of the three files | Ran | No `sorry`, `axiom`, `opaque`, `implemented_by`, or `extern` token. `native_decide` appears only in the comment at NativeRecovery L83. `decide` appears at NativeSignSampler L55, L58, L71, L340, NativeSignPrivacy L145, L156 (as a Boolean function), and NativeRecovery L84, L86. A token search does not exclude transitive axioms. |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
