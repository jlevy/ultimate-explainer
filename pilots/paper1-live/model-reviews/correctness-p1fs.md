# Correctness Review: “The Fresh-Sign Family Is a One-Time Pad”

## Scope and Method

- **Under review:** `thinking/explorations/homotopical-encryption/homotopical-encryption-paper1-explainer.md`,
  lines 490-559, plus its footnotes `cite-box`, `cite-box-optimum`, `cite-sign`,
  `cite-public-opening`, `cite-sign-2` and `cite-reuse` (L1115-L1136).
  Below, “explainer Lnnn” means a line of that file.
- **Primary sources:** upstream checkout `<pilot>/upstream` at
  `eac922d4b54a6375f53bac0bb1522dec5c4dbd09`, confirmed with `git log -1`.
  - TeX: `papers/paper1/sections/03-coupled-encryption.tex` L404-L659,
    `appendices.tex` L89-L95, `main.tex` L27-L29, `01-introduction.tex` L45-L47.
    The PDF is `papers/paper1/main.pdf`, pp. 14-17, read with `pdftotext`.
  - Lean: `lean/Protocol/Transfer/PathSignature/NativeSignSampler.lean`,
    `NativeSignPrivacy.lean` and `NativeRecovery.lean`, all read in full.
    I also read the definitions they depend on in `NativeSampler.lean` (L38-L90, L159)
    and `HCP/AxisSignedSampler.lean` (L32).
- **Method: source inspection; Lean not built.** There is no Lean toolchain here.
  Axiom use, including any transitive `sorry`, is unknown to this review.
  I read the three P1-N05 statements, their binders, the definitions they unfold, and
  the structure of their proofs. I did not rely on `work/source-map-p1fs.md`; I checked
  it against the files, and its line numbers and statements are accurate.
- **What I executed:**
  - Three enumeration scripts of my own, written from scratch, in
    `<scratch>/review-correctness/`. They are described under Enumeration Results.
  - A rerun of the writer’s replay, `figures/data/replay-paper1-checks.py`, with `python3 -I`.
  - The writer’s `work/checks/check_scalar_predictor.py`.
  - `pdftotext` page checks of the paper and of the local Shannon copy.
- **Independence:** I did not open these files:
  - `critical-review.md` or `paper2-critical-review.md`;
  - any `work/citation-checks*` file;
  - `figures/data/claim-audit.yaml`;
  - any other file in `evidence/reviews/`, including `newcomer-p1fs.md`, which is present.

  I did read `work/claims.yaml`, `work/source-map-p1fs.md`, `work/sources.yaml`
  (Shannon record only), and three glossary entries. I also grepped `lean-crosswalk.html`
  for declaration names.
- **Reviewer:** an expert-perspective model review by Claude Opus 5.5 in a fresh
  sub-agent context. I am not a human expert. Points that warrant a qualified human are
  flagged in the closing section.

## Summary Verdict

Every equation, number and worked value in L490-L559 checks out against the TeX, the Lean
statements, and my own exhaustive enumeration:

- the normal form $b=(a,0,(d+1)A\tau)$;
- the inversion $\tau=A^{\mathsf T}y/(d(d+1))$;
- the XOR reading;
- the Figure 1 values;
- 21 of 27;
- the posterior $2/3$, $1/3$ at $(1,1)$;
- the optimum $21/27$;
- equal laws for every message;
- $2^{-n}$.

I found **no incorrect statement**. The defects are about scope:

- **No “ciphertext-only” qualifier.** The one-time-pad and perfect-secrecy statements
  omit it (C1).
- **Key reuse is never explained.** The section says “fresh” but never says what happens
  when a key is reused (C2).
- **The $2^{-n}$ sentence is weaker than the source.** It is also not scoped to what the
  decoder sees (C3).
- **The scalar “exact optimum” has no stated observer.** It also leaves unsaid that the
  paper’s printed rule already attains it (C4).
- **Expert routes are weak.** The section and its footnotes give no route to the three
  Lean declarations the paper itself names (C5). Several footnotes support less than the
  sentence they sit on (C6, C8).

## Findings

The findings are ranked by consequence.

### C1. Overbroad (missing condition): the one-time-pad claim drops “ciphertext-only”

- **Locator:** explainer L490 (heading) and L552-L555.
- **As written:**
  - Heading: “The Fresh-Sign Family Is a One-Time Pad.”
  - L552-L555: “…so observing the bytes leaves *any* message prior unchanged if the
    message is independent of the key. This is Shannon’s perfect secrecy for a one-time
    pad…”
- **What the source says:**
  - TeX L586-L591: “The ciphertext-only mechanism is therefore a one-time pad in a
    reversible Hodge encoding. … This gives perfect ciphertext-only secrecy for any message
    distribution independent of the fresh key.”
  - TeX L640-L645: “A published raw operator digest \(H(\operatorname{enc}(C_k))\) permits
    testing both candidates with two hash queries. The true plaintext passes…”
  - Lean `NativeSignSampler.lean` L33-L37 (module docstring): “This is a ciphertext-only,
    one-use calculation. The key-dependent presentation, its public snapshot/hash,
    credentials, storage records, signing transcripts, key reuse and encryption-oracle
    security are not included in the claimed view.”
  - Lean `NativeSignPrivacy.lean` L29-L32 says the same for the guessing theorem.
  - The theorem’s object is `ciphertextDistribution` (L366-L368): the image of
    `uniformKey` under `ciphertextBytes` alone.
  - The paper’s versioned instance adds three 32-byte names (TeX L492-L493). The theorem
    does not cover them.
- **Evidence I ran:** `enum_conditions.py` case 6. With the operative presentation $C_k$
  public (a stand-in for any digest of $C_k$ that can be tested against the $2^n$
  candidates), the best whole-message guess for $A=H_2$ is 1, not $1/4$.
- **Consequence:** “observing the bytes” does scope the sentence. But the heading and
  “This is Shannon’s perfect secrecy” read as a property of the scheme’s public output.
  The paper and Lean both limit it to the ciphertext alone. The commitment section
  (explainer L703ff) handles the larger view, but nothing here points to it.
- **Smallest correct rewording:**
  - Heading: “The Fresh-Sign Ciphertext Is a One-Time Pad.”
  - L552-L555: “…so observing only the ciphertext bytes leaves *any* message prior
    unchanged if the message is independent of the key. This is Shannon’s perfect secrecy
    for a one-time pad, in the paper’s ciphertext-only view. A published digest of $C_k$
    is outside that view (see [What Changes When a Commitment Is Public]).”

### C2. Imprecise (condition implicit, consequence omitted): one use per key

- **Locator:** explainer L512, L554-L559.
- **As written:**
  - L512: “Sender and receiver share a fresh vector $k$…”
  - L554-L555: “…costs one fresh shared secret bit per payload bit.”
  - L558-L559: “The manuscript assumes the sender and receiver already share the fresh
    signs.”
  - The section never says the key is used for one message, or what reuse does. The
    footnote is labeled `cite-reuse` and points to §3.8, yet no sentence it supports
    mentions reuse. A grep of the whole explainer for “reuse” matches only footnote
    labels. The generic Background line L99, “The key must be shared and used once,” is
    the only statement of the condition.
- **What the source says:**
  - TeX L468-L469: “Sample \(n\) independent uniform secret signs \(k\) for one
    encryption.”
  - TeX L579: “The probability laws below use fresh keys.”
  - Proposition 3.9, TeX L610-L619: “The ciphertexts determine
    \(\tau_1\odot\tau_2=s_1\odot s_2\), which gives the bitwise XOR … One known message
    recovers that key and every other message encrypted under it in the same profile.”
  - The paper puts this right next to its own one-time-pad sentence. Intro,
    `01-introduction.tex` L45-L47: “Sampling a fresh uniform key gives a one-time pad in
    sign coordinates. Reusing the key reveals the bitwise XOR of two plaintexts, and one
    known plaintext with its ciphertext determines the key.”
  - Lean: the docstring above excludes key reuse from the claimed view.
- **Evidence I ran:** `enum_conditions.py` case 2. For $A=H_2$, all 64 triples
  $(k,s_1,s_2)$ give $\tau_1\odot\tau_2=s_1\odot s_2$. Each pair of ciphertexts has
  exactly $4=2^n$ compatible ordered message pairs, as Prop 3.9 states.
- **Smallest correct rewording:** add after L555: “Each key must be used for one message.
  Two ciphertexts under the same $k$ reveal $s_1\odot s_2$, the XOR of the messages, and
  one known message reveals $k$ and every other message sent under it (Proposition
  3.9).” Cite TeX L610-L631.

### C3. Imprecise: the $2^{-n}$ sentence is weaker than the source and omits the decoder’s view

- **Locator:** explainer L556-L557.
- **As written:** “Under the paper’s uniform message prior the best whole-message guess
  succeeds with probability $2^{-n}$.”
- **What the source says:**
  - TeX L595-L597: “For a uniform message, every total decoder into the \(n\)-bit message
    space, given only the ciphertext and independent randomness, succeeds with
    probability exactly \(2^{-n}\).”
  - Lean, deterministic decoders: `NativeSignPrivacy.ciphertext_guess_probability`
    (L105-L109). It takes `decoder : List UInt8 → (Fin cols → Bool)` and concludes
    `(jointLaw A d a).toOuterMeasure {outcome | decoder outcome.2 = outcome.1} = 1 / 2 ^ cols`.
    `jointLaw` (L48-L51) draws the message from `uniformKey cols` and an independent key
    from `uniformKey cols`. This theorem is the one P1-N05 names (`appendices.tex` L94).
  - Lean, randomized decoders: `randomized_guess_probability` (L221-L227) takes
    `decoder : List UInt8 → Tape → (Fin cols → Bool)`, with the tape drawn from a fixed
    PMF independent of message and key (`randomizedJointLaw`, L195-L199). P1-N05 does not
    name it.
  - Integer-coefficient extractors: `ciphertext_partial_coeff_guess_probability`
    (L183-L189) gives an upper bound ≤ $2^{-n}$ and needs `0 < d`. It matches TeX
    L597-L600.
  - Hypotheses: only $A^{\mathsf T}A=d\cdot I$. None of the equalities needs $d>0$.
    Message-dependent auxiliary input is excluded (L29-L31).
- **Evidence I ran:** `enum_freshsign.py`, 7 matrices × 2 values of $a$.
  - With $n\le2$, every deterministic decoder gives exactly $2^{-n}$: all 4 for $n=1$,
    all 256 for $n=2$.
  - With $n=3,4$, 300 random decoders also give exactly $2^{-n}$.
  - Weighted mixtures of decoders, which model randomized decoders, give exactly
    $2^{-n}$.
- **Consequence:** “best” is true but hides the stronger fact that no decoder does better
  or worse. It also omits the observer’s view: the ciphertext alone, plus independent
  coins.
- **Smallest correct rewording:** “If the message is also uniform, every decoder that
  sees only the ciphertext bytes, with or without independent random coins, recovers the
  whole message with probability exactly $2^{-n}$.”

### C4. Imprecise: the observer for the scalar “exact optimum” is unstated, and so is the link to the paper’s rule

- **Locator:** explainer L495-L496 and L506-L507.
- **As written:**
  - L495-L496: “…a predictor given the ciphertext recovers $z$ on 21 of the 27 equally
    likely triples $(B,z,u)$.”
  - L506-L507: “Choosing the most frequent message separately at each observation gives
    the exact optimum $21/27$ in this example.”
- **What the source says:**
  - TeX L446-L452 gives one printed predictor, its success probability “exactly 7/9”, and
    “correct on 21 of the 27 equally likely triples”. The paper makes **no optimality
    claim**.
  - Lean `NativeRecovery.successfulCores_card` (L84, `= 21`) is the triple count, by
    `decide`. `scalarCore_card` (L86, `= 27`) is the denominator.
  - `uniformSeed_recovery` (L217-L222) proves 7/9 under the full uniform seed law, for
    every `saltBytes`, for the printed rule `scalarGuess` (L40-L43) applied to parsed
    canonical bytes.
  - The module docstring (L18-L20) calls it “a counterexample to a small recovery bound
    claimed uniformly over all allowed profiles. It is not an attack theorem for every
    growing-dimensional family.”
- **Evidence I ran:** `enum_scalar.py`.
  - The paper’s rule is correct on 21 of 27. Its six failures are
    $(B,z,u)=(-1,-1,1),(-1,0,-1),(-1,0,1),(-1,1,-1),(1,0,-1),(1,0,1)$.
  - The maximum-a-posteriori optimum over $(x,y)$ is 21 of 27: 13 observations, 6 of
    them ambiguous, with ties at $(0,\pm2)$.
  - The paper’s rule picks a most frequent value in **every** one of the 13 observations,
    so the printed rule is itself optimal.
  - Adding the independent $a$ or source matrix $S$ to the view leaves the optimum at
    $63/81=7/9$.
  - If $B$ is also observed, the optimum is $27/27$, since $z=(x+By)/(1+B^2)$.
  - The prior-only baseline is $1/3$.
- **Consequence:** “exact optimum” is true only for predictors that see the ciphertext
  alone. Its evidence is a local computation, not the paper. Neither point is stated.
  The two sentences also leave the reader unsure whether the paper’s 21 and the optimum’s
  21 are the same predictor. They are, but only my enumeration shows it.
- **Smallest correct rewording:** L506-L507: “Among predictors that see only the
  ciphertext, choosing the most frequent message at each observed pair is optimal and is
  right on 21 of 27. The paper’s rule makes such a choice at every pair, so its 7/9 is
  the best possible from the ciphertext alone.” The prior-only baseline of $1/3$ could
  follow.

### C5. Citation issue: the section gives no route to the Lean statements the paper names for this result

- **Locator:** the footnotes of L490-L559, and the explainer’s crosswalk table at
  L1030-L1040.
- **As written:**
  - Every footnote in the section cites TeX, Shannon, or `critical-review.md`.
  - The explainer’s own crosswalk row for the guessing rates (L1038) links
    `CoupledRecoverySeparation`, `FiniteRecovery/Native` and
    `NativeCommittedRandomOracle`. None of these holds the P1-N05 declarations, and no
    `[...-lean]` reference in the explainer (L1255-L1258) points at
    `NativeSignSampler`, `NativeSignPrivacy` or `NativeRecovery`.
  - Only the separate `lean-crosswalk.html` (L254-L256) lists them.
- **What the source says:** `appendices.tex` L89-L95, row P1-N05 “Fresh one-use family”,
  maps this result to `NativeSignSampler.ciphertextDistribution_eq`,
  `NativeSignPrivacy.ciphertext_guess_probability` and
  `NativeRecovery.uniformSeed_recovery`.
- **Consequence:** the recipe requires that “an expert can reach the exact statement and
  its evidence directly.” From this section the expert cannot. The section also cannot
  say what each theorem does and does not establish:
  - The law theorem (L383-L386) is exactly Shannon’s Theorem 6 condition, “$P_M(E)=P(E)$
    for every $M$”, for a uniform key. It assumes only $A^{\mathsf T}A=d\cdot I$, with no
    $d>0$ and no prior.
  - The posterior-equals-prior statement at L552-L553 follows by Bayes. It is not a Lean
    statement.
  - The deterministic and randomized decoder cases are separate theorems (see C3).
- **Smallest correct fix:** add one footnote at L553 or L557:
  > Lean statements, read but not built here:
  > `NativeSignSampler.ciphertextDistribution_eq` (NativeSignSampler.lean L383-L388)
  > proves equal byte laws for every pair of messages under a uniform key, assuming only
  > $A^{\mathsf T}A=d\cdot I$.
  > `NativeSignPrivacy.ciphertext_guess_probability` (L105-L111) gives exactly $2^{-n}$
  > for deterministic decoders under a uniform message.
  > `randomized_guess_probability` (L221-L229) covers decoders with an independent random
  > tape.
  > `NativeRecovery.uniformSeed_recovery` (L217-L237) gives the scalar 7/9 for every salt
  > length.
  > The step from equal laws to an unchanged prior is Shannon’s Theorem 6, not a Lean
  > statement.

  Also add the three modules to the crosswalk row at L1038.

### C6. Citation issue: `cite-box-optimum` points to a review document, not to the computation

- **Locator:** explainer L507 → `[^cite-box-optimum]` (L1131-L1134).
- **As written:** the footnote links TeX L435-L454 as “scalar sampler and predictor”. It
  says “The optimum follows by counting each target at each observation and choosing a
  most frequent target,” and links `critical-review.md#exact-arithmetic-replay`.
- **What the source says:** TeX L435-L454 defines the sampler and the printed predictor
  and gives 7/9 and 21 of 27. It does not state optimality (see C4). I did not open the
  linked review, under the independence rule.
- **What the computation is:** `figures/data/replay-paper1-checks.py` L17-L33
  (`scalar_box`) computes the optimum and asserts `(13, 6, 21)`. Its JSON field is
  `$.scalar_box.optimal_correct_guesses = 21`. It does **not** evaluate the paper’s
  printed rule. That count comes from `work/checks/check_scalar_predictor.py` and from
  Lean `successfulCores_card`.
- **Smallest correct fix:**
  > The paper reports this predictor (L444-L454) but does not claim it is optimal. The
  > optimum is a local exact computation:
  > `python3 -I figures/data/replay-paper1-checks.py`, field
  > `scalar_box.optimal_correct_guesses` = 21 of 27.

### C7. Imprecise (meaning risk): “even though the recipient removes the opening by projection”

- **Locator:** explainer L542-L543.
- **As written:** “The hidden information is which message goes with that mask, even
  though the recipient removes the opening by projection.”
- **What the source says:**
  - TeX L584-L587: “The fresh-sign ciphertext discloses \(a\), \(u=y/(d+1)\) and the mask
    \(\tau\) … The ciphertext-only mechanism is therefore a one-time pad in a reversible
    Hodge encoding.”
  - TeX L602-L605: “Every sign key \(\ell\) decrypts a given valid ciphertext to the
    unique message \(\ell\odot\tau\). … There are exactly \(2^n\) compatible key--message
    pairs.”
- **Evidence I ran:** `enum_freshsign.py`. For every matrix tested, each ciphertext has
  exactly $2^n$ compatible (key, message) pairs, with distinct messages and identical
  $a$ and $u$.
- **Consequence:** “even though” suggests a contrast. A reader may infer that the Hodge
  projection, or a hidden opening, adds secrecy here. In this profile all secrecy comes
  from the key, and the opening the projection removes is public.
- **Smallest correct rewording:** “All of the secrecy is in the key. The ciphertext fixes
  the mask, and only the key says which of the $2^n$ messages goes with it. The opening
  that projection removes is public here, so projection adds no secrecy.”

### C8. Citation issue (minor): support sits in a different footnote or range than the sentence

- **XOR reading.** Explainer L514-L515 → `[^cite-sign]` (TeX L459-L580).
  - §3.7 defines $\tau=k\odot s$ (L478-L479) but never reads $\tau$ as XOR. The XOR
    convention appears only in Prop 3.9, TeX L615-L616, for $\tau_1\odot\tau_2$.
  - The explainer’s statement is correct. I checked it for every $(k,s)$ in all 14 runs
    of `enum_freshsign.py`.
  - Fix: mark it as the explainer’s derivation, or add TeX L615-L616 for the convention.
- **Shared key.** Explainer L558-L559, “The manuscript assumes the sender and receiver
  already share the fresh signs,” → `[^cite-reuse]` (§3.8 and Shannon).
  - The supporting passage is §3.7, TeX L471-L473: “sender and recipient use the same
    sign key. Setup for distributing it lies outside the mechanism.”
  - Fix: add L471-L473 to that footnote.
- **Shannon link.** The link in `[^cite-reuse]` has no locator.
  - I checked the local copy (`thinking/attic/he/sources/shannon/shannon1949-virginia.pdf`,
    sha256 `2b9fee6a…`, which matches `work/sources.yaml`). The definition of perfect
    secrecy is on PDF p. 24, Theorem 6 is on p. 25, and “This type of perfect secrecy is
    realized by the Vernam system” is on p. 27.
  - Fix: add “§10, Theorem 6 (PDF pp. 24-27)”.
- **Public-opening range.** `[^cite-public-opening]` starts at TeX L580, a blank line
  before the §3.8 heading at L581. The supporting text is L584-L586 and L602-L605.
  Harmless; tighten to L584-L605.
- **Per-bit cost.** The cost claim at L554-L555 is also directly supported by the
  paper’s abstract, `main.tex` L27-L29: “a one-time pad with one fresh shared key bit per
  payload bit”. It is a better locator than §3.8.

## Answers to the Four Questions in the Brief

1. **Are the one-time-pad conditions stated as the sources require them?** Mostly yes.
   Comparing the explainer with TeX L462-L473 and L584-L593 and with Lean L383-L386 and
   L48-L51:

   | Condition | Explainer | Paper / Lean |
   | --- | --- | --- |
   | $A^{\mathsf T}A=dI$ | L509-L510, with $d>0$ | TeX L463-L464. Lean needs only `A.transpose * A = d • 1`; $d>0$ is used for recovery, not for law equality. My case 5: $A=0$, $d=0$ satisfies the hypothesis and gives equal laws, with one ciphertext and no recovery. |
   | Fixed public $a$ | L510 | Lean `a` is a parameter. My case 3: a message-dependent $a$ breaks law equality. |
   | Key uniform over $\{\pm1\}^n$, independent coordinates | L512 | TeX L468; Lean `uniformKey` L345-L350. My case 1: bits with $P(+1)=3/4$ break equality, and the best guess rises from $1/4$ to $9/16$. |
   | Message independent of key | L553 | TeX L591; Lean: message fixed, or drawn independently in `jointLaw`. |
   | Orthogonality is load-bearing | stated | My case 4: $A=\begin{pmatrix}1&1\\0&1\end{pmatrix}$ breaks equality. |
   | Fresh key, one use | “fresh” only | See C2. |
   | Ciphertext-only view | “observing the bytes” only | See C1. |

2. **What do 7/9 and 21 of 27 count?**
   - **21 of 27** counts triples $(B,z,u)\in\{-1,0,1\}^3$ on which the paper’s
     **printed** predictor returns $z$. This is Lean `successfulCores_card`.
   - **7/9** is that predictor’s success probability under the full uniform seed law
     (S, B, z, a, u and salt), for every salt length. This is Lean `uniformSeed_recovery`.
   - The explainer’s L496 states the printed predictor’s count correctly.
   - The explainer’s L507 states the maximum-a-posteriori optimum, which is also 21 of 27.
   - I verified that the printed rule is a maximum-a-posteriori rule in all 13
     observations, so the two coincide. The explainer does not say this (C4).
3. **$2^{-n}$ under what prior, and which theorem covers which decoders?**
   - The prior is uniform over messages, independent of the uniform key. The explainer
     states this at L556.
   - Deterministic decoders: `ciphertext_guess_probability` (NativeSignPrivacy L105).
   - Decoders with an independent random tape: `randomized_guess_probability` (L221).
   - Integer extractors: `ciphertext_partial_coeff_guess_probability` (L183) and
     `randomized_partial_coeff_guess_probability` (L234). These are upper bounds and need
     $d>0$.
   - The explainer does not distinguish these cases and cites none of them (C3, C5).
   - The biased-prior sentence at L557-L558 is correct; it is a derived statement. My
     enumeration gives a best guess equal to the prior’s largest mass for each of the 7
     matrices.
4. **Claim statuses:** see the table below.

## Claim Register Check (`work/claims.yaml`, 11 claims)

| Claim ID | Status as written | Verdict |
| --- | --- | --- |
| p1fs-claim-sign-law-equal | source-reported, rung observation | **Agree.** The statement, scope and exclusions match TeX L587-L591 and Lean L383-L386 and the L33-L39 docstring. PDF p. 16 is correct. Two nits. The scope lists $A^{\mathsf T}A=dI$; it could add that Lean needs no $d>0$. My `enum_freshsign.py` reproduces the claim at the integer-tuple level for 7 matrices with $n\le4$, but not at the byte level, so the status may stay source-reported. |
| p1fs-claim-mask-uniform-bounded | reproduced, attributed to explainer | **Agree.** The replay asserts it (L58-L61). The JSON gives `distinct_masks` = `targets_per_mask` = $2^n$ for $n=1..4$, and the pair count totals 340. The limit (mask level only) is honest. |
| p1fs-claim-key-shared-per-bit | source-reported | **Agree.** TeX L468-L469 and L471-L473 match, and PDF p. 15 holds both. `main.tex` L27-L29 also supports the per-bit wording. |
| p1fs-claim-otp-reading | evidence_status source-reported; rung interpretation | **Agree, with nits.** The paper says “one-time pad” and “perfect ciphertext-only secrecy” (TeX L586-L591). The Shannon identification is the explainer’s; the paper never cites Shannon (grep of `papers/paper1`), so the interpretation rung is right. The per-bit cost is also in `main.tex` L28. Shannon pp. 24-27 are verified on the local copy, although `sources.yaml` records only pp. 24-25. The record’s scope, “ciphertext-only, one use”, is more careful than the explainer text (C1, C2). |
| p1fs-claim-guess-2-n | source-reported | **Agree.** The statement matches TeX L595-L597. The note that the Lean theorem is deterministic-only and that the randomized theorem is L221-L229 is accurate. The explainer text is weaker than this record (C3). |
| p1fs-claim-biased-prior-guess | derived, rung implication | **Agree.** The warrant is correct. My enumeration confirms it for 7 matrices. Could add “success probability equals the prior’s largest mass.” |
| p1fs-claim-scalar-7-9 | reproduced | **Agree, with a nit.** “Reproduced” applies to the 21-of-27 triple count (pilot check; my own `enum_scalar.py`). The 7/9 under the full seed law, every salt length, and the appended tape are source-reported (Lean L217-L250); the limits say so. Better to label it “reproduced (triple count); source-reported (full-seed law)”. PDF note is correct: the §3.6 heading is on p. 14 and the 7/9 sentence on p. 15. |
| p1fs-claim-scalar-optimum-21 | reproduced, attributed to explainer | **Agree.** I reproduced 21 independently, including with $a$ and $S$ added to the view. The scope, functions of $(x,y)$, is correct and honest; the explainer text drops it (C4). I did not assess its `critical-review` evidence item (independence rule); the replay alone supports the claim. Could add that the paper’s printed rule attains the optimum. |
| p1fs-claim-scalar-posterior-1-1 | reproduced | **Agree.** The compatible triples are $(B,z,u)=(-1,0,1),(0,1,1),(1,1,0)$, giving a posterior of $\{1:2/3,\,0:1/3\}$ under uniform triples. |
| p1fs-claim-public-openings | source-reported | **Agree.** TeX L584-L586 is quoted accurately. The bytes→$\tau$ direction needs $d>0$, which holds in the profile. The explainer’s extra “same for every compatible key” (L541) has no record. It is derived, and I verified it. |
| p1fs-claim-fresh-target-opening | source-reported | **Agree.** TeX L647-L656 matches. The explainer’s “a transport that keeps $u$ fixed … leav[es] this special profile” (L546-L547) has no record. It is derived and correct: the information block becomes $d\,s\odot(\mathbf 1-k\odot k')$, nonzero exactly where $k'\ne k$. For Figure 1, $k=+1\to k'=-1$ gives $(0,2,0)$. |

**Coverage gap in the register.** These statements in L490-L559 have no atomic claim record:

- the normal form $b=(a,0,(d+1)A\tau)$ and the inversion $\tau=A^{\mathsf T}y/(d(d+1))$,
  source-reported at TeX L483-L506;
- the XOR reading at L514-L515, which is derived;
- the Figure 1 values at L545-L546, which are derived;
- the checked decoder at L538-L539, which is Prop 3.8 at TeX L507-L519;
- the two derived statements noted in the table rows above.

All of them are correct by my checks.

## Enumeration Results

All scripts are mine, use exact `fractions` arithmetic, and run under `python3 -I`
(Python 3.13.18). They model the ciphertext as the integer tuple $(a,x,y)$ and do not
implement the byte codec, salts or hashes.

```text
$ python3 -I <scratch>/review-correctness/enum_scalar.py        # exit 0
paper predictor correct: 21 of 27 = 7/9
paper predictor failures: [(-1,-1,1,(0,2)), (-1,0,-1,(-1,-1)), (-1,0,1,(1,1)),
                           (-1,1,-1,(0,-2)), (1,0,-1,(1,-1)), (1,0,1,(-1,1))]
MAP optimum over (x,y): 21 of 27 | fibers: 13 | ambiguous fibers: 6 | tied fibers: [(0,2),(0,-2)]
fibers where paper rule is not a most-frequent choice: []
posterior at (1,1): {0: 1/3, 1: 2/3}  compatible triples: [(-1,0,1),(0,1,1),(1,1,0)]
MAP optimum over (a,x,y): 63 of 81 = 7/9
MAP optimum over (S,x,y): 63 of 81 = 7/9
MAP optimum over (B,x,y): 27 of 27
prior-only best guess: 1/3
known-zero B = -x/y holds on all 6 triples with z=0, u!=0
```

`enum_freshsign.py` (exit 0) computes $x=z-C_k^{\mathsf T}u$ and $y=C_kz+u$ from
$z=ds$, $u=C_ks$, $C_k=A\operatorname{diag}(k)$, not from the normal form. It covers these
matrices: $I_1$, $I_3$, $H_2$, $H_4$, the tall $3\times2$ matrix
$\begin{pmatrix}1&1\\1&-1\\0&0\end{pmatrix}$ with $d=2$,
$\begin{pmatrix}2&1\\1&-2\end{pmatrix}$ with $d=5$, and $\begin{pmatrix}1\\1\end{pmatrix}$
with $d=2$. Each runs with $a\in\{0,3\}$. For all 14 runs it asserts and prints the
following:

- The normal form $(a,0,(d+1)A\tau)$ holds.
- $\tau=A^{\mathsf T}y/(d(d+1))$ and $s=k\odot\tau$.
- The XOR reading holds coordinatewise.
- The ciphertext law is identical for all $2^n$ messages.
- There are $2^n$ distinct ciphertexts, each with $2^n$ compatible pairs sharing $a$ and
  $u$.
- Under a non-uniform prior, posterior equals prior.
- The best biased guess equals the prior’s largest mass.
- Under a uniform prior, every decoder tried and every randomized mixture gives exactly
  $2^{-n}$.

```text
$ python3 -I <scratch>/review-correctness/enum_conditions.py    # exit 0
1. biased key, laws equal across messages: False
   best whole-message guess, uniform prior, biased key: 9/16 (vs 1/4)
2. reused key: tau1*tau2 == s1*s2 always: True | compatible ordered message pairs per ciphertext pair: {4: 16}
3. a depends on message, laws equal: False
4. non-orthogonal A, laws equal: False
5. A=0, d=0: laws equal: True | distinct ciphertexts: 1 (no recovery possible)
6. ciphertext + C_k public: best guess = 1
7. paper example b = (3, (0, 0), (-6, 0)) u = (-2, 0)
   Figure 1: k=s=+1 -> (0, (0,), (2,)) ; k=s=-1 -> (0, (0,), (2,))
   checked decoder on a=4 bytes: re-encoding matches? False
```

Case 7 reproduces the paper’s worked example, $b=(3,0,0,-6,0)$ with $u=(-2,0)$ (TeX
L566-L571), the explainer’s Figure 1 value $y=2$, and the paper’s rejection of exact
coordinate 4 (TeX L577-L579).

The writer’s replay was rerun and compared:

```text
$ cd <scratch>/review-correctness && python3 -I $EX/figures/data/replay-paper1-checks.py > replay-out.json   # exit 0
$ cmp replay-out.json $EX/figures/data/paper1-checks.json   -> IDENTICAL
  sha256 1730c0e891a637f6e8cfe5e836597c12ad6b8081bcb35eee0c286b9b7f18bb67 (both)
$ python3 -I $EX/work/checks/check_scalar_predictor.py   -> paper_predictor_correct 21, bayes_optimum_over_x_y 21
```

Script hashes (sha256):

| Script | sha256 |
| --- | --- |
| `enum_scalar.py` | `8d101d3db47fbd794c7facd8501f4a640a74eef345ee946f5eb3b2087074561b` |
| `enum_freshsign.py` | `984c52594cd5c4795ac7c6c780f80e45d01bcc6576c27a6c91bee36fa82a0339` |
| `enum_conditions.py` | `b0ae53363231c83a4b4fda2145802c26e0ccf58176bd081160e36d8528ba8bd4` |
| `fslib.py` | `908ae9ed6d0e899cd0a2601cbdd889c1ff1afe0560feb44d01ff1b45a3777143` |

Outputs are saved beside the scripts as `*.out`.

Other checks I ran:

- **PDF pages.** `pdftotext` on `main.pdf` places the §3.6 heading on p. 14; the 7/9,
  21-of-27 and §3.7 key-generation sentences on p. 15; the §3.8 one-time-pad and
  perfect-secrecy sentences on p. 16; and the $2^{-n}$ sentence on p. 17.
- **Shannon copy.** `pdftotext` on the local Shannon copy confirms PDF pp. 24, 25 and 27,
  as listed in C8.

## Recipe Friction

- **Report filename.** `improve-by-adversarial-review.md` says to use
  `review-adversarial-<slug>.md` for a separate report. The brief names
  `correctness-p1fs.md`. I followed the brief.
- **Status vocabularies.** The recipe asks to mark evidence as “inspected, reproduced,
  formally checked within a stated scope, or unresolved.” `claims.yaml` uses
  `evidence_status` values {source-reported, reproduced, derived} and a separate `rung`
  (where “interpretation” lives). The brief lists all four as statuses. The mapping is
  undefined. For example, a Lean statement read but not built has no slot: it is neither
  “formally checked” nor “unresolved”.
- **Lean statements I could not build.** The recipe says to “inspect exact statements and
  premises” of formal proofs. It gives no rule for what may be claimed when the proof
  cannot be built and axioms are unknown, or for whether an inspected CI log counts. I
  recorded “source inspection; Lean not built”.
- **Order of reading.** Step 1 says to assess the claims “before reading the writer’s
  verdict.” Here the writer’s verdicts sit in the same `claims.yaml` the brief asks me to
  audit. I read all primary sources first, then the register. A recipe note on reading
  order would help.
- **Coverage checks.** The finite-coverage instruction (“Matching totals alone can hide
  omitted cases”) proved useful. The committed replay asserts only the totals
  `(13, 6, 21)` and never evaluates the printed predictor. Listing the six failure triples
  and checking each observation exposed that difference.
- **Reconciliation.** Step 4 asks to “reconcile disagreements with the author.” In a
  read-only independent role that step is out of scope. The recipe could name that
  hand-off explicitly.

## Points for a Qualified Human Reviewer

- **Axioms.** Axiom use of the three P1-N05 declarations needs a local Lean build with
  `#print axioms`. My own token search of the three files
  (`grep -n -w -E 'sorry|axiom|opaque|implemented_by|extern|native_decide'`) found only
  the comment at NativeRecovery.lean L83 mentioning `native_decide`. It found no `sorry`
  or `axiom`, but that does not exclude transitive axioms.
- **Commitment view.** Whether C1’s pointer to the commitment section is enough depends on
  that section’s random-oracle hiding argument (§3.9 and `operator-random-oracle.tex`).
  That argument is outside this review’s scope.
