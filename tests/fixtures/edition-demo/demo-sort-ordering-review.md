---
title: Review of the demo-sort Ordering Guide
---
# Review of the demo-sort Ordering Guide

## Scope

This review checks the guide’s ordering claims against the implementation at
`0123456`.

## Findings

**Major. The draft promised stable ordering as part of the API.** The API guide’s
Ordering section is silent on ties.
The explainer now scopes the claim to [observed behavior](demo-sort-ordering.md#what-the-example-shows).
