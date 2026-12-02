---
type: is
id: is-01m8tr1mn8fhzye066dkg1rg87
title: Nearby-request and narrow-recipe host checks do not demonstrate what they claim
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:04.712Z
updated_at: 2026-12-02T06:46:04.712Z
---
Review D (PR #5). Two rows of the host-check matrix are marked passing on evidence that does not support them.

Nearby request (README.md:14-15; claude-code/{typo,summary}.txt, codex/{typo,summary}.txt): the requirement is that a nearby request is ROUTED TO A SMALLER SKILL (handoff L138, bead ue-vmnu). The logs only show that ultimate-explainer did not trigger - both Claude Code logs record 'Skill invocations: []' even though smaller skills such as anthropic-skills:pdf were installed. Nothing was routed anywhere. The probes were also far from the trigger boundary (a one-sentence typo fix, a two-sentence summary) and the prompts were not recorded, so 'nearby' cannot be judged.

Narrow recipe (README.md:13): marked passing, but neither host produced validated records that were kept. Claude Code wrote sources.yaml and glossary.yaml into a session scratchpad that is now lost, and its records.py check never ran because Bash was not permitted (glossary.txt:5,10). Codex wrote no records at all and never opened assets/. Spec: plan L1077 (a glossary-only request produces the cited glossary and its records) and L1063 (payload checks ran and passed).

Also: codex/glossary-output.md cites a Vitter (1985) URL with a page anchor in 8 of 9 entries and the Codex final message claims the entries were checked against the paper, but the recorded commands contain no fetch and the run used a workspace-write sandbox. Either substantiate the fetch or mark the citations unverified (handoff L148: distinguish a resolving URL from an evidentiary match).
