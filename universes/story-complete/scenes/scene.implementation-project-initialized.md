```json
{
  "id": "scene.implementation-project-initialized",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.serialized-output",
  "object": "object.authoring-context",
  "scene_type": "threshold",
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    {
      "source": "object.nsm-validator",
      "outcome": "validation-passed"
    }
  ],
  "character_state": {
    "emotional": "interested",
    "expectation": "One command will set up the implementation project: the spec export and a CLAUDE.md that tells sessions the truth about the files it points at",
    "fear": "The command will overwrite a CLAUDE.md the project has already customised, or leave the implementation sessions reading a summary when they were promised the whole graph"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "The implementation project has the full spec beside it and a CLAUDE.md that says what each file holds — without the author copying files by hand or remembering which export goes where"
  },
  "world_change": [
    {
      "id": "implementation-project-initialized",
      "description": "<dir>/story-spec/context.md (the authoring view) and <dir>/story-spec/universe.json (every node and edge) exist, and <dir>/CLAUDE.md exists: installed from templates/CLAUDE.md when the project had none, otherwise left as it was",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.implementation-project-initialized/o1",
      "outcome": "**Both spec files are written** — the command exits 0; `story-spec/context.md` is the authoring export and `story-spec/universe.json` holds every node and edge, each non-empty and each the right export (not one export written into both)."
    },
    {
      "id": "scene.implementation-project-initialized/o2",
      "outcome": "**A project with no CLAUDE.md gets the template, byte for byte** — `<dir>/CLAUDE.md` is identical to `templates/CLAUDE.md` and the output says it was written."
    },
    {
      "id": "scene.implementation-project-initialized/o3",
      "outcome": "**A project with a CLAUDE.md keeps it** — the existing file is unchanged, `story-spec/` is still rewritten, and the output says the file was left unchanged."
    },
    {
      "id": "scene.implementation-project-initialized/o4",
      "outcome": "**A failed call writes nothing** — an unknown universe exits 1 and an unresolvable universe root exits 2, each with the engine's message and no traceback, and no file or folder is created under the output directory."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.authoring-context-exported"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: Implementation Project Initialized

## Setup

The universe has passed validation. {{character.name}} is about to start an implementation project against it: a separate repository where the product will be built from the spec. The spec stays upstream and is read-only to that project.

They run, from the Story Complete checkout:

`python tools/init_impl_project.py --universe {name} --output path/to/impl-project`

The output directory may not exist yet, may hold other project files, and may already have a `CLAUDE.md` of its own.

## The Interaction

The tool resolves the universe root and checks that the named universe is there. Only then does it create `story-spec/` under the output directory. It writes `story-spec/context.md` with the authoring export (character state continuity, satisfiable world state, graph gaps, schema quick reference) and `story-spec/universe.json` with the serialized universe (every node with its header and prose sections, and every edge). Both come from the engine's own exporters, called in-process; the tool runs no validator and makes no model call.

Last, it looks for `CLAUDE.md` in the output directory. When there is none, it copies `templates/CLAUDE.md` there unchanged. When there is one, it leaves it alone.

The terminal reports one line per artefact: `{name}: context exported -> .../story-spec/context.md (5.7 KB)`, then `{name}: 17 nodes, 91 edges -> .../story-spec/universe.json (166.2 KB) [JSON valid]`, then either `CLAUDE.md written -> .../CLAUDE.md` or `CLAUDE.md exists, left unchanged`.

Running it again later is how the project picks up a changed spec: `story-spec/` is rewritten, `CLAUDE.md` is not.

## Expected Outcomes

- **Both spec files are written** — the command exits 0; `story-spec/context.md` is the authoring export and `story-spec/universe.json` holds every node and edge, each non-empty and each the right export (not one export written into both).
- **A project with no CLAUDE.md gets the template, byte for byte** — `<dir>/CLAUDE.md` is identical to `templates/CLAUDE.md` and the output says it was written.
- **A project with a CLAUDE.md keeps it** — the existing file is unchanged, `story-spec/` is still rewritten, and the output says the file was left unchanged.
- **A failed call writes nothing** — an unknown universe exits 1 and an unresolvable universe root exits 2, each with the engine's message and no traceback, and no file or folder is created under the output directory.

## When It Goes Wrong

**The universe name is not a directory under the root.** The tool prints `Error: universe directory not found: <path>` and exits 1. Nothing is created, including the output directory, so a typo in `--universe` leaves no half-built project to clean up.

**The repository's root configuration is broken.** `.story-complete.toml` declares a `universes_root` that does not exist. The tool prints the engine's message and exits 2, the code reserved for "the root could not be resolved". It does not fall back to a default root and does not write anything.

**The author expected a customised CLAUDE.md to be refreshed.** The tool never overwrites an existing `CLAUDE.md`, so changes to `templates/CLAUDE.md` do not reach a project that already has one. The output says `CLAUDE.md exists, left unchanged`; to take the new template, the author removes or merges the file by hand.

**Implementation sessions run against a stale `story-spec/`.** The export is a copy taken at one moment. When the universe changes and the command is not re-run, sessions build against the old spec and cite node IDs that may have changed. The author re-runs the same command after each merged spec change and commits the refreshed files.

## World Change

After this scene, `story-spec/context.md` and `story-spec/universe.json` exist in the implementation project and `CLAUDE.md` is in place. `implementation-project-initialized` is produced. Implementation sessions can start from the authoring view and look up any node ID and its expected outcomes in the full graph.

## Connections

This scene follows from `scene.authoring-context-exported`. It reuses that scene's export for the authoring view, adds the serialized graph beside it, and hands both to a project that builds from the spec rather than authors it.
