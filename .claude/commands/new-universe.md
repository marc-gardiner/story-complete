# New Universe — Three-Phase Ingestion

Guide for ingesting source material (book, game, product spec, campaign) into Story Complete format. Execute phases sequentially. Each phase has a quality gate before proceeding.

$ARGUMENTS (optional: universe name and source material description)

---

## Authoring Protocol — Read Before Touching Any File

These rules apply to every node authored in every phase. They exist because the failure mode they prevent (hallucination, typo propagation, false attribution) is invisible until an audit finds it.

### RAG mandate

Before authoring any character, condition, or scene node, inject the relevant canonical source section into context. Do not write from recall.

| Node type | What to inject |
|---|---|
| Character | The character's full entry from the source appendix or NPC section + every chapter passage in which they appear by name |
| Condition | The chapter section that describes the event or state the condition models |
| Scene | The specific encounter or event text from the source |
| Location | The location's description section including read-aloud text |
| Object | Every passage that names or describes the item and its effects |

**If source material cannot be injected for a specific field, leave the field blank and mark it:**
```
"TODO: verify against source — no text available for injection"
```
Do not fill a field from recall. A blank field is better than a wrong field.

### Source citation requirement

Every factual claim in a character node's prose sections must end with a parenthetical source reference:

```
Arabelle is the daughter of Luvash and the niece of Arrigal. (Appendix D, p.231)
```

Acceptable forms: `(Appendix D, p.231)`, `(Chapter 5, p.99)`, `(Chapter 3 — Village of Barovia)`, `(Act II, Scene 4)`, `(Core Rulebook, p.114)`.

**Claims without citations are authoring errors.** Surface them in the Phase 1 gate and resolve before commit.

### Canonical glossary check

Before authoring any node, open `universes/{name}/canonical-glossary.yaml` and verify that every proper noun, artifact name, creature tag, and faction name used in the node appears there in its canonical spelling. If a name is not in the glossary, look it up in the source before using it — do not infer the correct form.

### Post-authoring verification pass

After authoring each batch of 3–5 character or condition nodes, run a verification pass:

1. Re-inject the same source sections used during authoring
2. Present the authored node alongside the source
3. Ask: "Does any claim in this node contradict or go beyond the source text? List any discrepancy."
4. If discrepancies are flagged, correct them before moving to the next batch

This is a second-read check, not a rewrite. It takes 2–3 minutes per batch. It is the only reliable defense against subtle attribution errors (see F4, F5, F13, F15 in the COS audit).

---

## Pre-Flight

- [ ] Source material is physically accessible for text injection — not just identified. You must be able to paste sections into the authoring prompt.
- [ ] Universe name chosen (kebab-case): `universes/{name}/`
- [ ] Directory structure created: `characters/`, `locations/`, `objects/`, `scenes/`, `stories/`, `rules/`, `conditions/`
- [ ] Read `nsm/meta.schema.yaml` for required fields per node type
- [ ] **Create `universes/{name}/canonical-glossary.yaml`** — populate with artifact names, faction names, creature type tags, and commonly confused proper nouns sourced from the material's appendix or glossary. See `universes/curse-of-strahd/canonical-glossary.yaml` for format.
- [ ] **Create `universes/{name}/valid-tags.yaml`** — populate with every tag value that will be used across this universe's nodes. See `universes/curse-of-strahd/valid-tags.yaml` for format. No tag may be used in a node before it appears in this file.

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

### Build the canonical glossary

With the source material open, populate `universes/{name}/canonical-glossary.yaml`:

1. **Artifacts** — every named item with mechanical significance. Copy the exact name from the source index or stat block. Do not infer spelling.
2. **Factions and organisations** — every named group. Note common abbreviations.
3. **Creature type tags** — every creature type that will appear as a node tag. Verify against the source's monster appendix or stat blocks, not against memory.
4. **Commonly confused names** — any proper noun that has a plausible wrong form (e.g., a title that sounds like a place name, a character whose name resembles another's).

### Character required-fields audit

For each character candidate, confirm the source material contains information for each required field. If a field has no source basis, mark it `"not applicable"` — do not invent or infer.

```
aliases[]           — all known names, aliases, disguises, titles
family_relationships — biological and adopted; "none" if not applicable
true_identity       — populated if the character operates under a false identity; "none" if not applicable
backstory_source    — page/section reference for the backstory facts
motivation_source   — page/section reference for the motivation facts
```

If any field cannot be sourced, note the gap in the Phase 0 scratch document. It will be marked `TODO` in the node.

### Phase 0 gate:
- Entity candidate list complete for all node types
- Every OBJECTS candidate has passed the classification filter
- No entity typed as "object" is actually a place, a rule, or a goal
- Character list cross-referenced against source material roster (for game campaigns: compare against the module's NPC appendix)
- `canonical-glossary.yaml` populated from source material — no entries inferred from memory
- `valid-tags.yaml` drafted with all anticipated tag values
- Character required-fields audit complete for all character candidates

---

## Phase 1 — Node Extraction (1–2 days)

Extract all nodes as stubs from the approved Phase 0 inventory. One sentence of prose per node.

**For each node type, create stub files.**

**Character stubs must include all required fields.** Use this template:

```json
{
  "id": "character.{kebab-name}",
  "type": "character",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{universe-name}",
  "aliases": [],
  "family_relationships": "TODO: verify against source",
  "true_identity": "none",
  "backstory_source": "TODO: source page/section",
  "motivation_source": "TODO: source page/section",
  "tags": ["{universe-tag}"]
}
```

Fill `aliases[]`, `family_relationships`, `true_identity` from the Phase 0 required-fields audit. If a field was marked `not applicable` in Phase 0, write `"none"` in the node. If it was marked as a gap, write `"TODO: verify against source"`. Do not leave required fields absent — an absent field is an undetected gap.

**For all other node types:**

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

**Tag check:** Before each commit, verify every tag value in every authored file appears in `universes/{name}/valid-tags.yaml`. A tag not in the vocabulary file must be added to the file first — do not add it to nodes directly. This is the preventive fix for the `werevaven` class of error.

**Phase 1 gate:**
- All node IDs match file names (without extension)
- All referenced character/location/object IDs exist
- Every object stub has a capability statement — if you cannot write one, reclassify the node
- All character stubs have required fields present (`aliases`, `family_relationships`, `true_identity`, `backstory_source`, `motivation_source`) — each either populated or explicitly marked `"none"` or `"TODO: verify against source"`
- All tags validated against `valid-tags.yaml` — no tag values outside the vocabulary
- README created at `universes/{name}/README.md` with canonical source and node counts
- Run the prose reference scan: grep for proper names in all stub prose; any name appearing 2+ times without a character node is a gap
- Commit: `feat(universe): initialize {name} with Phase 1 foundation`

---

## Phase 2 — Story Arcs and Anchor Scenes (2–3 days)

Promote stories from stubs to active. Add precondition chains and world_change to anchor scenes.

**RAG before each character node promotion:** Inject the source section for this character before writing any prose. Do not begin from the stub's one-sentence summary and expand — begin from the source text and extract.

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

**For each character node (full prose authoring):**
- Inject the relevant source section before writing any prose field
- Populate `backstory_source` and `motivation_source` with page/section references
- Every factual claim in `## Who They Are`, `## What They Want`, `## What Frustrates Them`, `## How They Think` must end with `(Source, p.X)` or the equivalent
- After authoring, run the verification pass: re-inject source + authored node; ask for discrepancies; resolve before continuing

**For each object with scenes:**
- Add `outcomes` map with all outcome IDs the object can produce
- If the outcomes map reveals that two unrelated capabilities are declared, split the object now — before scenes are authored against it

**Phase 2 gate:**
- Run `python nsm/validate.py --universe {name}` — Pass 1 and Pass 2 must pass
- All active stories have `emotional_arc` declared
- All anchor scene preconditions resolve to existing source nodes
- Every object has at least one scene assigned to it; any object with no scenes after Phase 2 is a classification error — investigate and reclassify
- All character nodes have `backstory_source` and `motivation_source` populated (no `TODO` remaining)
- Spot-check 3 character nodes: verify each cited fact against the source page referenced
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

**For each condition node:**
- Add `satisfied_by` and `required_by` scene references

**Author `universe.{name}.md`** in the universe root:
- Add `assertions[]` for domain invariants specific to this universe
- Declare `genre` referencing a profile in `nsm/meta.genre-profiles.yaml`
- Declare `coherence_model` (`continuous`, `episodic`, or `anthology`)

**Final verification pass:** After all character and condition nodes are authored, run a complete pass:
- For each character node: inject source + authored prose; ask "does any claim contradict or go beyond the source? does any claim lack a citation?"
- Resolve all flagged claims before the Phase 3 gate

**Phase 3 gate:**
- Run `python nsm/validate.py --universe {name}` — all passes must pass
- Every object has ≥1 happy-path scene and ≥1 adversarial scene
- Every rule is referenced by ≥1 scene
- Every character appears in ≥1 story
- No circular `follows_from` chains
- **Citation audit:** grep all character and condition prose for sentences ending without `(Source` — any uncited factual claim is a gate failure; resolve or add citation
- **Tag vocabulary audit:** grep all node tags; every value must appear in `valid-tags.yaml`; any unknown tag is a gate failure
- **Glossary audit:** grep all character and object prose for the `commonly_confused` entries in `canonical-glossary.yaml`; any instance of a wrong form is a gate failure
- Final prose reference scan: grep all scene and character prose for proper names without character nodes — resolve or document as intentional NPCs
- Commit: `feat(universe): complete {name} — all passes green`

---

## Tips

- **Do Phase 0.** The cost of a misclassified object found in Phase 3 is proportional to how many scenes already reference it. The cost of finding it in Phase 0 is zero.
- **The classification filter is a gate, not a suggestion.** If you cannot write a scene that exercises an object's capability, it is not an object.
- **Characters are missed from the bottom up.** The main character is obvious. The antagonist's lieutenant is not. Scan other character files' prose sections, not just the source material's chapter headings.
- **Don't over-author in Phase 1.** One sentence per node. Save prose for Phase 2–3.
- **RAG is not optional.** The COS audit found six Critical errors, all of which were hallucinations from model recall. Every one would have been prevented by injecting the source before authoring. The cost of injection is seconds; the cost of a hallucinated character relationship is a full audit cycle.
- **Citations survive the author.** A node with citations can be audited by anyone against the source. A node without citations is only as reliable as the author's memory on the day they wrote it.
- **Commit at each phase gate.** Phases are natural checkpoints.
- **Run the validator early and often.** `python nsm/validate.py --universe {name}` after every batch of changes.
- **Use `status: stub` liberally.** Stubs pass Pass 2 with a warning and only block when referenced in active story `scenes[]`.
- **Reference `universes/curse-of-strahd/`** as the canonical example of a complete large-scale universe.
