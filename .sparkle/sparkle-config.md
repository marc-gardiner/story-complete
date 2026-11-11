# Project Configuration

## Sparkle

This section is auto-managed by `/sparkle:ignite`. Do not edit manually.

- **Sparkle Version**: 20.0.1
- **Initialized**: 2026-11-11
- **Last Updated**: 2026-11-11

## Git & Branching (v2)

Read by every sparkle command for branch routing and protected-branch enforcement (see `context/branch-routing.md`).

```yaml
metadata_branch: main
protected_branches: [main]
pr_target: main
close_strategy: push-and-pr
worktree_root: ~/sparkle-wt/<repo-slug>/
```

## Story Complete

Opt-in spec gate. Set, `/sparkle:build` refuses to start until the universe exists and
`nsm-validate` is installed, and every build phase runs `nsm-validate --path <universe_path>`.

- **universe_path**: universes/story-complete
