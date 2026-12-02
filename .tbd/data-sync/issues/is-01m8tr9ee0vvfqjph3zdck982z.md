---
type: is
id: is-01m8tr9ee0vvfqjph3zdck982z
title: "Gates 19, 20, 21: visual, publishing and optional-feature-cost holes"
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:50:20.480Z
updated_at: 2026-12-02T06:50:20.480Z
---
Gap-list review. Three gates whose deterministic checks are partly built, grouped because they share the edition checker (assets/editions/check.py).

Gate 19 (visual judgment) PARTIAL/thin: check_browser covers 360/1280 px, light/dark and scripts on/off. Missing: figure selection and ordering by inference, intake-preference handling (delegated/guided/sign-off), posing the same reader question to web, print and no-script figures, non-color cues, and caption page breaks.
Gate 20 (publishing) PARTIAL: tabs, deep links, downloads, phone/wide, themes, no-script, full pages and clickable links are covered. Missing: return links, a long-term overflow fixture, PDF overflow/legibility, and internal PDF links - the PDF link check covers only external http(s). Preview dismissal needs KPress v0.4.0; record it as an explicit deferral, do not build against unreleased KPress.
Gate 21 (optional feature cost) ABSENT: no check that an unused page adds zero bytes or requests for a feature enabled elsewhere. A grep for 'zero bytes|zero requests' finds only the design doc at line 256. Only the last clause (consumer checks its own upgrade pin, kpress==0.3.13) is met.
