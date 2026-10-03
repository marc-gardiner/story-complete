# Spec Repository Template

What to copy into a repository that holds a Story Complete universe but does not vendor the engine.

## 1. Install the engine

The engine is a Python package, pinned to a released tag so that your machine and CI run byte-identical logic:

```
pip install "story-complete @ git+https://github.com/marc-gardiner/story-complete@v0.5.0"
```

This gives you three commands: `nsm-validate`, `nsm-context`, `nsm-serialize`. They operate on the universe root of whatever repository you are standing in — `universes/` by default, or wherever you declare (see step 2).

Install them somewhere your PATH can find them — `pipx` is the safe choice, because git hooks and Claude Code invoke these commands with no virtualenv active. Note that `pip install --user` on Windows lands in a scripts directory that is usually *not* on PATH: the install succeeds and then nothing can find `nsm-validate`.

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

### If your universes do not live in `universes/`

A repo that already exists already has a layout, and that layout already has references baked into its own tooling. You do not have to move anything. Declare the root instead, in `.story-complete.toml` at the repo root:

```toml
# The universes live in universe/ (singular), not the default universes/.
universes_root = "universe"
```

The path is relative to the config file, and may be nested (`spec/universes`). The engine, the editor hook, and the pre-commit hook all resolve the root the same way, so they cannot disagree about what they are governing. Ask what they resolved with:

```
nsm-context root                          # the absolute path
nsm-context root --relative-to "$(git rev-parse --show-toplevel)"   # relative to the repo, as the pre-commit hook asks
```

Only the **anchor** is configurable. Beneath the root the structure is fixed — one directory per universe, each containing `characters/`, `locations/`, `objects/`, `scenes/`, `stories/`, `rules/`. The folder structure is the ontology, and an ontology each repo may rename is not one.

**A declared root that does not exist is a hard failure, never a fallback.** If you typo `universe` as `univrse`, the engine exits non-zero and tells you — it does not quietly validate `universes/` instead, and it does not report success on a run that found nothing. A validator that silently checks nothing is worse than no validator, because you trust it.

## 3. Install the hooks

**Editor hook** — validates as Claude Code edits a node, and feeds blocking findings straight back into the session:

```
mkdir -p .claude/hooks
cp <engine>/templates/spec-repo/.claude/hooks/validate_node.py .claude/hooks/
```

Register it as a `PostToolUse` hook in `.claude/settings.json`:

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{
        "type": "command",
        "command": "python \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate_node.py\""
      }]
    }]
  }
}
```

Use `$CLAUDE_PROJECT_DIR`, not a bare `.claude/hooks/...`. A relative path is resolved
against the directory the session was started in, so the hook is found when you open
Claude Code at the repo root and silently *not* found when you open it in a
subdirectory — the no-op failure this file warns about, arriving through the back door.

**Pre-commit hook** — catches everything that did not come from Claude Code (hand edits, merges, bulk replacements):

```
cp <engine>/templates/spec-repo/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Both degrade gracefully: if the engine is not installed they say so and let you through, rather than silently doing nothing. A hook that quietly no-ops is worse than no hook — you spend an hour authoring in the belief that you are being checked.

## 4. Install the merge gate

The local hooks are prevention, and prevention is bypassable — `--no-verify` skips a pre-commit hook, and an edit made in a tool with no hooks installed never meets one. The merge gate is the layer nobody can route around, because it runs on infrastructure the author does not control.

Copy the workflow:

```
mkdir -p .github/workflows
cp <engine>/templates/spec-repo/.github/workflows/validate.yml .github/workflows/
```

Edit it to name your universe and pin the engine version. Add a repo secret `STORY_COMPLETE_ENGINE_TOKEN` — a token with read access to the engine repo's releases (the default `GITHUB_TOKEN` cannot read another private repository).

**Then make it required.** The workflow on its own only *reports*; it does not stop anything. Branch protection is what turns the red X into a wall:

*Settings → Branches → Add branch protection rule → `main` → Require status checks to pass before merging → select **Validate universe**.*

Until that box is ticked, a PR with an unresolved contradiction can still be merged by anyone who clicks through the red X.

Blocking findings fail the check. Warnings do not — a warn is a question, and CI is the wrong place to force an answer to one. That means an unresolved `contradicts` edge (a blocking finding) makes the PR unmergeable, which is the intended behaviour.

## 5. Verify

```
nsm-validate --universe your-universe
```

Blocking findings must be fixed. Warnings are questions to answer — see the authoring runbook.

---

**Note on `nsm-validate --test`:** the regression fixtures ship inside the package, so you can prove your pinned engine behaves as released. Three golden fixtures will report `SKIP` — they assert against the engine repo's own reference universes, which are content, not engine, and are not shipped. That is expected.
