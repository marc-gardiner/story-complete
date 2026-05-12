# Phase 1 Template: Node Extraction (Skeleton)

**Duration:** 1–2 days  
**Effort:** Low (extractive, not creative)  
**Output:** All node types present, minimal descriptions, no precondition chains  
**Reference:** `constellations/curse-of-strahd/` Phase 1 state

---

## Pre-Flight Checklist

- [ ] Source material identified and accessible
- [ ] Canonical source documented (book title, author, edition, key chapters)
- [ ] NSM node types understood (character, location, object, scene, story, rule, condition)
- [ ] Directory structure created: `constellations/{name}/characters/`, `.../locations/`, etc.
- [ ] README template copied and canonical source filled in

---

## Phase 1 Workflow

### Step 1: Extract Characters

**From source:** Identify every named character with agency (protagonists, antagonists, major NPCs).

**Create for each:**

```json
{
  "id": "character.{kebab-case-name}",
  "type": "character",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{constellation-name}",
  "tags": ["{constellation-tag}", "role-or-archetype"]
}
```

**Prose sections (stub-level):**
- One sentence: who this character is

**Checklist:**
- [ ] All protagonists extracted
- [ ] All major antagonists extracted
- [ ] All significant NPCs extracted (minimum 1 interaction per character)
- [ ] No characters without a role in the narrative
- [ ] File naming: `character.kebab-case-name.md`
- [ ] All IDs match file names (without prefix)

**Example (Curse of Strahd):**
```
character.strahd-von-zarovich.md (antagonist, vampire lord)
character.ireena-kolyana.md (protagonist ally, damsel in danger)
character.rudolph-van-richten.md (mentor, monster hunter)
```

---

### Step 2: Extract Locations

**From source:** Identify every distinct location where scenes occur.

**Create for each:**

```json
{
  "id": "location.{kebab-case-name}",
  "type": "location",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{constellation-name}",
  "tags": ["{constellation-tag}", "region-or-type"]
}
```

**Prose sections (stub-level):**
- One sentence: what this place is

**Checklist:**
- [ ] Entry point locations (where story begins)
- [ ] Major destination locations (where key scenes happen)
- [ ] Terminal locations (where story ends)
- [ ] Thematic locations (places that appear repeatedly or symbolically)
- [ ] File naming: `location.kebab-case-name.md`
- [ ] All IDs match file names (without prefix)

**Example (Curse of Strahd):**
```
location.svalich-woods.md (entry point, cursed forest)
location.village-of-barovia.md (first settlement)
location.castle-ravenloft.md (climax location)
```

---

### Step 3: Extract Objects

**From source:** Identify significant items, artifacts, capabilities, or mechanics.

Objects include:
- **Artifacts** (magical items, plot devices)
- **Capabilities** (skills, knowledge, powers)
- **Mechanics** (game systems, world rules manifested as objects)
- **Resources** (money, materials, assets)

**Create for each:**

```json
{
  "id": "object.{kebab-case-name}",
  "type": "object",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{constellation-name}",
  "tags": ["{constellation-tag}", "artifact-or-capability"]
}
```

**Prose sections (stub-level):**
- One sentence: what this object is or enables

**Checklist:**
- [ ] All major plot artifacts extracted
- [ ] All significant capabilities/skills extracted
- [ ] All game mechanics that characters interact with extracted
- [ ] No objects without a scene that references them (Phase 3 check)
- [ ] File naming: `object.kebab-case-name.md`
- [ ] All IDs match file names (without prefix)

**Example (Curse of Strahd):**
```
object.tarokka-deck.md (artifact, fortune-telling mechanism)
object.sunsword.md (artifact, weapon against darkness)
object.holy-symbol-of-ravenloft.md (artifact, divine protection)
```

---

### Step 4: Extract Rules

**From source:** Identify constraints, world rules, or non-functional requirements that govern behavior.

Rules include:
- **World rules** (magic doesn't work here, NPCs always betray you)
- **Mechanical rules** (initiative order, damage caps)
- **Constraints** (can't leave the kingdom, time limit)
- **NFRs** (response latency, availability, security)

**Create for each:**

```json
{
  "id": "rule.{kebab-case-name}",
  "type": "rule",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{constellation-name}",
  "tags": ["{constellation-tag}", "constraint-or-mechanic"]
}
```

**Prose sections (stub-level):**
- One sentence: what this rule constrains or enables

**Checklist:**
- [ ] All persistent world rules extracted
- [ ] All significant mechanical constraints extracted
- [ ] All NFRs or availability requirements extracted
- [ ] No rules without a scene that references them (Phase 3 check)
- [ ] File naming: `rule.kebab-case-name.md`
- [ ] All IDs match file names (without prefix)

**Example (Curse of Strahd):**
```
rule.eternal-curse.md (constraint: cannot leave Barovia)
rule.darkness-eternal.md (world rule: sun is always dim)
rule.servants-of-strahd.md (mechanical: minions hunt the party)
```

---

### Step 5: Sketch Story Arcs

**From source:** Identify 3–5 major narrative arcs or user journeys.

**Create for each:**

```json
{
  "id": "story.{kebab-case-name}",
  "type": "story",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{constellation-name}",
  "story_type": "introduction|exploration|climax|resolution",
  "character": "character.{protagonist-id}",
  "scenes": [],
  "tags": ["{constellation-tag}", "arc-theme"]
}
```

**Prose sections (stub-level):**
- One sentence: what this story arc is about
- List of scenes (will be filled in Phase 2)

**Checklist:**
- [ ] Entry story (how character enters the world)
- [ ] 2–3 main stories (core journeys)
- [ ] Exit/climax story (how story concludes)
- [ ] All stories have a protagonist character
- [ ] File naming: `story.kebab-case-name.md`
- [ ] All IDs match file names (without prefix)

**Example (Curse of Strahd):**
```
story.arrival-in-barovia.md (entry arc)
story.tarokka-reading.md (investigation arc)
story.gather-the-allies.md (alliance-building arc)
story.collect-the-artifacts.md (quest arc)
story.assault-on-castle-ravenloft.md (climax arc)
```

---

### Step 6: Sketch Anchor Scenes

**From source:** Identify 5–10 anchor scenes (entry, climax, 2+ terminal endings, major branches).

**Create for each:**

```json
{
  "id": "scene.{kebab-case-name}",
  "type": "scene",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{constellation-name}",
  "primary_character": "character.{id}",
  "location": "location.{id}",
  "object": "object.{id}",
  "scene_type": "entry|climax|decision|combat|revelation",
  "prominence": "major",
  "tags": ["{constellation-tag}", "phase-or-type"]
}
```

**Prose sections (stub-level):**
- One sentence: what happens in this scene

**Checklist:**
- [ ] Entry scene (where story begins)
- [ ] Climax scene (where story peaks)
- [ ] 2+ terminal scenes (victory, failure, alternate ending)
- [ ] 2–3 decision points (where choices matter)
- [ ] File naming: `scene.kebab-case-name.md`
- [ ] All IDs match file names (without prefix)
- [ ] All referenced character/location/object IDs exist

**Example (Curse of Strahd):**
```
scene.entering-svalich-woods.md (entry)
scene.confronting-strahd.md (climax)
scene.strahd-defeated.md (victory ending)
scene.party-consumed-by-darkness.md (failure ending)
scene.strahd-redeemed.md (alternate ending)
```

---

### Step 7: Create README

**Create:** `constellations/{name}/README.md`

**Include:**

```markdown
# {Constellation Name} — Narrative State Machine

## Canonical Source
[Book title, author, edition, key pages]

## Current Status
**Phase:** 1 — Node Extraction (Complete)
**Nodes Authored:** [count by type]
- Characters: X
- Locations: Y
- Objects: Z
- Rules: R
- Stories: S (stub)
- Scenes: C (stub)

## Design Notes
[Why is this story non-linear? What are the core narrative patterns?]

## File Structure
[Directory tree of all node files]

## Next Phase
Phase 2: Author full story arcs and anchor scenes with precondition chains
```

**Checklist:**
- [ ] Canonical source documented (title, author, edition, key chapters)
- [ ] Node count by type filled in
- [ ] Design philosophy explained (why is the story structured this way?)
- [ ] File structure documented
- [ ] Phase 1 marked complete

---

## Quality Gate: Phase 1 Complete

✅ All nodes created for characters, locations, objects, rules  
✅ 5+ story arc stubs  
✅ 5+ anchor scene stubs  
✅ README with canonical source and design notes  
✅ All node IDs match file names (without prefix)  
✅ All referenced IDs exist (grep for broken refs)  
✅ Commit message: `feat(constellation): initialize {name} with Phase 1 foundation`

---

## Example: Curse of Strahd Phase 1

**Commit:** `feat(constellation): initialize curse-of-strahd with Phase 1 foundation`

**Node count:**
- Characters: 4 (Strahd, Ireena, Van Richten, Madam Eva)
- Locations: 2 (Barovia Realm, Castle Ravenloft)
- Objects: 4 (Tarokka Deck, Holy Symbol, Sunsword, Tome of Strahd)
- Rules: 4 (Eternal Curse, Darkness, Servants of Strahd, Strahd's Dominion)
- Stories: 1 stub (Arrival)
- Scenes: 5 stubs (Entry, 3 encounters, Climax)

**Effort:** ~4 hours

**Next:** Phase 2 will expand to 5 stories, 23 anchor scenes, and 4 condition nodes.

---

## Tips for Phase 1

**1. Don't over-author.** A one-sentence description is enough. Save prose for Phase 2 and 3.

**2. Don't create scenes for every interaction.** Only anchor scenes (entry, major decisions, climax, endings). Phase 2 will add detail scenes.

**3. Use status=stub.** This tells Phase 2 and Phase 3 which nodes need expansion.

**4. Reference the source constantly.** If you're unsure whether a character is "significant," ask: does this character appear in 2+ scenes in the source? If yes, extract them.

**5. Don't worry about preconditions yet.** Phase 1 is just existence. Phase 2 adds relationships.

**6. Commit early.** Phase 1 is a good checkpoint. Commit with message: `feat(constellation): initialize {name} with Phase 1 foundation`

---

**Ready?** Use this template as a checklist. Reference Curse of Strahd as you go. Aim for 1–2 days to completion.
