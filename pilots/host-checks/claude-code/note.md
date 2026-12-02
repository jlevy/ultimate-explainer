# Reservoir Sampling in One Pass

**Problem.** Choose k items uniformly at random from a stream of unknown length n, using
O(k) memory and one pass.

**Algorithm R.** Keep the first k items. For the i-th item (i > k), draw j uniformly from
{1, …, i}. If j ≤ k, replace the j-th kept item with item i.

**Claim 1.** After processing i ≥ k items, each of them is in the reservoir with
probability k/i.

**Proof sketch.** By induction on i. Item i enters with probability k/i. An earlier item
survives step i with probability 1 − (k/i)(1/k) = (i − 1)/i, so its probability becomes
(k/(i − 1)) · ((i − 1)/i) = k/i.

**Claim 2.** The expected number of replacements is k(H_n − H_k), where H_m is the m-th
harmonic number.
