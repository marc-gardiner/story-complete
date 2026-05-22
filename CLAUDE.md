# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## What This Project Is

**Story Complete** is a narrative modelling tool built on the **Narrative State Machine (NSM)** architecture. Specifications are markdown files organized as narrative nodes: characters, locations, objects, scenes, stories, arcs, and rules. The graph connecting them emerges from narrative relationships declared in each file's `connections` block. Each scene is a state transition, `preconditions` are the guard conditions, and `world_change` is the transition output.

Five active universes live in `universes/`:
- **Career Compass** — an AI-powered career guidance product (primary universe; tags: `career-compass`)
- **Curse of Strahd** — a game-campaign universe; canonical example of rule #7 (the Tarokka condition pattern); largest universe (tags: `curse-of-strahd`)
- **Three Pigs** — a POC/demo universe using the Three Little Pigs narrative (tags: `three-little-pigs`)
- **Plausible Analytics** — an open source product brief POC (directory: `universes/plausible/`, id: `universe.plausible`)
- **Curriculum Unit** — a serialized-drama universe validating prerequisite chains and serialized character development (directory: `universes/curriculum-unit/`, id: `universe.curriculum-unit`)

**Directory layout:**
- `docs/` — README.md, SETUP.md, ROADMAP.md, PRINCIPLES.md, VISION.md
- `nsm/` — meta.\* schema files, reasoning module registry, and validation test fixtures (the governance framework)
  - `meta.schema.yaml` — node type definitions and required fields (v1.4)
  - `meta.domain-vocabulary.yaml` — canonical term definitions (authoritative for all prose usage)
  - `meta.story-taxonomy.yaml` — story and scene type registry; coverage rules; INVEST gate reference
  - `meta.invest-gate.yaml` — INVEST quality gate spec; Pass 3 structural checks; Pass 4 module reference
  - `meta.spidr-gate.yaml` — SPIDR decomposition gate spec; Pass 3 structural checks; Pass 4 module reference
  - `meta.connection-types.yaml` — edge type definitions
  - `meta.variable-injection.yaml` — {{scope.field}} resolution rules
  - `meta.reasoning-modules.yaml` — registered LLM reasoning modules (Pass 4)
  - `meta.scalability-constraints.yaml` — known risks and experimental patterns
  - `test/` — deterministic regression fixtures for the NSM validator (all fixtures must pass before any PR — see `nsm/test/README.md` for the index)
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

Every node is a markdown file with a JSON front-matter block in a fenced code block, followed by free-form prose. Never infer a schema from an example — always read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a new node. Full format reference and variable injection scope table: `docs/AUTHORING.md`.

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
**Nodes:** see `universes/` subdirectory counts
**Schema version:** 1.4
- v1.2: `scene.world_change`, `object.outcomes`, `milestone`, `scene_type`, `story_type`
- v1.3: `scene.character_state`, `scene.character_state_after`, `story.emotional_arc`
- v1.4: `rule.actant_roles`, `object.exposes`, `location.spine_function`, `scene.world_change[].outcome_type`
**Emotion vocabulary:** `nsm/meta.emotion-vocabulary.yaml` — Junto Institute wheel, 3-level hierarchy
**Open questions:** See `universes/career-compass/objects/object.job-matching.md` → Open Questions

### NSM Validator (`nsm/validate.py`)

```bash
python nsm/validate.py --universe career-compass   # single universe
python nsm/validate.py                             # all universes
python nsm/validate.py --test                      # regression suite
```

Pass 1: schema conformance. Pass 2: reference resolution. Pass 3: semantic graph (preconditions, coverage, INVEST, SPIDR). Pass 3L2: universe fixture assertions. Pass 3 skipped for `stub` nodes; if Pass 2 fails, Pass 3 is skipped. No dependencies beyond Python stdlib + PyYAML. See `nsm/test/README.md` for the full fixture index.

---

## Common Session Tasks

See `docs/AUTHORING.md` for authoring templates (new character, new scene, integrity check, stakeholder review, coverage check).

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

Run `python nsm/validate.py --test` before any PR. All fixtures must pass. Any change to `universes/three-pigs/` must be verified against `test.golden-three-pigs` explicitly.

---

## Maintenance Triggers

See `docs/CONTRIBUTING.md` for maintenance triggers and schema version change checklist.

### Universe Self-Model

`universes/story-complete/` has `universe_role: self-model`. After any capability change to this project — new Pass 3 checks, new schema fields, new meta files, new serializer flags, changed outcomes, or retired features — inspect `universes/story-complete/` for necessary updates. Run `python nsm/validate.py --universe story-complete` before and after. The story-complete universe is the self-model of the product; it must remain current with every shipped capability. Drift between the product and its own self-model is a documentation failure. This inspection is not optional and is not deferred to a later PR.

The validator enforces this structurally: running `python nsm/validate.py --universe story-complete` emits a Pass 3 INFORM identifying the universe as the self-model and reminding you to verify currency. That INFORM is expected and must remain in `test.golden-story-complete`.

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
