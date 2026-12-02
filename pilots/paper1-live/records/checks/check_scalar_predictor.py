#!/usr/bin/env python3
"""Enumerate Paper 1's bound-one scalar sampler and apply the paper's public predictor.

Source rule (03-coupled-encryption.tex L448-L451 at eac922d4): with observation (a, x, y),
return sign(x) if x != 0, sign(y) if x == 0 and |y| == 2, else 0. For the scalar case the
information coordinate is x = z - B*u and the parity coordinate is y = B*z + u
(the same maps as replay-paper1-checks.py scalar_box and Lean CoreSuccess, L74-L76).
The exact coordinate a is drawn independently of (B, z, u) and the predictor ignores it,
so it is not enumerated. Salts, hashes, and byte encoding are not modeled.
"""
from collections import Counter, defaultdict
from itertools import product
import json


def sign(v: int) -> int:
    return (v > 0) - (v < 0)


def predict(x: int, y: int) -> int:
    if x != 0:
        return sign(x)
    return sign(y) if abs(y) == 2 else 0


def main() -> None:
    correct, failures = 0, []
    fibers = defaultdict(Counter)
    for B, z, u in product(range(-1, 2), repeat=3):
        x, y = z - B * u, B * z + u
        fibers[(x, y)][z] += 1
        if predict(x, y) == z:
            correct += 1
        else:
            failures.append({"B": B, "z": z, "u": u, "x": x, "y": y, "guess": predict(x, y)})
    optimum = sum(max(c.values()) for c in fibers.values())
    print(json.dumps({
        "triples": 27,
        "paper_predictor_correct": correct,
        "paper_predictor_failures": failures,
        "bayes_optimum_over_x_y": optimum,
        "distinct_observations": len(fibers),
    }, indent=2))


if __name__ == "__main__":
    main()
