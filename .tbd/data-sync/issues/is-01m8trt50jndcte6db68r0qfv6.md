---
type: is
id: is-01m8trt50jndcte6db68r0qfv6
title: "Editions for an adopter's publishing: stylesheet and formatter hooks, layout options, URL preservation"
kind: feature
status: open
priority: 2
version: 2
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsby6jy60nbgn4512pq19
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T06:59:27.890Z
updated_at: 2026-12-02T06:59:33.608Z
---
Pilot gaps G15-G16. build.py hardcodes edition.css; add stylesheets: and head_html: config keys. Generated glossary/FAQ Markdown is digested unformatted, so an adopter's commit-time formatter (thinking's Flowmark hook) changes bytes and breaks build.json digests; add format_command: applied before render and digest. build.py always writes index.html but thinking's pages.yml asserts it does not exist: add index: false. Add a data-path option and promote --previous-dir (promote leaves <edition>.previous inside the adopter's repo). Add check.py --previous OLD reporting dropped URLs and anchors - the trial silently dropped lean-crosswalk.html, the recovery-demo redirect, glossary.yaml, both standalone HTMLs and 3 glossary anchors.
