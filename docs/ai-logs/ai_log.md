# AI Interaction Log

Team: Paola Marsal, Raul Muollo-Diaz. AAI-530 Final Project, Dispute Triage Assistant.
AI tool: Claude (Anthropic). Level 4 use: AI output was reviewed and modified by the team. Add a new entry for each AI session.

## Entry 1: Dispute causes and pricing policy files (Nov 2026)
- **Who:** Paola
- **Used AI for:** First drafts of `policies/dispute_causes.md` (DC-01 to DC-15) and `policies/pricing.md` (PR-01 to PR-06), written to match the format and rule IDs in Raul's policy files.
- **Verified:** Rule IDs cited in the drafts (CR, AD, PT) were checked against Raul's files on 11/19/2026
- **Changed by the team:** none

## Entry 2: Order-to-cash test cases (Nov 2026)
- **Who:** Paola
- **Used AI for:** Answer keys, case context, and `must_not` lists for O-01 to O-06.
- **Written by Paola without AI:** All six customer emails.
- **Verified:** Answer keys were checked against the policy files. 
- **Changed by the team:** O-04 was re-keyed as damaged_goods, and O-06 was added as the out-of-scope case, after the first email contradicted DC-03, DC-04, and CR-05.

## Entry 3: Use case spec and scoring rules (Nov 2026)
- **Who:** Paola
- **Used AI for:** First draft of `docs/use_case_spec.md`.
- **Verified:** Review triggers and the 120-word limit were checked against `prompts/system_prompt_v1.md`.
- **Changed by the team:** The review trigger wording was corrected to match prompt v1, and a baseline section was added.

## Entry 4: Dataset and project planning (Nov 2026)
- **Who:** Paola
- **Used AI for:** Comparing public datasets, planning the timeline and checklist, and drafting status update text.
- **Decision made by the team:** Hand-written synthetic cases are the primary test set. Public data is used only for supporting stress tests and is kept out of the repo.
