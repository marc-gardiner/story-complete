---
version: next
status: complete
priority: medium
created: 2026-11-13
success_criteria:
  - SC-1: `python tools/init_impl_project.py --universe <name> --output <dir>` creates `<dir>/story-spec/context.md` (authoring export) and `<dir>/story-spec/universe.json` (every node and edge) and exits 0
  - SC-2: The same run puts `templates/CLAUDE.md` at `<dir>/CLAUDE.md`, byte-for-byte, when no CLAUDE.md is there
  - SC-3: When `<dir>/CLAUDE.md` already exists it is left unchanged, story-spec/ is still rewritten, and the output says the file was kept
  - SC-4: An unknown universe or an unresolvable universe root exits non-zero with the engine's message and creates no file or folder under `<dir>`
  - SC-5: `templates/CLAUDE.md` says what each story-spec/ file holds — node IDs and Expected Outcomes in universe.json, character state and gaps in context.md
  - SC-6: `docs/SETUP.md` § "Starting an Implementation Project" shows the one command in place of the manual export and copy steps; the ROADMAP item is removed and CHANGELOG records the tool
  - SC-7: The self-model has `scene.implementation-project-initialized`, and `nsm-validate` on universes/story-complete gives no new ERROR and no higher WARN count
max_parallel: 1
tasks:
  - slug: init-impl-project
    type: feat
    goal: `python tools/init_impl_project.py --universe <name> --output <dir>` writes story-spec/context.md and story-spec/universe.json, installs templates/CLAUDE.md when absent, and the docs and self-model describe the tool
    covers: [SC-1, SC-2, SC-3, SC-4, SC-5, SC-6, SC-7]
    blocked_by: []
    steps: [spec, build, tests-first, verifier, standards, adversarial, verify, close]
    dropped: []
    model: sonnet
    effort: high
    est_context_tokens: 150000
    files: [tools/init_impl_project.py, tests/test_init_impl_project.py, templates/CLAUDE.md, docs/SETUP.md, docs/ROADMAP.md, docs/CHANGELOG.md, universes/story-complete/scenes/scene.implementation-project-initialized.md, universes/story-complete/objects/object.authoring-context.md, universes/story-complete/README.md]
    measured_tokens: 132208
    dependents: 63
    covering_tests: 15
    design_questions: 0
---

# Implementation project scaffolding

One command sets up an implementation project against a validated universe: it writes the
spec export (`story-spec/context.md`, the authoring view, and `story-spec/universe.json`, every
node and edge) and installs `templates/CLAUDE.md` when the project has none. It replaces the
manual steps in `docs/SETUP.md` § "Starting an Implementation Project" and closes the
ROADMAP item under Ecosystem Integrations › Implementation Project Templates. Design:
`.sparkle/design/init-impl-project-design.md`.
