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

## Phase 0 — Entity Inventory (before any files are created)

**Do this before writing a single stub.** Produce a complete candidate list with type decisions. Fixing a misclassification after 20 scenes reference it costs 20 edits. Fixing it before any stubs are created costs nothing.

### Build the candidate list

For each entity type, list every candidate from the source material in a scratch document. Do NOT create files yet.

```
CHARACTERS: [name, role, # of significant appearances]
LOCATIONS:  [name, what happens here]
OBJECTS:    [candidate name, what interaction it enables]
RULES:      [candidate name, the assertion]
CONDITIONS: [candidate name, the boolean predicate]
```

### Apply the classification filter

For every entity in your OBJECTS column, ask the filter questions in order:

1. **Is it a place or environment?** → Location. If it feels like a room, a region, or a context, it is a location.
2. **Is it a constraint that is always true?** → Rule. If it governs behavior everywhere without being interacted with, it is a rule.
3. **Is it a world state (true or false at a given moment)?** → Condition. If a scene produces it and another scene requires it, it is a condition.
4. **Is it a goal, theme, or motivation?** → Consider dropping it. Goals belong in character files. Themes are not nodes. If a "goal" has an interactive mechanism (a character must perform specific actions to achieve it), that mechanism is the object — name that instead.
5. **Does it have a single interactive capability that characters exercise directly?** → Object. The test: can you write one scene that exercises this capability? If no, it is not an object.

Apply the same filter to anything in your LOCATIONS column. A "location" that has no atmosphere, no arrival path, no departure path, and is just "the gates of X" may be a location feature on an existing location node, not its own location.

### Character completeness check

Beyond named characters, scan for referenced-but-unnamed candidates:
- Read every character file's prose for names mentioned in other characters' bios
- Read location files for named residents or authorities
- Read rule/condition files for named entities enforcing those rules
- If a name appears 2+ times across the source material in any role, create a stub

This step exists because the most-missed characters are enforcers, lieutenants, and minor antagonists who appear in other characters' descriptions before they get their own scenes. They will not show up in a scene-count pass.

### Phase 0 gate:
- Entity candidate list complete for all node types
- Every OBJECTS candidate has passed the classification filter
- No entity typed as "object" is actually a place, a rule, or a goal
- Character list cross-referenced against source material roster (for game campaigns: compare against the module's NPC appendix)

---

## Phase 1 — Node Extraction (1–2 days)

Extract all nodes as stubs from the approved Phase 0 inventory. One sentence of prose per node.

**For each node type, create stub files:**

```json
{ "id": "{type}.{kebab-name}", "type": "{type}", "version": "1.0",
  "status": "stub", "owned_by": "{universe-name}", "tags": ["{universe-tag}"] }
```

**Extraction sequence:**
1. **Characters** — every named character with agency from Phase 0 inventory. Include any character appearing 2+ times in source material prose, regardless of whether they have their own scenes yet.
2. **Locations** — every distinct context where scenes occur (entry points, destinations, terminal locations). Apply the classification filter: if it has no arrival/departure path, it may belong inside an existing location's `## What Is Present Here`.
3. **Objects** — only entities that passed the Phase 0 classification filter. Every object stub must have a one-sentence capability statement in its prose: "This object enables characters to [specific action]."
4. **Rules** — world rules, mechanical constraints, NFRs. Every rule stub must have a one-sentence assertion that is falsifiable.
5. **Stories** — 3–5 major narrative arcs/journeys as stubs with `scenes: []`.
6. **Anchor Scenes** — 5–10 pivotal scenes only: entry, climax, 2+ terminal endings, major branch points.

**Phase 1 gate:**
- All node IDs match file names (without extension)
- All referenced character/location/object IDs exist
- Every object stub has a capability statement — if you cannot write one, reclassify the node
- README created at `universes/{name}/README.md` with canonical source and node counts
- Run the prose reference scan: grep for proper names in all stub prose; any name appearing 2+ times without a character node is a gap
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
- If the outcomes map reveals that two unrelated capabilities are declared, split the object now — before scenes are authored against it

**Phase 2 gate:**
- Run `python nsm/validate.py --universe {name}` — Pass 1 and Pass 2 must pass
- All active stories have `emotional_arc` declared
- All anchor scene preconditions resolve to existing source nodes
- Every object has at least one scene assigned to it; any object with no scenes after Phase 2 is a classification error — investigate and reclassify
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
- Final prose reference scan: grep all scene and character prose for proper names without character nodes — resolve or document as intentional NPCs
- Commit: `feat(universe): complete {name} — all passes green`

---

## Tips

- **Do Phase 0.** The cost of a misclassified object found in Phase 3 is proportional to how many scenes already reference it. The cost of finding it in Phase 0 is zero.
- **The classification filter is a gate, not a suggestion.** If you cannot write a scene that exercises an object's capability, it is not an object.
- **Characters are missed from the bottom up.** The main character is obvious. The antagonist's lieutenant is not. Scan other character files' prose sections, not just the source material's chapter headings.
- **Don't over-author in Phase 1.** One sentence per node. Save prose for Phase 2–3.
- **Commit at each phase gate.** Phases are natural checkpoints.
- **Run the validator early and often.** `python nsm/validate.py --universe {name}` after every batch of changes.
- **Use `status: stub` liberally.** Stubs pass Pass 2 with a warning and only block when referenced in active story `scenes[]`.
- **Reference `universes/curse-of-strahd/`** as the canonical example of a complete large-scale universe.
