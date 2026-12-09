# Domain Docs

## Before exploring, read these

- `CONTEXT.md` at the repo root for domain terminology.
- ADRs in `docs/adr/` that touch the area you are about to work in.

If a file or directory is absent, proceed silently. The `/domain-modeling` skill, also reached through `/grill-with-docs` and `/improve-codebase-architecture`, creates domain docs lazily when terms or decisions are resolved.

## Use the glossary's vocabulary

Use terms as defined in `CONTEXT.md` in issue titles, refactor proposals, hypotheses, and test names. Respect the glossary's avoided synonyms.

If a needed concept is missing, reconsider whether it is already covered by an existing term; otherwise note the gap for `/domain-modeling`.

## Flag ADR conflicts

If a proposal contradicts an existing ADR, identify the ADR and explain why the decision may need revisiting. Surface the conflict before proceeding with a contradictory change.
