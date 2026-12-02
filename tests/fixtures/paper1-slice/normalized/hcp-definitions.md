<!-- source: src-p1-hcp papers/paper1/sections/02-harmonic-cochain-problem.tex#L28-L46 -->

**Definition 2.3 (Harmonic Cochain Problem).** An instance has an operative hidden
witness $x\in A_\alpha$. The *Harmonic Cochain Problem* (HCP) asks for

$$
h=h_x(b)\in\mathcal H_x,
$$

from the public observation $(\alpha,b)$. The target is unique for the operative witness
used to generate the instance.
Different witnesses compatible with the same observation can give different targets.

**Definition 2.4 (HCP solution).** Relative to an operative hidden witness $x$, a
solution to an HCP instance $(\alpha,b)$ is the cochain $h'=h_x(b)=P_{\ker(\Delta_x)}b$.
A public-data-only solver is *uniformly exact* if the same output has this value for
every hidden witness compatible with its public input.
