# Spec Repository Template

What to copy into a repository that holds a Story Complete universe but does not vendor the engine.

## 1. Install the engine

The engine is a Python package, pinned to a released tag so that your machine and CI run byte-identical logic:

```
pip install "story-complete @ git+https://github.com/marc-gardiner/story-complete@v0.1.0"
```

This gives you three commands: `nsm-validate`, `nsm-context`, `nsm-serialize`. They operate on the `universes/` directory of whatever repository you are standing in.

Pin the tag. An unpinned engine means a node can validate clean on your machine and fail in CI, with no way to tell which one is lying.

## 2. Lay out the repo

```
your-spec-repo/
  universes/
    your-universe/
      characters/  locations/  objects/  scenes/  stories/  rules/  conditions/
  CLAUDE.md                       # from templates/spec-repo-CLAUDE.md
  AUTHORING-GUIDE.generated.md    # from docs/ in the engine repo, at your pinned version
  .claude/hooks/validate_node.py  # from this directory
  .git/hooks/pre-commit           # from this directory
```

## 3. Install the hooks

**Editor hook** — validates as Claude Code edits a node, and feeds blocking findings straight back into the session:

```
mkdir -p .claude/hooks
cp <engine>/templates/spec-repo/.claude/hooks/validate_node.py .claude/hooks/
```

Register it as a `PostToolUse` hook in `.claude/settings.json`.

**Pre-commit hook** — catches everything that did not come from Claude Code (hand edits, merges, bulk replacements):

```
cp <engine>/templates/spec-repo/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Both degrade gracefully: if the engine is not installed they say so and let you through, rather than silently doing nothing. A hook that quietly no-ops is worse than no hook — you spend an hour authoring in the belief that you are being checked.

## 4. Verify

```
nsm-validate --universe your-universe
```

Blocking findings must be fixed. Warnings are questions to answer — see the authoring runbook.

---

**Note on `nsm-validate --test`:** the regression fixtures ship inside the package, so you can prove your pinned engine behaves as released. Three golden fixtures will report `SKIP` — they assert against the engine repo's own reference universes, which are content, not engine, and are not shipped. That is expected.
