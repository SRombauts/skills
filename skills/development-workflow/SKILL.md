---
name: development-workflow
description: Use when planning or implementing changes in a Git repository, creating commits, splitting a diff into commits, or organizing a commit series.
---

# Development workflow

Follow project conventions and reuse existing patterns.
Aim for the smallest complete change per commit.

- **One concern.** Split changes a reviewer could accept or reject separately,
  even within one file. Keep unrelated cleanup out.
- **Atomic.** Include the tests, configuration and documentation the change
  needs. Each commit should build and pass its checks without later fixes.
- **Tell the story.** Plan the commit sequence upfront. Put prerequisites
  first. Commit preparatory refactoring separately when useful on its own.
  Draft subjects that explain the progression from oldest to newest.

For bug fixes, add a regression test when practical. Verify it fails for the
expected reason before the fix and passes afterwards.

Before each commit, inspect the staged diff for unrelated edits and missing
dependencies. Run relevant checks against the staged snapshot without
disturbing unrelated work.

After each commit, give a fresh, read-only subagent the commit SHA, its purpose
and the original request. Have it review the diff against its parent for
correctness, scope, missing tests and dependencies on later changes.
Wait for the review. Verify findings and fix confirmed issues.
Amend your own unpublished commits. Have fixes re-reviewed before
moving to the next commit.

Finally, review the commit sequence and full diff against the original request.
Check for omissions, unintended changes and unnecessary complexity.
