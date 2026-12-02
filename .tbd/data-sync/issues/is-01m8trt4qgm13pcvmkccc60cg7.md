---
type: is
id: is-01m8trt4qgm13pcvmkccc60cg7
title: "Editions for a multi-part adopter: per-part PDF link, companion views, figure IDs and captions"
kind: feature
status: open
priority: 2
version: 3
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsby6jy60nbgn4512pq19
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T06:59:27.600Z
updated_at: 2026-12-02T08:23:16.344Z
---
Pilot gaps G11-G13. In a two-paper edition every view's header PDF link points to the FIRST part's PDF and check.py does not notice; add a per-view part/PDF mapping and a check. HTML companion views (lean-crosswalk.html, recovery-demo.html) have no home - build.py renders only Markdown views; add kind: companion. Figure IDs the adopter's builder injected (#one-bit-example) become missing anchors, and '*Figure N. ...*' captions (3 of 6 with math) render detached from images (0 figcaption in the trial); add a KPress-0.3.13-compatible transform and a check that referenced figure IDs exist.

## Notes

Confirmed on the real two-paper edition (pilot P7): all 8 pages, Paper 2 included, link the Paper 1 PDF; the Paper 2 PDF is built but no page links it. Captions confirmed detached: 0 figcaption (6 and 3 figures; the live edition has 6 and 3 figcaptions), each caption a separate <p><em>. one-bit-example resolves only via a hand-added anchor.
