---
type: is
id: is-01m8trt43pqg1j3rdavdm5scy1
title: "Evidence provenance: upstream-inspected status and a replay/check record with scope"
kind: feature
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T06:59:26.966Z
updated_at: 2026-12-02T06:59:26.966Z
---
Pilot gaps G6-G7. evidence_status offers only formally-checked (requires role: check) or source-reported; nothing can say 'upstream CI succeeded at this exact revision; inspected, not rerun'. Add a provenance field (checked_by: this-run|upstream|third-party) or role upstream-check, plus an inspected-upstream-run method, and records.py rules so formally-checked and reproduced must name who ran the check. records.py accepts 'reproduced' with one check item even when the check covers only a finite instance - a mechanical import marked 9 claims reproduced from bounded replays that do not exercise the codecs. Add a check/replay record (command, interpreter, inputs, output sha256, expected values, exclusions, runner, revision) and require limits when its scope is narrower than the claim.
