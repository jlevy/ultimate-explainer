# Newcomer Review: "The Fresh-Sign Family Is a One-Time Pad"

**Pass:** Explanatory quality, newcomer read (recipe `improve-by-adversarial-review.md`,
Run the Review Passes, item 1). This is a review-only pass. No manuscript edits.

**Artifact:**
`thinking/explorations/homotopical-encryption/homotopical-encryption-paper1-explainer.md`,
lines 490-559, sha256 `07fe8df7ecbdd98d2559b516275c157d0f9136d2a7bdcd9241d42754db5b1c5d`.
Figure 1 is `figures/hidden-lines.svg`, sha256 `bd0d7b5b...9046`. The `ue-pilot` tree is not
a git repository, so the hash is the revision.

**Method:** A single model reader (Claude, strong tier) simulated the newcomer from the
brief. The reader knows undergraduate linear algebra, basic probability, and the idea of a
one-time pad, but has not read the paper. Every reader-experience claim here is a **model
observation**, not observed human evidence. I read the section first and saved each
question before reading ahead. Then I went back to earlier parts of the explainer to find
definitions, and to later parts to see whether questions were answered. The SVG would not
render with the available tool (ImageMagick failed), so I read Figure 1 from its SVG source:
labels, coordinates, title, and description. I reproduced the worked examples with a short
enumeration script (Python, run in isolated mode).

**Did I have to read earlier parts?** Yes. The section is not self-contained. I had to read
lines 263 (openings), 272-274 (exact/information/parity blocks), 312 (the map $M_B$), 401-428
(transport and "target key"), and 50-61 (Figure 1). I did not open
`critical-review.md`, even though footnote `[^cite-box-optimum]` (line 1134) points a reader
there.

## Part A. Section Read

### Findings

**N1.** Line 492-493: "The general equations specify a decoder for a known $B$. Secrecy
depends on how the sender chooses $B,z,a,u$."
- *Reader's experience:* The section opens with four symbols and "the general equations",
  with no reminder and no link. A reader who lands here from the contents cannot say what
  $B$, $z$, $a$, $u$ are or which equations are meant. A linear reader has to recall line
  312, 180 lines back. I could not tell whether "general equations" means the encryption map
  (line 312) or the normal equations (line 322).
- *Severity:* Slows. It blocks understanding for a reader who arrives directly.
- *Smallest fix:* Add one recap sentence with a link: "Recall $b=M_B(a,z,u)=(a,\ z-B^{\mathsf
  T}u,\ Bz+u)$ ([How a Matrix Selects the Hidden Lattice](#...)): $B$ is the private matrix,
  $z$ the message coefficients, and $a,u$ the openings." Name the equations explicitly.

**N2.** Line 495-496: "a predictor given the ciphertext recovers $z$ on 21 of the 27 equally
likely triples $(B,z,u)$."
- *Reader's experience:* I could not work this example from the section alone. It does not
  say what the scalar ciphertext is, why $a$ is left out of the triple, or what a guess
  without the ciphertext would achieve. Once I imported $M_B$ from line 312 (information
  $z-Bu$, parity $Bz+u$), I reproduced it: 13 distinct observations, 21/27 best-guess
  successes, and at $(1,1)$ two compatible triples with $z=1$ and one with $z=0$. Without
  the baseline, though, "21 of 27" does not show that the message is poorly hidden.
- *Severity:* Slows.
- *Smallest fix:* Add "Here the observation is $(z-Bu,\ Bz+u)$, with $a$ fixed" and "versus 9
  of 27 for a guess made without the ciphertext."

**N3.** Line 497-498: "The fresh-sign family chooses the matrix and the openings together to
obtain a different law."
- *Reader's experience:* "Law" is probability jargon for "distribution", which a reader with
  basic probability may not know. "Together" carries the key contrast with the box sampler
  (the opening now depends on the key and the message), but the sentence does not say so.
  The construction itself arrives only 11 lines later. I read this as a promise I could not
  yet evaluate.
- *Severity:* Slows.
- *Smallest fix:* "...chooses the opening from the key and the message, not independently,
  which gives a different probability distribution of ciphertexts."

**N4.** Lines 500-507, the posterior paragraph: "Counting two possibilities would miss the
asymmetry."
- *Reader's experience:* The paragraph sits between the announcement of the fresh-sign
  family (497) and its definition (509), so the thread breaks. I could not tell whose "two
  possibilities" are being counted, or why this lesson belongs in a section about the
  fresh-sign family. The link I eventually made myself is that Figure 1's "one ciphertext,
  two possible messages" (line 50) is not secrecy by itself, because secrecy needs equal
  posteriors. The text never draws that link.
- *Severity:* Slows.
- *Smallest fix:* Move the paragraph above the fresh-sign announcement. End it with: "So
  having two possible messages, as in Figure 1, is not enough. The fresh-sign law makes
  every message keep its prior probability."

**N5.** Line 510: "Also fix the exact coordinate $a$." The same $a$ is called an "opening" at
line 540.
- *Reader's experience:* Within the section I could not tell whether $a$ is a parameter, a
  coordinate, or noise, or why it is fixed. Lines 263 and 272 answer this ($a$ is the exact
  opening, which $M_B$ copies into the first coordinate).
- *Severity:* Minor.
- *Smallest fix:* "Also fix the exact opening $a$, which the map copies unchanged into the
  first ciphertext coordinate."

**N6.** Line 509: "Fix a public integer matrix $A$ with orthogonal columns of equal squared
length $d>0$."
- *Reader's experience:* The shape of $A$ is never stated ($m\times n$ has to be inferred
  from $\operatorname{diag}(k)$). The only example given is $A=[1]$. I had to make up my own
  example to see a case with $d>1$.
- *Severity:* Minor.
- *Smallest fix:* "an $m\times n$ integer matrix, for example $I$ ($d=1$) or
  $\begin{pmatrix}1&1\\1&-1\end{pmatrix}$ ($d=2$)".

**N7.** Lines 511-515: The message uses "$-1$ for bit zero and $+1$ for bit one", but the mask
reads "that mask value [$+1$] as zero and $-1$ as one".
- *Reader's experience:* Two opposite sign-to-bit conventions appear within three sentences.
  I had to check the XOR claim case by case to confirm the reversal was intended and not a
  typo.
- *Severity:* Slows (mildly).
- *Smallest fix:* Flag the reversal: "Note that the mask is read the other way round from
  the message." Or give the four cases in a 2×2 table.

**N8.** Lines 517-518: "The private coupling flips the signs of the columns of $A$. The message
and opening are chosen as follows."
- *Reader's experience:* "Coupling" is not defined anywhere before this point. Line 272 says
  "coupled family", and $B$ is called a "private integer matrix". I had to infer that the
  coupling is the role $B$ plays, now filled by $C_k$. "Flips the signs of the columns" does
  not say which columns. "Message" now means $z$, two sentences after it meant $s$. The
  reason for choosing $z=ds$ (so that the information block vanishes) comes only after the
  display.
- *Severity:* Slows.
- *Smallest fix:* "The private matrix (the coupling $B$) is $C_k=A\operatorname{diag}(k)$,
  which negates column $j$ of $A$ when $k_j=-1$. The message coefficients are $z=ds$, scaled
  so that the information block will vanish, and the opening is $u=C_ks$."

**N9.** Line 526: "Substitute into $M_{C_k}$. Since $C_k^{\mathsf T}C_k=dI$, the information
block..."
- *Reader's experience:* I could not check this step until I had line 312 open. The names
  "information block" and "parity block" first appear here. Earlier text (line 274) says
  "information edges", "parity edges", and blocks $(a,x,y)$. The identity
  $C_k^{\mathsf T}C_k=dI$ silently uses $k_j^2=1$.
- *Severity:* Slows.
- *Smallest fix:* Display the substitution
  $M_{C_k}(a,ds,C_ks)=(a,\ ds-C_k^{\mathsf T}C_ks,\ C_kds+C_ks)$ and add "since
  $\operatorname{diag}(k)^2=I$".

**N10.** Lines 538-539: "The checked sign decoder also re-encodes the candidate mask and
requires an exact match to the bytes."
- *Reader's experience:* "Checked sign decoder" is not defined. I could not tell whether this
  check is part of the secrecy argument or an implementation detail of the paper's code, so
  I could not tell whether to keep it in mind.
- *Severity:* Minor.
- *Smallest fix:* Add a clause saying what it is and what role it plays, for example "(the
  paper's byte-level decoder; see [Exact Bytes](#...))".

**N11.** Lines 540-543: "They are the same for every compatible key. The hidden information is
which message goes with that mask, even though the recipient removes the opening by
projection."
- *Reader's experience:* Every key is compatible here (for each $s$, $k=\tau\odot s$), so the
  word "compatible" sent me looking for incompatible keys that do not exist. I could not
  tell what contrast "even though" draws. The decoder in this section is algebraic
  ($s=k\odot\tau$), not a projection. My best guess at the intent is "the opening is public
  here, so secrecy does not come from hiding the opening; it comes from the key." That is
  my inference, not something the text says.
- *Severity:* Slows.
- *Smallest fix:* "Unlike noise, the opening here hides nothing: it is public. All of the
  secrecy comes from not knowing which key, and hence which message, goes with the mask."

**N12.** Line 545, "For Figure 1 take $A=[1]$, $d=1$, $a=0$, and $\tau=+1$." The figure is at
lines 56-61.
- *Reader's experience:* The paragraph gives values for Figure 1 but does not say what to
  look at in it. The figure is 490 lines up and is drawn in the information-parity plane,
  with lines labelled "Key +1 · line y = x" and "Key −1 · line y = −x". The section never
  says that key $k$'s line is the graph $y=C_kx$, or that projecting onto it reads off the
  message. So the section's algebraic decoder and the figure's geometric one are never
  connected. The figure stresses "Squared distance 2 for both", which this section does not
  use. *Figure question for this section:* "Given $b=(0,2)$, which message was sent?" I could
  answer it only by combining line 546 with the old caption: each key gives a different
  message, and a uniform key makes the two equally likely.
- *Severity:* Slows.
- *Smallest fix:* Link the figure and add one sentence: "The two lines in Figure 1 are the
  graphs $y=kx$. Projecting the public point onto each reads off $s=k$, so one ciphertext fits
  both messages, each under one key."

**N13.** Lines 546-548: "A transport that keeps $u$ fixed can preserve a message while leaving
this special profile. Encrypting under a *fresh target key* $k'$ in the profile calls for the
prescribed new opening $C_{k'}s$."
- *Reader's experience:* "Transport" is defined only at lines 401-417. "Special profile" is a
  new name for the family. "Fresh target key" is in italics as if it were a defined term,
  but it is defined nowhere (the nearest use is line 428). I had to go back to lines 424-428
  and calculate. Transporting $(a,z,u)=(0,1,1)$ from $k=+1$ to $k'=-1$ gives $(0,2,0)$. The
  profile ciphertext for $s=+1$ under $k'=-1$ is $(0,0,-2)$. Only then did "leaving the
  profile" make sense. I still cannot say why this matters for the section's result. It
  could be a warning that transported ciphertexts lose the one-time-pad guarantee, a note
  that transport is not re-keying, or plain bookkeeping.
- *Severity:* Blocks understanding of this passage and of its consequence for scope.
- *Smallest fix:* Give the two numbers above and one sentence of consequence, or move both
  sentences to the transport subsection (424-428) where the vocabulary lives.

**N14.** Naming drift across the explainer: "fresh-sign family" (heading, line 497), "this
profile" / "this special profile" (lines 540, 547), "fresh-sign example" (line 389), and the
glossary anchor `fresh-sign-profile`.
- *Reader's experience:* I wondered whether a "profile" is a sub-case of the family, for
  example one fixed $(A,a)$.
- *Severity:* Minor.
- *Smallest fix:* Use one term throughout. If "profile" means something narrower, define it
  once.

**N15.** Lines 550-559, result versus assumptions.
- *Reader's experience:* The result is never stated in one sentence. Its assumptions are
  spread over lines 509-512, 553 ("if the message is independent of the key"), and 558-559
  (the signs are already shared). The construction choices sit in the same sentences as the
  assumptions. The paper's own label for the result (Proposition 3.8) appears only inside a
  footnote link title.
- Two scope questions get no answer in the section:
  - *Key reuse.* The footnote title says "key reuse", but the body never says what happens
    if $k$ is reused. A search of the explainer body found no "reuse" outside the footnotes.
  - *What the result does not show.* This is answered only at line 1004 ("establishes
    neither the independence of a new hardness assumption nor a key-establishment
    mechanism"), which I needed here.
- *Severity:* Slows. It is the main obstacle to paired-read question (ii).
- *Smallest fix:* Close with a "What this shows" box like the one at line 387:
  - Result (Proposition 3.8): the ciphertext is independent of the message.
  - Assumes: public $A$ with $A^{\mathsf T}A=dI$ and fixed $a$; a uniform $k$, shared in
    advance and used once; a message independent of $k$.
  - Does not show: key establishment, security under reuse (with what the paper says about
    reuse), or any hardness beyond the one-time pad.

**N16.** Line 554: "This is Shannon's perfect secrecy for a one-time pad and costs one fresh
shared secret bit per payload bit."
- *Reader's experience:* The section does not say what this means for the scheme. Is
  reducing to a one-time pad good news (perfect secrecy) or deflating (the geometry adds no
  secrecy here, and the key is as long as the message)? The opening (lines 71-73) says the
  example "gets its secrecy from a one-time pad" and that the algebra supplies the
  projection. The section does not repeat this, so I had to reconstruct the takeaway myself.
- *Severity:* Slows.
- *Smallest fix:* Add one sentence: "In this family the homotopical structure supplies the
  decoding geometry; all of the secrecy comes from the key."

**N17.** Line 554, glossary linking: "perfect secrecy" and "one-time pad" are not linked,
although the glossary has entries for both and this section links "posterior distribution"
and "mask".
- *Severity:* Minor.
- *Smallest fix:* Link both at their first use in the section.

### What Worked for a Newcomer

- The core argument at lines 550-555 is short and complete: the keys are permuted, so the
  mask is uniform, and the encoding is reversible, so the prior is unchanged. I could
  restate it without help.
- The derivation at lines 520-535 can be checked line by line once $M_B$ is in hand. The
  explicit inverse $\tau=A^{\mathsf T}y/(d(d+1))$ let me confirm "ciphertext ⇔ mask" myself.
- The numbers are small enough to verify by hand: the $(1,1)$ posterior of 2/3 versus 1/3,
  the $A=[1]$ instance, and the mapping from signs to XOR. Each ties to something I already
  knew.

### Paired-Read Questions

**(i) Can you explain the worked example?** Yes for two of the three parts, and only after
importing $M_B$ from line 312.
- *Box example.* With $B,z,u$ uniform on $\{-1,0,1\}$ and $a$ fixed, the observation is
  $(z-Bu,\ Bz+u)$. At $(1,1)$ the compatible triples are $(0,1,1)$, $(1,1,0)$ and
  $(-1,0,1)$, so $z=1$ has posterior 2/3. Guessing the most frequent $z$ at each observation
  wins 21 of 27, against 9 of 27 for a blind guess, so the message is poorly hidden.
- *Figure 1 instance.* With $A=[1]$, $(k,s)=(+1,+1)$ and $(-1,-1)$ both give $b=(0,0,2)$. One
  ciphertext fits both messages, and the uniform key makes them equally likely.
- *Unfamiliar case.* As a self-test I tried $A=\begin{pmatrix}1&1\\1&-1\end{pmatrix}$,
  $d=2$, $k=(+1,-1)$, $s=(+1,+1)$. This gives $\tau=(+1,-1)$ and $y=(0,6)$, the inverse
  formula returns $\tau$, and each of the 4 messages has exactly one compatible key.
- *Transport sentence (546-548).* I could reproduce it numerically only after reading lines
  424-428. **I could not** explain why it matters.

**(ii) Can you distinguish the result from its assumptions?** Partly. After collecting them
from across the section I can list the assumptions:
- public $A$ with $A^{\mathsf T}A=dI$, and a fixed public $a$;
- $k$ uniform, with independent coordinates, shared in advance, and used for one message;
- the message independent of $k$;
- the sender following the profile ($z=ds$, $u=C_ks$).

The section does not separate these for me. **I could not** tell from the section alone
whether key reuse or the transport remark limits the result.

**(iii) Can you state the scoped result?** My attempt: Fix a public integer matrix $A$ with
$A^{\mathsf T}A=dI$ and a public $a$. Suppose the sender and receiver already share a fresh,
uniformly random sign vector $k$, used for one message and independent of it, and the
sender sets $B=A\operatorname{diag}(k)$, $z=ds$, $u=A(k\odot s)$. Then the ciphertext
$(a,0,(d+1)A(k\odot s))$ is a reversible encoding of the one-time-pad mask $k\odot s$, so it
is statistically independent of the message. This is perfect secrecy, at a cost of $n$
shared key bits per $n$-bit message. Caveats on my attempt:
- I took "does not establish a key-establishment mechanism or a new hardness assumption"
  from line 1004, not from this section.
- I am unsure whether the transport remark narrows the result.

## Part B. Glossary Heading-Hidden Check

**Protocol:** I did this only after Part A was written to this file. A script loaded
`work/glossary.yaml`, pulled the `definition` field for the six ids, shuffled them under
anonymous labels D1-D6, and wrote the label-to-id mapping to a scratchpad file. I judged all
six before opening the mapping.

**Limitation:** The brief named the six ids, and every definition sentence bolds its own term.
So hiding the label did not hide which term is being defined (see S6 below).

- **fresh-sign-profile: FAIL.**
  - The sentence lists ingredients: a public $A$ with $A^{\mathsf T}A=dI$, a public "exact
    coordinate", and a per-payload uniform sign key. It never gives the construction that
    makes this profile what it is ($B=A\operatorname{diag}(k)$, $z=ds$, $u=C_ks$). From the
    sentence alone I could not tell what the profile does or build a ciphertext.
  - It also relies on "exact coordinate" and "profile", neither of which is defined for a
    reader without the paper.
  - Scope ("Paper 1's") is clear, and there is exactly one bolded term, the right one.
  - Credit: "sampled independently for each payload" states the no-reuse assumption more
    plainly than the section does.
- **sign-mask: PASS.** Clear and not circular, and $\odot$ is explained in words. It assumes
  "key signs" and "message signs" without saying they are $\pm1$ vectors encoding bits.
  Exactly one bolded term, the right one. Note that the section bolds only "mask" (line 513),
  so the reader meets two names for the same thing.
- **one-time-pad: PASS.** The standard meaning, clearly stated and not circular. "Masks" leaves
  the combining operation (XOR) unstated, and the sentence does not connect to the paper's
  $\pm1$ version. Exactly one bolded term, the right one.
- **ciphertext-fiber: PASS, with a minor wording issue.** A clear preimage definition, not
  circular.
  - "Producing one ciphertext" can be misread as "exactly one ciphertext"; "a given
    ciphertext" would avoid that.
  - It does not say whether openings or other sender randomness belong in the fiber. That
    matters for the box example, which counts triples $(B,z,u)$, not key-message pairs.
  - Exactly one bolded term, the right one.
- **perfect-secrecy: PASS, with a precision note.** Clear and not circular. It lacks the
  quantifiers (for every ciphertext, and for every prior independent of the key) and the
  attribution to Shannon, so a reader cannot tell that this is the standard definition. The
  section (lines 552-553) has the quantifier that the glossary lacks. Exactly one bolded term,
  the right one.
- **chordal-distance: PASS.** Clear and not circular, using standard linear algebra
  (Frobenius norm, orthogonal projector). The $\sqrt2$ normalization is one of several
  conventions and is not marked as the paper's choice. Exactly one bolded term, the right one.

## Findings About the Skill's Recipe

- **S1. A single-section pass has no scoping rule.** Item 1 of
  `improve-by-adversarial-review.md` reads "from the first paragraph to the final claim". It
  says nothing about a one-section newcomer pass: what earlier material counts as given, and
  whether reading back is itself a finding. I recorded each read-back as a finding, with the
  line where the term is defined.
- **S2. The recipe has no severity scale.** Step 1 of "Repair and Retest" lists the fields to
  record (ID, pass, revision, locator, question, consequence, evidence, repair) but no
  severity. "Material finding" decides when a finding closes, yet it is never defined for the
  explanatory pass. I used the brief's three-level scale.
- **S3. "Artifact revision" is required but not defined.** The recipe does not say what to
  use when the tree is not under git. I used sha256 hashes.
- **S4. The explainer links readers into review records.** The recipe says to withhold
  earlier verdicts until first findings are recorded, but footnote `[^cite-box-optimum]`
  (line 1134) sends a reader straight to `critical-review.md`. A newcomer who follows the
  text's own links would read the other reviewer's verdicts. Review records should stay out of
  reader-facing footnotes, or the reviewer instructions should say how to treat such links.
- **S5. Neither recipe supplies the test case.** The paired-read questions come from the
  plan. The recipe's nearest steps are item 1 ("a worked example or a comparable new case")
  and step 3 of `edit-and-evaluate.md` ("apply the argument to an unfamiliar case"). Because no
  case was supplied, I chose my own, which weakens the test: a reviewer can pick a case it
  already knows how to do. The plan should provide the case.
- **S6. The glossary check is weak as specified.** It appears in neither recipe file I read.
  Because each definition bolds its own term, hiding the heading hides nothing. A stronger
  version replaces the bolded term with "X" and asks the reader to name it.
- **S7. `edit-and-evaluate.md` is mostly pointers.** It defers to external Practical Prose
  documents, which I did not fetch. For a newcomer pass its only usable instruction is step 3.
