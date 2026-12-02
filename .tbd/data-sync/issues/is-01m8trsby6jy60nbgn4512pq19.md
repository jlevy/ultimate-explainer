---
type: is
id: is-01m8trsby6jy60nbgn4512pq19
title: "Pilot 3: port the skill-built edition back to jlevy/thinking (needs owner push authorization)"
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T06:59:02.214Z
updated_at: 2026-12-02T06:59:02.214Z
---
Switch the exploration's authority from the root glossary.yaml to work/, add edition.yaml, make pages.yml compatible with the skill's output layout (it currently asserts index.html does NOT exist), install the skill with .flowmarkignore lines, and regenerate web/ while preserving every published URL and anchor from v0.1.4. Any change under explorations/homotopical-encryption/web/** on thinking main triggers the public Publish Explorations deploy, so this needs explicit owner authorization; this session has read-only access to jlevy/thinking.
