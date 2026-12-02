---
title: How demo-sort Orders Records
---
# How demo-sort Orders Records

## What the Example Shows

`sort_records` returns records ordered by a key.
For records with equal keys, the current implementation keeps their input order, because
it is a [stable sort](glossary.md#stable-sort).[^impl]

![Two records with equal keys keep their order.](figures/ties.svg)

*Figure 1. Records `b(1)` and `b(3)` share a key and keep their input order.*

## What Callers Can Rely On

> **Under construction.** The example preserves the input order of ties.
> The API guarantee is unresolved.

The [FAQ](faq.md#faq-ties) tracks this question, and the [Review](demo-sort-ordering-review.md#findings)
records the correction.

[^impl]: [`src/sort.py`, line 31](https://example.com/demo-sort/blob/0123456789abcdef0123456789abcdef01234567/src/sort.py#L31)
    calls Python’s [`sorted`](https://docs.python.org/3/library/functions.html#sorted),
    which is stable.
