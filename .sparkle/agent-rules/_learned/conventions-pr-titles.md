---
derived_from: [init-impl-project]
evidence_count: 1
last_validated: 2026-11-13
kind: checkable
kind_reason: reads the PR title against the type and scope list in CLAUDE.md § Git Commit Conventions and the scopes of recent merged PR titles
globs: ["**/*"]
topics: ["pull request"]
priority: low
auto_generated: true
---

# PR titles use the project's commit conventions and vocabulary

- A PR title uses this project's commit conventions and vocabulary: Conventional Commits `type(scope): summary`, with `type` from the project's list (feat, fix, docs, test, refactor, risk, chore), `scope` taken from the scopes the project already uses (CLAUDE.md § Git Commit Conventions and recent merged PR titles: validator, hooks, ci, continuity, deps, the node types), and the summary in the domain's canonical terms (`nsm/meta.domain-vocabulary.yaml`); never a scope the project has never used, such as `tools` in #198.
