---
type: is
id: is-01m8ttqzjsntvr0r9gkv0tpmkr
title: "Citation-check coverage is unenforced: evidence items have no IDs, so missing or extra checks pass"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T07:33:13.945Z
updated_at: 2026-12-02T07:33:13.945Z
---
Pilot gap G-P3-2, found on real records (pilot P3, 11 atomic claims with 25 evidence items). Evidence items inside a claim have no ID, and records.py has no rule that every evidence link has exactly one citation check. The pilot had to write its own tool (/home/user/ue-pilot/tools/check_coverage.py) to confirm 25/25 coverage; the skill's checker would have accepted 24, or 26 with a stray one. This is the core of acceptance gate 12 (parallel citation validation: 'a validator can issue a located result per claim or navigation target'), which needs a stable per-evidence target to address. Fix: give evidence items an id, make citation checks reference it, and add a records.py coverage rule (every evidence item has exactly one check; every check targets an existing item). Seeded tests for missing and extra.
