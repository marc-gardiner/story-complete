# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## What This Project Is

**Story Complete** is a narrative modelling tool built on the **Narrative State Machine (NSM)** architecture. Specifications are markdown files organized as narrative nodes: characters, locations, objects, scenes, stories, arcs, and rules. The graph connecting them emerges from narrative relationships declared in each file's `connections` block. Each scene is a state transition, `preconditions` are the guard conditions, and `world_change` is the transition output.

Four active universes live in `universes/`:
- **Career Compass** — an AI-powered career guidance product (primary universe; tags: `career-compass`)
- **Curse of Strahd** — a game-campaign universe; canonical example of rule #7 (the Tarokka condition pattern); largest universe (tags: `curse-of-strahd`)
- **Three Pigs** — a POC/demo universe using the Three Little Pigs narrative (tags: `three-little-pigs`)
- **Plausible Analytics** — an open source product brief POC (tags: `oss-product-brief`)

**Directory layout:**
- `docs/` — README.md, SETUP.md, ROADMAP.md, PRINCIPLES.md, VISION.md
- `nsm/` — meta.\* schema files, reasoning module registry, and validation test fixtures (the governance framework)
  - `meta.schema.yaml` — node type definitions and required fields (v1.3)
  - `meta.domain-vocabulary.yaml` — canonical term definitions (authoritative for all prose usage)
  - `meta.story-taxonomy.yaml` — story and scene type registry; coverage rules; INVEST gate reference
  - `meta.invest-gate.yaml` — INVEST quality gate spec; Pass 3 structural checks; Pass 4 module reference
  - `meta.spidr-gate.yaml` — SPIDR decomposition gate spec; Pass 3 structural checks; Pass 4 module reference
  - `meta.connection-types.yaml` — edge type definitions
  - `meta.variable-injection.yaml` — {{scope.field}} resolution rules
  - `meta.reasoning-modules.yaml` — registered LLM reasoning modules (Pass 4)
  - `meta.scalability-constraints.yaml` — known risks and experimental patterns
  - `test/` — deterministic regression fixtures for the NSM validator (30 fixtures)
- `universes/` — one subdirectory per universe; each follows the same internal layout:
  - `characters/` — character nodes (who inhabits this world)
  - `locations/` — location nodes (where interactions occur)
  - `objects/` — object nodes (what characters interact with)
  - `scenes/` — scene nodes (atomic interactions — the eval fixtures)
  - `stories/` — story nodes (user journeys)
  - `rules/` — rule nodes (world rules / NFRs)
The folder structure is the ontology. Each subfolder corresponds to one node type.

---

## Non-Negotiable Rules

### 1. Determinism boundary
Never add a Claude API call outside of a registered reasoning module.
Reasoning modules are registered in `nsm/meta.reasoning-modules.yaml`.
The graph parser, integrity checker, and coverage tools are always deterministic.

### 2. Scenes are the fixtures
Never create a separate fixture file for a scene's test inputs.
The scene's `## Setup` section is the fixture. The `## Expected Outcomes` section is the assertion list. The `## When It Goes Wrong` section is the adversarial case set.

### 3. Rules govern objects, not the reverse
Rule nodes declare `applies_to` pointing at object node IDs.
Object nodes do not define performance thresholds or security constraints inline.

### 4. Contradictions must be resolved before merge
Any scene with a `contradicts` connection is merge-blocked.
The contradiction must be resolved — one scene corrected, or a design decision documented and both scenes updated — before either scene can merge.

### 5. Meta files are the source of truth for schemas
Never infer a schema from an example file.
Always read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a new node.

### 6. World changes must be satisfiable
Every scene `precondition` must be producible by the `world_change` of some earlier scene in a story containing this scene. Unsatisfiable preconditions are orphaned scenes.

### 7. Graph flatness over permutative branching
When authoring any story arc that could produce multiple branches, prefer world-state conditions (`condition.` nodes) that keep the graph flat over branching paths that create combinatorial explosion. The Tarokka card reading in Curse of Strahd is the canonical example: the obligation to gather artifacts is constant; only the world-state variable (location) differs. Model this as: one `story.tarokka-reading` that sets `condition.artifact-location-known`, then downstream stories that reference the condition as a typed precondition. This avoids N×M path proliferation while preserving NSM integrity.

---

## Node File Format

Every node is a markdown file with a JSON front-matter block in a fenced code block, followed by free-form prose:

````
```json
{
  "id": "scene.first-match-encounter",
  "type": "scene",
  "version": "1.0",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.job-matching",
  "connections": {
    "follows_from": ["scene.profile-completion"],
    "rules_in_effect": ["rule.response-latency"]
  }
}
```

# Scene: The First Match Encounter
...prose...
````

The JSON block is machine-parseable. The prose is human-readable. Never infer a schema from an example — always read `nsm/meta.schema.yaml`.

### Variable Injection

Prose sections may reference structured field values from connected nodes using `{{scope.field.path}}` tokens. The resolver reads the referenced node's JSON header at render/validation time.

| Scope | Resolves from |
|---|---|
| `{{self.*}}` | Current node's own JSON header |
| `{{character.*}}` | The character node declared in the header |
| `{{location.*}}` | The location node declared in the header |
| `{{object.*}}` | The object node declared in the header |
| `{{preconditions.N.*}}` | Nth entry in the `preconditions` array |
| `{{connections.*}}` | The current node's `connections` block |

Additional scopes can be declared via `context_refs` in the header. Unresolved variables block merge. See `nsm/meta.variable-injection.yaml` for full spec.

---

## File Naming Convention

```
{prefix}.{kebab-case-name}.md
```

| Prefix | Folder | Type |
|---|---|---|
| `character.` | `universes/{name}/characters/` | Character |
| `location.` | `universes/{name}/locations/` | Location |
| `object.` | `universes/{name}/objects/` | Object (capability) |
| `scene.` | `universes/{name}/scenes/` | Scene (interaction + eval) |
| `story.` | `universes/{name}/stories/` | Story (user journey) |
| `arc.` | `universes/{name}/arcs/` | Arc (epic, optional) |
| `rule.` | `universes/{name}/rules/` | World rule (NFR) |
| `condition.` | `universes/{name}/conditions/` | Named world state (reusable predicate) |
| `eval_result.` | `universes/{name}/eval_results/` | Immutable evaluation run record |
| `universe.` | `universes/{name}/` | Universe governance node |
| `module.` | `nsm/` | Reasoning module |
| `meta.` | `nsm/` | Meta / System |

---

## Current Universe Status

**Phase:** 3 — Validation Pipeline (active)
**Phases complete:** 0, 0.5, 1, 2, 3 (partial)
**Nodes:** see `universes/` subdirectory counts; plus 10 `nsm/meta` files
**Schema version:** 1.3
- v1.2: `scene.world_change`, `object.outcomes`, `milestone`, `scene_type`, `story_type`
- v1.3: `scene.character_state`, `scene.character_state_after`, `story.emotional_arc` (genre-agnostic)
**Emotion vocabulary:** `nsm/meta.emotion-vocabulary.yaml` — Junto Institute wheel, 3-level hierarchy
**Open questions:** See `universes/career-compass/objects/object.job-matching.md` → Open Questions

### NSM Validator (`nsm/validate.py`)

The validation CLI. Run against any universe or the full test corpus.

```bash
# Run all passes against a single universe
python nsm/validate.py --universe career-compass

# Run all passes against all universes
python nsm/validate.py

# Run the regression test corpus (nsm/test/ fixtures vs expected.yaml)
python nsm/validate.py --test
```

**Pass structure:**
- **Pass 1** — Schema conformance: required fields present, valid status values, id prefix matches type, pass_threshold in [0.0, 1.0], eval_result immutability
- **Pass 2** — Reference resolution: all node IDs in connections blocks resolve to existing files, typed precondition outcomes resolve, condition satisfiability, eval_result scene links
- **Pass 3** — Semantic graph: precondition satisfiability, reachability, circular follows_from, coverage gaps (object/character/rule), INVEST checks, SPIDR dimension signals, scene_type rules (threshold/resolution required per story)

Pass 3 is skipped for any node with `status: stub`. If Pass 2 fails, Pass 3 is skipped entirely for the failing universe.

**Test corpus:** 30 fixtures in `nsm/test/`. Each fixture directory contains minimal node files and an `expected.yaml` declaring expected pass/fail per pass plus exact failure location. `--test` mode runs the validator against each fixture and diffs the output against `expected.yaml`. The golden fixture (`test.golden-three-pigs`) points at the live `universes/three-pigs/` universe via `universe_path`.

**No dependencies beyond Python stdlib** — the validator uses only `json`, `yaml` (PyYAML), `pathlib`, `re`, and `sys`.

---

## Common Session Tasks

### Author a new character
```
Read nsm/meta.schema.yaml (character section).
Help me write a character file for [user type].
Ask about: prior experience, current frustration, specific fear, the moment
they'd abandon this product, and who they are NOT (the anti-character).
```

### Author a new scene
```
Read nsm/meta.schema.yaml (scene section).
Read universes/{name}/characters/character.[name].md.
Read universes/{name}/locations/location.[name].md.
Read universes/{name}/objects/object.[name].md.
Help me write the scene where [character] [does something] at [location].
Ask: what is the character's state entering this scene?
     what does success look like (expected outcomes)?
     what is the worst realistic failure mode (when it goes wrong)?
     what changes in the world after this scene (world change)?
     what must be true before this scene can occur (preconditions)?
```

### Run graph integrity check
```
Read all files in universes/{name}/ and verify:
1. All connection references resolve to existing node files
2. Every scene precondition is satisfiable by a prior scene's world_change
3. Every object has at least one scene
4. Every character appears in at least one story
5. Every rule is referenced by at least one scene
6. No circular follows_from chains exist
7. No unresolved contradicts connections exist
Report failures with node ID, connection field, and broken reference.
```

### Review a story for a stakeholder
```
Read universes/{name}/stories/story.[name].md and all scenes it references.
Produce a stakeholder summary (no YAML syntax, no markdown headers):
1. Who this story is about and what they are trying to accomplish
2. What a successful outcome looks like in plain language
3. Where this story can go wrong
4. Review status with one-sentence reason
```

### Check scene coverage for an object
```
Read universes/{name}/objects/object.[name].md and all scenes in universes/{name}/scenes/.
For the object, list:
- Scenes that exercise it
- Scene types covered (happy-path, adversarial, edge-case)
- Missing adversarial coverage
- Whether precondition chains are complete
```

---

## Git Commit Conventions

```
feat(character): add character.career-changer
feat(scene): add scene.match-explanation-review
feat(story): add story.sparse-profile-journey
feat(rule): add rule.data-privacy
feat(validator): implement Pass 2 reference resolution
fix(scene): update sparse-profile threshold rationale
fix(validator): handle stub nodes in Pass 3 coverage check
refactor(meta): clarify world-change integrity rule
risk(meta): log contradiction-resolution latency concern
test(fixture): add test.stub-in-draft-scenes fixture
```

---

## Pre-PR Gate

**The deterministic test corpus must pass before opening any PR.**

Run the full test suite manually before calling `git push` for a PR branch:

```
For each fixture in nsm/test/:
  Read the fixture's expected.yaml.
  Read all node files in the fixture directory.
  Run Pass 1–3 checks against those files.
  Confirm the result matches expected.yaml exactly —
    same pass/fail per pass, same failures list, same warnings list.
  If any fixture produces a different result, the suite has failed.
Do not open the PR until all 30 fixtures pass.
```

Run the validation CLI: `python nsm/validate.py --test`. All 30 fixtures must pass.

The golden fixture (`test.golden-three-pigs`) references the live `universes/three-pigs/` universe. Any change to nodes in `universes/three-pigs/` must be verified against this fixture explicitly.

---

## Maintenance Triggers

Update `nsm/meta.scalability-constraints.yaml` whenever:
- A new experimental pattern is introduced
- A known risk threshold is reached or validated
- A mitigation is proven or disproven
- The universe exceeds 20 nodes (triggers scheduled review)

Run a full graph integrity check after:
- Any new scene, story, or object is merged
- Any meta schema changes
- Any reasoning module prompt is updated (also increment `prompt_version`)
- Any rule assertion threshold changes

---

## What Not To Do

- Do not open a PR without running the test corpus first — see Pre-PR Gate above

- Do not author a scene without reading the character, location, and object files it references
- Do not create a separate fixture file — the scene is the fixture
- Do not embed rule assertions inside object files
- Do not reference concrete technology (API names, database schemas, frameworks) in any node except `nsm/meta.reasoning-modules.yaml`
- Do not resolve a `contradicts` connection by removing it without documenting the design decision
- Do not set a scene's `pass_threshold` equal to the threshold of its contrasting adversarial scene
- Do not update a reasoning module prompt without incrementing `prompt_version`
- Do not author a `character_gate` that references a character ID — gates reference character attributes
- Do not edit an `eval_result` node after creation — it is an immutable run record; create a new node for a new run
- Do not remove a `foreshadows` connection without replacing it with `follows_from` or `leads_to` once the target node is authored
