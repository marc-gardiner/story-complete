# Project Configuration

`.sparkle/sparkle-config.md` holds **machine-config only** — settings sparkle reads for routing and automation.

## Sparkle

This section is auto-managed by `/sparkle:ignite`. Do not edit manually.

- **Sparkle Version**: 19.28.0
- **Initialized**: 2026-11-09
- **Last Updated**: 2026-11-09

## Git & Branching (v2)

Read by every sparkle command for branch routing and protected-branch enforcement (see `context/branch-routing.md`).

```yaml
metadata_branch: main
protected_branches: [main]
pr_target: main
close_strategy: push-and-pr
worktree_root: ~/sparkle-wt/story-complete/
```

## Team

team:
  # <git-email>: <friendly first name> — self-populating; see
  # context/branch-routing.md § Team Roster. Do not collect the full team here.
  marc.andrew.gardiner@gmail.com: marc-a-gardiner

## E2E

- **default_sections**: happy,mobile
- **default_skip_ux_check**: false
- **default_environment**: dev
- **artifact_git_policy**: ignore

## Story Complete

Opt-in spec gate (ROADMAP.md Phase 18a). Empty or absent means off.

- **universe_path**: universes/story-complete

## Scout

- **context_budget_sonnet**: 400000
- **context_budget_opus**: 400000
