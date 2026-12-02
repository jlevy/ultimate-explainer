---
type: is
id: is-01m8txkjxa0ccyf4pxneft9w01
title: Approved data files are published verbatim, leaking local machine paths
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T08:23:15.626Z
updated_at: 2026-12-02T08:23:15.626Z
---
Pilot gap G-P7-5. Approved data files are copied byte for byte. The pilot's published data/glossary.yaml carries the local path /home/user/ue-pilot/tools/convert_glossary.py (from a provenance comment) and a schema binding that does not resolve under data/. Local paths can reveal usernames and machine layout. Nothing checks for them. Fix: a check.py rule flagging absolute local paths (/home/, /Users/, C:\\, /tmp/) in published text files, and either rewrite or validate schema bindings in data/ so they resolve in the published tree.
