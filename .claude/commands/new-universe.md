# New Universe — Three-Phase Ingestion

Guide for ingesting source material (book, game, product spec, campaign) into Story Complete format. Execute phases sequentially. Each phase has a quality gate before proceeding.

$ARGUMENTS (optional: universe name and source material description)

---

## Pre-Flight

- [ ] Source material identified and accessible
- [ ] Universe name chosen (kebab-case): `universes/{name}/`
- [ ] Directory structure created: `characters/`, `locations/`, `objects/`, `scenes/`, `stories/`, `rules/`, `conditions/`
- [ ] Read `nsm/meta.schema.yaml` for required fields per node type

---

## Phase 1 — Node Extraction (1–2 days)

Extract all nodes as stubs. One sentence of prose per node. No precondition chains yet.

**For each node type, create stub files:**

```json
{ "id": "{type}.{kebab-name}", "type": "{type}", "version": "1.0",
  "status": "stub", "owned_by": "{universe-name}", "tags": ["{universe-tag}"] }
```

**Extraction sequence:**
1. **Characters** — every named character with agency (protagonists, antagonists, major NPCs). Skip characters with <2 scene appearances.
2. **Locations** — every distinct location where scenes occur (entry points, destinations, terminal locations).
3. **Objects** — significant artifacts, capabilities, mechanics, resources that characters interact with.
4. **Rules** — world rules, mechanical constraints, NFRs governing behavior.
5. **Stories** — 3–5 major narrative arcs/journeys as stubs with `scenes: []`.
6. **Anchor Scenes** — 5–10 pivotal scenes only: entry, climax, 2+ terminal endings, major branch points.

**Phase 1 gate:**
- All node IDs match file names (without extension)
- All referenced character/location/object IDs exist
- README created at `universes/{name}/README.md` with canonical source and node counts
- Commit: `feat(universe): initialize {name} with Phase 1 foundation`

---

## Phase 2 — Story Arcs and Anchor Scenes (2–3 days)

Promote stories from stubs to active. Add precondition chains and world_change to anchor scenes.

**For each story:**
- Fill `scenes[]` array with ordered scene IDs
- Add `story_type` from `nsm/meta.story-taxonomy.yaml`
- Add `emotional_arc[]` beats (one per scene)
- Add `follows_from` connections between stories

**For each anchor scene:**
- Add `preconditions[]` in structured form: `{ "source": "scene.X", "outcome": "Y" }`
- Add `world_change[]` with outcome IDs
- Add `## Expected Outcomes` (3–5 blocking outcomes)
- Add `## When It Goes Wrong` (2–3 adversarial cases)
- Add `character_state` and `character_state_after`

**For each object with scenes:**
- Add `outcomes` map with all outcome IDs the object can produce

**Phase 2 gate:**
- Run `python nsm/validate.py --universe {name}` — Pass 1 and Pass 2 must pass
- All active stories have `emotional_arc` declared
- All anchor scene preconditions resolve to existing source nodes
- Commit: `feat(universe): add story arcs and anchor scenes for {name}`

---

## Phase 3 — Full Scene Coverage (3–5 days)

Author all remaining scenes. Connect the graph. Pass 3 must pass.

**For each story, fill in missing scenes:**
- Detail scenes (between anchor scenes) — follow the follows_from chain
- Adversarial scenes — at least one per object
- Edge-case scenes — boundary conditions of object behavior

**For each rule node:**
- Add `applies_to` list pointing at object node IDs
- Add `rules_in_effect` to every scene that is governed by this rule

**For each condition node (if any):**
- Add `satisfied_by` and `required_by` scene references

**Author `universe.{name}.md`** in the universe root:
- Add `assertions[]` for domain invariants specific to this universe
- Declare `genre` referencing a profile in `nsm/meta.genre-profiles.yaml`
- Declare `coherence_model` (`continuous`, `episodic`, or `anthology`)

**Phase 3 gate:**
- Run `python nsm/validate.py --universe {name}` — all passes must pass
- Every object has ≥1 happy-path scene and ≥1 adversarial scene
- Every rule is referenced by ≥1 scene
- Every character appears in ≥1 story
- No circular `follows_from` chains
- Commit: `feat(universe): complete {name} — all passes green`

---

## Tips

- **Don't over-author in Phase 1.** One sentence per node. Save prose for Phase 2–3.
- **Commit at each phase gate.** Phases are natural checkpoints.
- **Run the validator early and often.** `python nsm/validate.py --universe {name}` after every batch of changes.
- **Use `status: stub` liberally.** Stubs pass Pass 2 with a warning and only block when referenced in active story `scenes[]`.
- **Reference `universes/curse-of-strahd/`** as the canonical example of a complete large-scale universe.
