---
title: Unresolved Questions
softschema:
  contract: ultimate_explainer:ClarificationRegister/v1
  schema: schemas/clarifications.schema.yaml
  envelope: clarifications
  status: enforced
clarifications:
  items:
    - id: Q-007
      kind: clarification-needed
      state: open
      snapshot: source-demo-v1
      affects: [claim-api-order]
      evidence_checked: [src-sort-entry, doc-api-contract]
      question: Is preserving input order for tied keys part of the public API?
      consequence: Determines whether the guide can promise stable ordering.
      blocks: [claim-api-order]
      reader_note: The example preserves the input order of ties. The API guarantee is unresolved.
      reader_note_approved: true
---
# Unresolved Questions

The example covers the observed ordering. The API contract leaves the guarantee open.
This register is private working material and never ships in an edition.
