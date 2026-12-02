---
type: is
id: is-01m8trt50jndcte6db68r0qfv6
title: "Editions for an adopter's publishing: stylesheet and formatter hooks, layout options, URL preservation"
kind: feature
status: open
priority: 2
version: 3
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsby6jy60nbgn4512pq19
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T06:59:27.890Z
updated_at: 2026-12-02T08:23:16.632Z
---
Pilot gaps G15-G16. build.py hardcodes edition.css; add stylesheets: and head_html: config keys. Generated glossary/FAQ Markdown is digested unformatted, so an adopter's commit-time formatter (thinking's Flowmark hook) changes bytes and breaks build.json digests; add format_command: applied before render and digest. build.py always writes index.html but thinking's pages.yml asserts it does not exist: add index: false. Add a data-path option and promote --previous-dir (promote leaves <edition>.previous inside the adopter's repo). Add check.py --previous OLD reporting dropped URLs and anchors - the trial silently dropped lean-crosswalk.html, the recovery-demo redirect, glossary.yaml, both standalone HTMLs and 3 glossary anchors.

## Notes

Confirmed on the real edition (pilot P7): 11 files from live web/ are absent from the new edition (tooltips JS, KPress LICENSE and NOTICE, contrast-icon.svg, definition-previews.css and .js, glossary.schema.json, glossary.yaml now under data/, both standalone HTMLs, recovery-demo.html); 14 anchors are missing on shared pages (3 glossary intro anchors, 11 ids from the interactive recovery figure). Every glossary term id and heading id survives. index.html is still always written (thinking pages.yml L44 refuses it). A static lean-crosswalk.html copied verbatim referenced a hashed tooltips JS that does not exist in the new build.
