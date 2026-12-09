# Issue tracker: Local Markdown

Issues and specs for this repo live as Markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`.
- Specs live at `.scratch/<feature-slug>/spec.md`.
- Assign the next issue number within the feature. Preserve existing ticket identifiers and paths.
- Check new tickets with `python3 tools/.ci/check_local_issues.py --new <path>`. The same command's `--labels` option lists the allowed triage values.
- Append comments and conversation history under `## Comments`.
- For work covered by `.scratch/three-lanes-gap/README.md`, read that board first: it owns current status, priority, and dependencies. Ticket files hold acceptance details and historical evidence. Keep the board and ticket consistent when updating that work.
- Visual overview & dependency map: `.scratch/three-lanes-gap/progress-map.html` is a standalone offline HTML page backed by an embedded `<script id="roadmap-data" type="application/json">` block. When updating task or PR status on `.scratch/three-lanes-gap/README.md`, update only that `#roadmap-data` JSON block (no CSS/JS edits needed) so every agent shares the same visual snapshot.

## When a skill says "publish to the issue tracker"

Create the spec or individual ticket file at the path above. Publishing means saving locally; GitHub issue creation is a separate, explicitly requested action.

## When a skill says "fetch the relevant ticket"

Read the referenced file. Resolve a local ID within its feature directory or board; if it is ambiguous across features, ask for the feature or path.

## Wayfinding operations

Used by `/wayfinder`. The map is a file with one child file per ticket.

- **Map**: `.scratch/<effort>/map.md`, containing Notes / Decisions-so-far / Fog.
- **Child ticket**: Put the question in the ticket body. The issue checker validates the metadata.
- **Blocking**: a `Blocked by: NN, NN` line near the top, or `Blocked by: None`. A ticket is unblocked when every listed blocker is `resolved`.
- **Frontier**: scan the effort's tickets for `Status: open` with no unresolved blockers; first by number wins.
- **Claim**: set `Status: claimed` and save before starting work.
- **Resolve**: append the answer under `## Answer`, set `Status: resolved`, then append a gist and link to Decisions-so-far in `map.md`.
