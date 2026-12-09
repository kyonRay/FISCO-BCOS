## Pull request review

Before opening a FISCO-BCOS pull request, self-review the complete diff from the target branch's merge base to the proposed PR head. Use the `fisco-bcos-review` skill when available. Resolve must-fix findings and re-review the resulting diff before opening the PR. Standalone commits can proceed without this review.

## Issue tracker

Before ticket operations, read `docs/agents/issue-tracker.md`.

## Domain docs

Before codebase exploration, read `docs/agents/domain.md`.

## Implementation principles

- Prefer the smallest change that reuses existing code, execution environments, and configuration sources. Avoid parallel configuration copies and unnecessary abstractions.
- Establish ownership before choosing a smart pointer. Prefer values or borrowed references for non-owning access, and `unique_ptr` for exclusive dynamic ownership. Use `shared_ptr` only when independent owners must extend the same object's lifetime; account for its atomic reference-counting overhead.
