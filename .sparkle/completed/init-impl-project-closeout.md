# Close-out: One command starts an implementation project

## Metadata
- Task: init-impl-project
- Feature: init-impl-project
- Started: 2026-11-13
- Completed: 2026-11-13
- Models: claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5
- Tokens used: 62124750 (uncached input 795, cache read 59892665, cache write 1838203, output 393087)
- Peak context: 367091
- Scout estimate: 150000 (peak context 2.45x the estimate)
- Scout measured: 132208
- Tokens source: sessions 6a38e257-9b41-4ed3-b1db-6867898bf48a (this session: 6a38e257-9b41-4ed3-b1db-6867898bf48a); not found: none. Counts the sessions in this clone that dispatched an agent for this task, plus this session up to now. Another clone's sessions are not counted, and a session that also worked on another task counts in full here.

## Summary
Starting an implementation project against a validated universe used to take two manual steps in
`docs/SETUP.md`: export the context, then copy `templates/CLAUDE.md`. Those steps also gave the
project a `CLAUDE.md` that promised "all nodes, all connections" in a file that holds only the
authoring view. Now `python tools/init_impl_project.py --universe <name> --output <dir>` writes
both spec files (`story-spec/context.md`, the authoring view, and `story-spec/universe.json`, every
node and edge), installs `CLAUDE.md` only when the project has none, and the template says what
each file holds.

## Requirements
### Original Requirements
- One repo-run command that composes the engine's own export and serializer in-process
- Both checks (universe root, universe name) run before the first write
- An existing `CLAUDE.md` is never overwritten; `story-spec/` is always rewritten

### Success Criteria
- [✓] SC-1 — both files written, exit 0 (verify AC-HAPPY-1, AC-VERIFY-1)
- [✓] SC-2 — template copied byte-for-byte when absent (AC-HAPPY-1)
- [✓] SC-3 — existing `CLAUDE.md` kept and reported; story-spec/ rewritten (AC-HAPPY-2, AC-HAPPY-3)
- [✓] SC-4 — unknown universe exit 1, unresolvable root exit 2, nothing written (AC-ERROR-1, AC-ERROR-2)
- [✓] SC-5 — `templates/CLAUDE.md` names both files and what each holds
- [✓] SC-6 — SETUP shows the one command; ROADMAP item moved to CHANGELOG
- [✓] SC-7 — `scene.implementation-project-initialized` added; self-model 0 ERROR, 14 WARN (baseline 14)

## Implementation
### Approach
A thin script, `tools/init_impl_project.py`: `main()` parses the two flags and exits with
`init_project(universe_name, output_dir)`. That function resolves the universe root at call time,
checks the name is exactly one of the root's folders, then creates `story-spec/`, calls
`export_context` and `serialize_universe`, and copies the template when `CLAUDE.md` is absent.

### Key Components
1. **The tool**
   - Purpose: one command for the setup; exit 2 for a root error, exit 1 for an unknown universe
   - Files: `tools/init_impl_project.py`, `tests/test_init_impl_project.py` (31 tests)
2. **Docs**
   - Purpose: the template and SETUP tell the truth about the two spec files
   - Files: `templates/CLAUDE.md`, `docs/SETUP.md`, `docs/ROADMAP.md`, `docs/CHANGELOG.md`
3. **Self-model**
   - Purpose: the capability is specced in Story Complete's own universe
   - Files: `universes/story-complete/scenes/scene.implementation-project-initialized.md`,
     `universes/story-complete/objects/object.authoring-context.md`, `universes/story-complete/README.md`

### Design Decisions
In-process composition of the engine (not a subprocess, not an `nsm-context` subcommand, which could
not find `templates/` once pip-installed). The universe name must match a root folder exactly, so
`""`, `"."`, a trailing space and `three-pigs/` are refused (two defects found by the adversarial
step, fixed in build).

Reference: `.sparkle/design/init-impl-project-design.md` (on `main`)

## Testing
- Unit tests: 31 added (`tests/test_init_impl_project.py`), 9 of them kept from the adversarial step
- Integration tests: the subprocess cases in the same file; verify ran the real command for 8 criteria
- All tests passing: ✅ (full suite 949 passed, 133 fixtures)

## Files Changed
- `tools/init_impl_project.py` - new: the command
- `tests/test_init_impl_project.py` - new: its tests
- `templates/CLAUDE.md` - says what each `story-spec/` file holds
- `docs/SETUP.md` - the one command replaces Steps 1–2; `universe.json` row added
- `docs/ROADMAP.md` - item removed
- `docs/CHANGELOG.md` - new top entry
- `universes/story-complete/scenes/scene.implementation-project-initialized.md` - new self-model scene
- `universes/story-complete/objects/object.authoring-context.md` - links the scene
- `universes/story-complete/README.md` - lists the scene

## Lessons Learned
Accept a user-given name only when it equals a child folder's name; joining it onto the root and
calling `is_dir()` let `""`, `"."` and, on Windows, a trailing space through.

Reference: `.sparkle/reflection/init-impl-project-capture.md`

## References
- Capture: `.sparkle/reflection/init-impl-project-capture.md`
- Verify report: `.sparkle/e2e/e2e-init-impl-project.md`
- Design: `.sparkle/design/init-impl-project-design.md`

## Follow-up
- `.sparkle/roadmap/harden-init-impl-project.md` (proposed): a write failure after the checks; `CLAUDE.md` as a folder
- E2E-MIN-01 (Minor): the engine's root-error em dash garbles when stderr is a file on Windows
