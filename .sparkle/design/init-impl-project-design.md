# Design — init-impl-project (implementation project scaffolding)

Approved 2026-11-13 in `/sparkle:spec`. The success criteria (SC-1 … SC-7) live in
`.sparkle/roadmap/init-impl-project.md`; this doc refers to them by id.

## Purpose

A developer starting an implementation project against a validated universe runs one command
instead of copying files by hand, and the project gets the spec export and a `CLAUDE.md` that
reads it. Today `docs/SETUP.md` § "Starting an Implementation Project" does this as two manual
steps; `docs/ROADMAP.md` (Ecosystem Integrations › Implementation Project Templates) lists the
script as open.

## What the conversation found

`nsm-context export` writes the **authoring view** (character state continuity, satisfiable world
state, graph gaps, schema quick reference: about 6 KB for three-pigs, no scene outcomes).
`templates/CLAUDE.md` says `story-spec/context.md` is "all nodes, all connections", tells sessions
to trace every claim to a node ID in it, and uses each scene's `## Expected Outcomes` as acceptance
criteria. That full graph is what `serialize` writes (about 170 KB JSON for three-pigs). So the
roadmap's three steps alone would scaffold a project whose `CLAUDE.md` promises a file it does not
get. Decision: write both files and correct the template (SC-1, SC-5).

## Approaches considered

1. **Thin repo-run script composing the existing functions in-process** — chosen. Smallest
   change; no packaging change; testable by calling a function; the engine's own error handling
   and exit codes come for free.
2. `nsm-context init` subcommand — rejected: `templates/` is not package data, so a pip-installed
   command could not find `templates/CLAUDE.md` without a packaging change (YAGNI).
3. Subprocess calls to `nsm-context` / `nsm-serialize` — rejected: slower, harder to test, and
   adds nothing the in-process calls do not already give.

## Facts agreed (for the spec writer)

- **Invocation:** `python tools/init_impl_project.py --universe <name> --output <dir>`, from a
  Story Complete checkout. File name uses an underscore like every other tool; the ROADMAP's
  hyphen is corrected when the item moves to CHANGELOG. No console script, no `pyproject.toml`
  change.
- **Shape:** `main()` (argparse) and `init_project(universe_name, output_dir) -> int`, which
  tests call directly.
- **Data flow:** resolve the universe directory with `resolve_universes_dir()` and check it
  exists, before any write. Then create `<dir>/story-spec/`, write `context.md` via
  `tools.nsm_context.export_context(..., fmt="md", output=...)` and `universe.json` via
  `tools.serialize.serialize_universe(..., output=...)`. Copy `templates/CLAUDE.md` with
  `shutil.copyfile` only when `<dir>/CLAUDE.md` is absent.
- **Persistence:** files on disk only: `<dir>/story-spec/context.md`,
  `<dir>/story-spec/universe.json`, `<dir>/CLAUDE.md`.
- **Success output:** the two engine lines (`<name>: context exported -> …`, `<name>: N nodes,
  M edges -> … [JSON valid]`), then either `CLAUDE.md written -> <path>` or
  `CLAUDE.md exists, left unchanged` (SC-3).
- **Re-run:** `story-spec/` is always rewritten (SETUP's "re-export when the spec changes");
  an existing `CLAUDE.md` is never overwritten (SC-3).
- **Errors:** root cannot be resolved → exit 2 with the engine's message; unknown universe →
  exit 1; both checked before the first write, so nothing is created under `<dir>` (SC-4).
  The output folder is created when missing.
- **Not in scope:** running the validator inside the tool; any change to `nsm_context.py` or
  `serialize.py`; `--path`, `--format` or other flags.
- **Docs:** `templates/CLAUDE.md` says what each `story-spec/` file holds (SC-5);
  `docs/SETUP.md` Steps 1–2 become the one command plus a line on what it writes; ROADMAP item
  removed, CHANGELOG entry added (SC-6).
- **Self-model:** `scene.implementation-project-initialized` (character.spec-author,
  object.authoring-context, follows_from scene.authoring-context-exported); `nsm-validate` on
  `universes/story-complete` gives no new ERROR and no higher WARN count (SC-7). No protected
  file is touched.
- **Verification:** `tests/test_init_impl_project.py` (tmp_path): happy path on three-pigs,
  kept `CLAUDE.md`, unknown universe writes nothing, re-run refreshes `story-spec/`, template
  copied byte-equal. Plus the Full Suite.
