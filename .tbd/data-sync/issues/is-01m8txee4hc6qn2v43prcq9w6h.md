---
type: is
id: is-01m8txee4hc6qn2v43prcq9w6h
title: "S7: PDF scanning reads only page text, missing metadata, annotations, attachments and some layouts"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T08:20:26.897Z
updated_at: 2026-12-02T08:20:26.897Z
---
Security review S7 (records.py:781-815). Case G: a static author-supplied PDF with private text in /Title, /Subject, a Text annotation and an attached file, and a blank page, was promoted with exit 0. Also missed in Chrome-printed PDFs under pdftotext -layout: two-column text, a wrapped table cell, and line-end hyphenation (ligatures are caught). Edition PDFs are backed by their HTML and Markdown; author-supplied PDFs are not. Fix: scan metadata and XMP, annotations, outline titles, form values and attachments (recursively); treat a PDF with pages but no extractable text as not run; add a -raw pass and rejoin words split at line ends.
