---
derived_from: [init-impl-project]
evidence_count: 1
last_validated: 2026-11-13
kind: checkable
kind_reason: reads the PR title's type and scope against CLAUDE.md § Git Commit Conventions and the scopes in git log on main
globs: ["**/*"]
topics: ["pull request"]
priority: low
auto_generated: true
---

# PR titles use the project's commit conventions and vocabulary

- A PR title uses this project's commit conventions and vocabulary: Conventional Commits `type(scope): summary`, with `type` from the project's list (feat, fix, docs, test, refactor, risk, chore), `scope` and subject pattern taken from what the project already uses (CLAUDE.md § Git Commit Conventions and `git log --format=%s` on main, not only PR titles: a new tool is `feat(tools): add <tool> — <what it does>`), and the summary in the domain's canonical terms (`nsm/meta.domain-vocabulary.yaml`); never a coined scope or a workflow's own label.
