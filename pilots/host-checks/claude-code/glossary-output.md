# Glossary for Reservoir Sampling in One Pass

This glossary defines the terms used in [note.md](note.md).
It assumes you already know basic probability, such as events, uniform draws,
independence and expectation, so it doesn’t define them.
Each entry cites the lines of note.md where the term is used or defined.
Some notes go beyond what note.md says. Each one is marked as the glossary’s own
addition, and the review flags show where note.md is ambiguous.

Source revision: note.md, sha256
`f7db155619dab660dfe0f9a4efe337844a9e88a1a88fc2acd6774376eedcfdc4` (not yet committed).

Contents:
[The Problem](#the-problem):
[stream](#stream) · [stream length](#stream-length) · [sample size](#sample-size) ·
[one-pass algorithm](#one-pass) · [O(k) memory](#o-k-memory) ·
[uniform random sample of size k](#uniform-sample).
[The Algorithm](#the-algorithm):
[reservoir](#reservoir) · [reservoir sampling](#reservoir-sampling) ·
[Algorithm R](#algorithm-r) · [step](#step) · [replacement index](#replacement-index) ·
[replacement](#replacement).
[The Analysis](#the-analysis):
[inclusion probability](#inclusion-probability) ·
[survival probability](#survival-probability) · [induction on i](#induction-on-i) ·
[harmonic number](#harmonic-number) ·
[expected number of replacements](#expected-replacements).

## The Problem

<a id="stream"></a>

### stream

A **stream** is a sequence of items that arrive one at a time and must be read in
arrival order.

In note.md the length of the stream isn’t known until the last item has arrived, so the
algorithm can’t plan around n.

Source: [note.md L3–L4](note.md#L3-L4).
Related: [stream length](#stream-length), [one-pass algorithm](#one-pass).

<a id="stream-length"></a>

### stream length

Notation: *n*.

The **stream length** is the total number of items in the stream, which the algorithm
learns only when the stream ends.

Source: [note.md L3](note.md#L3).
Related: [stream](#stream).

<a id="sample-size"></a>

### sample size

Notation: *k*.

The **sample size** is the number of items the algorithm must return, and it is also the
number of slots in the reservoir.

Sources: [note.md L3](note.md#L3), [L6](note.md#L6).
Related: [reservoir](#reservoir).

<a id="one-pass"></a>

### one-pass algorithm

A **one-pass algorithm** reads each item of its input exactly once, in order, and can
revisit an earlier item only if it kept a copy.

Source: [note.md L3–L4](note.md#L3-L4).
Related: [stream](#stream).

<a id="o-k-memory"></a>

### O(k) memory

An algorithm uses **O(k) memory** when its storage never exceeds a fixed constant times
k, however long the input grows.

This rules out the obvious method of storing all n items and sampling at the end, which
needs memory proportional to n.

Source: [note.md L3–L4](note.md#L3-L4).
Related: [sample size](#sample-size), [stream length](#stream-length).

<a id="uniform-sample"></a>

### uniform random sample of size k

A **uniform random sample of size k** is a set of k distinct items chosen so that every
k-item subset of the population is equally likely.

*Review flag.* note.md asks for k items “uniformly at random” but doesn’t say which
sense it means. Claim 1 proves only that every item is kept with the same probability,
k/i. Equal inclusion probabilities don’t by themselves make every subset equally likely.
Take four items with k = 2, and pick {1, 2} or {3, 4} by a fair coin. Every item then has
probability 1/2 of being picked, yet {1, 3} never occurs. Algorithm R does give every
subset the same probability, but note.md doesn’t prove it.

Sources: [note.md L3–L4](note.md#L3-L4), [L9–L10](note.md#L9-L10).
Related: [inclusion probability](#inclusion-probability).

## The Algorithm

<a id="reservoir"></a>

### reservoir

The **reservoir** is the array of k slots that holds the current sample while the stream
is read.

note.md uses the word in Claim 1 without defining it. The items Algorithm R keeps are
the reservoir.

Sources: [note.md L6–L7](note.md#L6-L7), [L9–L10](note.md#L9-L10).
Related: [sample size](#sample-size), [Algorithm R](#algorithm-r).

<a id="reservoir-sampling"></a>

### reservoir sampling

**Reservoir sampling** is a family of one-pass methods that keep a random sample of fixed
size k from a stream in k slots of memory.

Source: [note.md L1–L4](note.md#L1-L4).
Related: [Algorithm R](#algorithm-r), [reservoir](#reservoir).

<a id="algorithm-r"></a>

### Algorithm R

**Algorithm R** keeps the first k items, then for each later item i draws j uniformly
from {1, …, i} and, when j ≤ k, puts item i in slot j.

Example: with k = 2, item 5 draws j from {1, …, 5}. A draw of 2 puts item 5 in slot 2,
and a draw of 4 discards item 5.

Source: [note.md L6–L7](note.md#L6-L7).
Related: [replacement index](#replacement-index), [replacement](#replacement),
[reservoir](#reservoir).

<a id="step"></a>

### step

Notation: *i*.

**Step** i is the processing of the i-th item of the stream, counting from 1.

Sources: [note.md L6](note.md#L6), [L12–L13](note.md#L12-L13).

<a id="replacement-index"></a>

### replacement index

Notation: *j*.

The **replacement index** is the integer j drawn uniformly from {1, …, i} at step i,
which decides both whether item i enters (j ≤ k) and which slot it overwrites (slot j).

Given that j ≤ k, j is uniform on {1, …, k}.
That fact supplies the factor 1/k in the survival calculation.

Sources: [note.md L6–L7](note.md#L6-L7), [L13](note.md#L13).
Related: [survival probability](#survival-probability).

<a id="replacement"></a>

### replacement

A **replacement** occurs at a step i > k when j ≤ k, so that item i overwrites the item
held in slot j.

Sources: [note.md L7](note.md#L7), [L16](note.md#L16).
Related: [expected number of replacements](#expected-replacements).

## The Analysis

<a id="inclusion-probability"></a>

### inclusion probability

The **inclusion probability** of an item after step i is the probability that the item
sits in the reservoir once the first i items have been processed.

Claim 1 states that this probability is k/i for each of the first i items.

Source: [note.md L9–L10](note.md#L9-L10).
Related: [survival probability](#survival-probability),
[uniform random sample of size k](#uniform-sample).

<a id="survival-probability"></a>

### survival probability

The **survival probability** at step i is the chance that an item already in the
reservoir is not overwritten during that step.

The item is lost only if j ≤ k (probability k/i) and j names its slot (probability 1/k
given j ≤ k). So it survives with probability 1 − (k/i)(1/k) = (i − 1)/i.

Source: [note.md L12–L14](note.md#L12-L14).
Related: [replacement index](#replacement-index),
[inclusion probability](#inclusion-probability).

<a id="induction-on-i"></a>

### induction on i

**Induction on i** proves a statement for every i ≥ k by checking it at i = k and
showing that its truth at i − 1 implies its truth at i.

note.md leaves the base case implicit. At i = k every item is kept, so each inclusion
probability is 1 = k/k.

Source: [note.md L12–L14](note.md#L12-L14).
Related: [inclusion probability](#inclusion-probability).

<a id="harmonic-number"></a>

### harmonic number

Notation: *H_m*.

The m-th **harmonic number** H_m is the sum 1 + 1/2 + … + 1/m.

note.md names H_m but doesn’t give the formula. The sum above is the standard definition,
added by this glossary. H_m grows like ln m + 0.5772…, so k(H_n − H_k) is close to
k ln(n/k) when k is not tiny.

Source: [note.md L16–L17](note.md#L16-L17).
Related: [expected number of replacements](#expected-replacements).

<a id="expected-replacements"></a>

### expected number of replacements

The **expected number of replacements** is the average count of overwrites that
Algorithm R makes over a stream of n items.

Claim 2 gives k(H_n − H_k) without proof, and linearity of expectation supplies one.
Step i > k replaces with probability k/i, and the sum of k/i for i = k + 1, …, n is
k(H_n − H_k). This derivation is the glossary’s, not note.md’s.

Source: [note.md L16–L17](note.md#L16-L17).
Related: [replacement](#replacement), [harmonic number](#harmonic-number).

<!-- Generated from term records glossary.yaml (17 terms). Citations were checked by hand
against note.md at the sha256 revision above. External references were not consulted. -->
