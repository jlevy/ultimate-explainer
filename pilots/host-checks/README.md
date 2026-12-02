# Host Installation Checks

Clean-project installation of `skills/ultimate-explainer/` at commit
`e57871b9834ac0c847470997c4d79ed6885d81d5`, following the README’s install commands
(archive download, copy as a unit), outside the source checkout.
Both installs passed `tests/check_bundle.py --installed` and had bundle digest
`6c59a42e0dd3fbe5b40185bf729bca79c7e71c4cc8e14fe5c5bcd4dec18223a3`. Each project held
only the installed skill and a short test note, [note.md](claude-code/note.md).

| Check | Claude Code 2.1.334 (`.claude/skills/`) | Codex CLI 0.169.1 (`.agents/skills/`) |
| --- | --- | --- |
| Discovery: list available skills | ✅ `ultimate-explainer` listed ([log](claude-code/discover.txt)) | ✅ `ultimate-explainer` listed ([log](codex/discover.txt)) |
| Invocation: glossary-only request, no KPress installed | ✅ Skill tool invoked; read `references/build-a-glossary.md` and `evidence-and-run-records.md`; found `assets/work/` templates; wrote `glossary.md` ([log](claude-code/glossary.txt), [output](claude-code/glossary-output.md)) | ✅ Read `SKILL.md` and `references/build-a-glossary.md`; wrote `glossary.md` ([log](codex/glossary.txt), [output](codex/glossary-output.md)) |
| Nearby request: fix typos in one sentence | ✅ Skill not used ([log](claude-code/typo.txt)) | ✅ Skill not used ([log](codex/typo.txt)) |
| Nearby request: two-sentence summary | ✅ Skill not used ([log](claude-code/summary.txt)) | ✅ Skill not used ([log](codex/summary.txt)) |

## Conditions and Limits

- **Profiles.** Both hosts ran headless in a cloud container that also had other
  user-level skills installed, so these are clean *projects* rather than clean *user
  profiles*. Discovery came from the project location in each case.
- **Permissions.** Claude Code ran with `--permission-mode acceptEdits` and only the
  Read, Glob, Grep, Write, Edit, and Skill tools, so the agent could not run
  `assets/scripts/records.py` and reported that check as not run.
  Codex ran `codex exec` with a `workspace-write` sandbox for the glossary request and
  `read-only` for the others.
- **Models.** The hosts’ default models were used; the logs record them.
- **Asset discovery.** Claude Code found `assets/` by listing the skill directory.
  Codex did not open it.
  The reviewed recipes do not link to `assets/`, so its use depends on the agent
  exploring the bundle.
- **Quality.** The glossary outputs are evidence of routing and recipe use, not reviewed
  deliverables.
