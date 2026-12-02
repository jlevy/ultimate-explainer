---
type: is
id: is-01m8txkjkxr1g07x7xkfws5efe
title: Edition ships fonts without their license files, and omits KPress's own LICENSE and NOTICE
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T08:23:15.324Z
updated_at: 2026-12-02T08:23:15.324Z
---
Pilot gap G-P7-3. build.py copies a fixed KPRESS_LICENSES list, so the built edition ships the planetaire-mono fonts WITHOUT planetaire-mono.txt and omits _kpress/licenses/LICENSE and NOTICE.txt, which the adopter's live edition (built by its own builder) does ship. Redistributing fonts without their license text is a license-compliance defect in every edition the skill publishes. Fix: derive the license set from the fonts and assets actually copied (the KPress distribution's RECORD lists them), and add a check.py rule that every shipped font has its license file.
