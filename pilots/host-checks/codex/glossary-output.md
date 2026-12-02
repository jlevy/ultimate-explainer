# Glossary for Reservoir Sampling in One Pass

Notation follows [the note](note.md). Vitter’s paper uses (n) for the sample size and (N) for the total input size, corresponding to (k) and (n) here.

## Algorithm R

**Algorithm R** is the reservoir sampling procedure that stores the first (k) items, then draws an integer (j) uniformly from (1) through (i) for each arrival (i>k). The draw selects both whether to accept the arrival (j ≤ k) and which slot to overwrite (slot (j)). [Note, Algorithm R](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §2](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=3)

## Expected number of replacements

The **expected number of replacements** is the mean number of reservoir overwrites across repeated runs on a stream of length (n). The initial (k) insertions precede the count. Each subsequent arrival (i) contributes an overwrite with probability (k/i), giving (k(H_n-H_k)) by linearity of expectation. [Note, Algorithm R and Claim 2](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §2](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=3)

## Harmonic number

The **harmonic number** (H_m) is the sum (1+1/2+…+1/m) for a positive integer (m). In Claim 2, (H_n-H_k) retains the reciprocal terms for arrivals (k+1) through (n), with an empty sum of zero when (n=k). [Note, Claim 2](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §2](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=3)

## Marginal inclusion probability

A **marginal inclusion probability** is the probability that one specified item is present in the sample, regardless of which other items are present. Claim 1 gives (k/i) for each of the first (i) items once (i ≥ k). A uniform sample has these marginals. Establishing uniformity also requires checking probabilities of whole subsets. [Note, Claim 1 and proof sketch](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §2](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=3)

## One pass

**One pass** means processing items in arrival order with a single traversal of the stream. The algorithm can start before it knows (n), the total number of arrivals. The index (i) is the position of the current arrival and the number of items seen after processing it. [Note, Problem and Algorithm R](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §1](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=2)

## Replacement

A **replacement** occurs when the current arrival takes the place of a stored item. For (i>k), the probability of any replacement is (k/i), and the probability of overwriting a particular slot is (1/i). An earlier item therefore survives step (i) with probability ((i-1)/i) conditional on being stored immediately before that step. [Note, Algorithm R and proof sketch](note.md#reservoir-sampling-in-one-pass)

## Reservoir

A **reservoir** is the buffer holding the current sample. It has (k) slots and holds the first (i) arrivals while (i<k). In the note, (O(k)) memory counts the space for those slots and a constant number of counters and indices, measured in item slots and machine words. [Note, Problem and Algorithm R](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §2](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=3)

## Reservoir sampling

**Reservoir sampling** selects a random sample of a prescribed size from a sequential input whose length can be unknown in advance, maintaining a sample of the items seen so far. For the note’s size-(k) sampling problem, a full sample is possible once at least (k) items have arrived. [Note, Problem and Algorithm R](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §§1–2](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=2)

## Uniform sample without replacement

A **uniform sample without replacement** of size (k) from the first (i ≥ k) arrivals gives each (k)-element subset of arrival positions probability 1 / C(i, k), where C(i, k) counts those subsets. Each position occurs at most once in the sample. Arrivals with equal values still count as distinct positions. [Note, Problem](note.md#reservoir-sampling-in-one-pass) · [Vitter (1985), §§1–2](https://www.cs.umd.edu/~samir/498/vitter.pdf#page=2)
