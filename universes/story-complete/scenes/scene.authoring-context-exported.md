```json
{
  "id": "scene.authoring-context-exported",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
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
    "expectation": "The context export will show exactly where the universe stands \u2014 what character states have been established, what world states are satisfiable, and which gaps need filling next",
    "fear": "The output will be too large to inject, or will miss the gaps that actually matter for the next authoring session"
  },
  "character_state_after": {
    "emotional": "content",
    "shift": "The authoring agent now has a complete picture of the universe's current state: where characters left off emotionally, which preconditions are already satisfiable, and what to author next \u2014 without having to read 30 individual node files"
  },
  "world_change": [
    {
      "id": "context-exported",
      "description": "universes/{name}/{name}.context.md (or .json) exists: character state continuity map, satisfiable world state, graph gap analysis, and schema quick reference",
      "outcome_type": "state-change"
    },
    {
      "id": "gaps-surfaced",
      "description": "the authoring agent has a classified list of graph gaps: stub nodes, scenes without world_change, prose preconditions, isolated stories, and orphaned scenes",
      "outcome_type": "explanation"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.authoring-context-exported/o1",
      "outcome": "**The context file is produced without error** \u2014 the command exits 0; the file exists and is non-empty."
    },
    {
      "id": "scene.authoring-context-exported/o2",
      "outcome": "**Section 1 contains an entry for every character who appears in at least one non-stub scene** \u2014 no character is silently omitted."
    },
    {
      "id": "scene.authoring-context-exported/o3",
      "outcome": "**Section 2 contains every world_change entry from every non-stub scene** \u2014 a typed precondition referencing any listed pair will satisfy Pass 3."
    },
    {
      "id": "scene.authoring-context-exported/o4",
      "outcome": "**Section 3 lists every stub node referenced by a non-stub node** \u2014 the gap list is complete relative to the current universe."
    },
    {
      "id": "scene.authoring-context-exported/o5",
      "outcome": "**The output is sized for system prompt injection** \u2014 a medium universe (8\u201312 scenes) produces output under 8 KB; a large universe (30+ scenes) may produce up to 50 KB but remains structurally parseable."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.pass3-passed"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: Authoring Context Exported

## Setup

The universe has passed validation (at minimum Pass 1 and Pass 2; Pass 3 issues are informational for gap analysis). {{character.name}} is beginning a new authoring session and needs to understand the current state of the universe before writing new nodes.

They run `python tools/nsm_context.py export --universe {name}`. The command loads all universe nodes, builds the context package, and writes `universes/{name}/{name}.context.md`.

## The Interaction

The exporter runs. It uses the same `_node_io.load_nodes()` parser as the validator. No LLM calls are made; the output is fully deterministic given the current universe state.

**Section 1 — Character State Continuity.** Stories are topologically sorted by `follows_from` edges. Scenes are ordered by their position within each story's `scenes[]` array. For each character, the exporter walks that ordered sequence and records the `character_state` (entry) and `character_state_after` (exit) at each scene where the character appears. The final exit state is highlighted — this is where the character's emotional arc currently ends.

**Section 2 — Satisfiable World State.** All `world_change` entries from non-stub scenes and all `outcomes` from object nodes are collected into a single table. Each row is a valid `{ source, outcome }` pair for a typed precondition. An authoring agent writing a new scene can check this table to confirm that its preconditions are already satisfiable — no new upstream scene needs to be authored first.

**Section 3 — Graph Gaps.** Five gap types are reported:
- Stub nodes referenced by active nodes (via `foreshadows` or `scenes[]`)
- Non-stub scenes without a declared `world_change` (cannot serve as typed precondition sources)
- String preconditions that are formalization candidates for `condition.` nodes
- Stories with no `follows_from` or `leads_to` ordering connections
- Scenes that do not appear in any story's `scenes[]`

**Section 4 — Schema Quick Reference.** Required and key optional fields per node type, in a compact inline table. The authoring agent uses this rather than reading `nsm/meta.schema.yaml` from scratch.

The terminal reports: `{name}: context exported -> universes/{name}/{name}.context.md (5.2 KB)`.

The file is gitignored — it is a derived authoring aid, not source. It is regenerated at the start of each authoring session.

## Expected Outcomes

- **The context file is produced without error** — the command exits 0; the file exists and is non-empty. `severity: blocking`
- **Section 1 contains an entry for every character who appears in at least one non-stub scene** — no character is silently omitted. `severity: blocking`
- **Section 2 contains every world_change entry from every non-stub scene** — a typed precondition referencing any listed pair will satisfy Pass 3. `severity: blocking`
- **Section 3 lists every stub node referenced by a non-stub node** — the gap list is complete relative to the current universe. `severity: blocking`
- **The output is sized for system prompt injection** — a medium universe (8–12 scenes) produces output under 8 KB; a large universe (30+ scenes) may produce up to 50 KB but remains structurally parseable. `severity: warning`

## When It Goes Wrong

**A scene with no story assignment shows Story column as "—".** Scenes not in any story are assigned position (999, 999) in the character state table, causing them to sort to the end. They also appear in Section 3.5 (Scenes Not in Any Story). This is expected behaviour — the orphan scene is both visible in the character arc and flagged as a gap.

**Section 3.4 lists active stories as isolated.** An active story with no `follows_from` or `leads_to` connections is flagged as isolated. If the story is intentionally a standalone entry point, no action is required. If it is meant to follow another story, the `follows_from` connection has not been authored yet.

**The context file is too large for a constrained context window.** Large universes (Curse of Strahd) may produce 40+ KB. Mitigation: use `--format json` and extract specific sections programmatically, or add a future `--section` flag to limit output to one section.

## World Change

After this scene, `{universe}.context.md` exists. `context-exported` and `gaps-surfaced` are produced. The authoring agent has a complete, current picture of the universe and can author new nodes without reading individual node files.

## Connections

This scene follows from `scene.pass3-passed`. The authoring agent uses the context output as the starting point for a new node-authoring session, making this a natural predecessor to `scene.node-authored` and `scene.node-drafted-with-ai`.
