# Phase 2 Template: Narrative Modeling (Story Arcs & Anchor Scenes)

**Duration:** 3–5 days  
**Effort:** Medium (narrative judgment required)  
**Input:** Phase 1 skeleton  
**Output:** Complete story arcs with anchor scenes, preconditions, world_change, terminal endings  
**Reference:** `constellations/curse-of-strahd/` Phase 2 state

---

## Pre-Flight Checklist

- [ ] Phase 1 complete (all skeleton nodes exist)
- [ ] Source material re-read and narrative structure understood
- [ ] Story arcs identified (entry, main paths, exits)
- [ ] Terminal endings identified (2+ possible outcomes)
- [ ] Anchor scenes listed (minimum 3 per story arc)

---

## Phase 2 Workflow

### Step 1: Complete Story Arcs

**Expand each story stub to a full story node.**

**For each story, add:**

```json
{
  "id": "story.{kebab-case-name}",
  "type": "story",
  "version": "1.0",
  "status": "draft",
  "owned_by": "{constellation-name}",
  "story_type": "introduction|alliance-building|investigation|artifact-hunt|climax|resolution",
  "character": "character.{protagonist-id}",
  "scenes": ["scene.id-1", "scene.id-2", "..."],
  "entry_conditions": [
    { "source": "scene.prior-scene", "outcome": "some-outcome" }
  ],
  "world_effects": [
    "The party has learned X",
    "The party now has Y",
    "Z is no longer true"
  ],
  "connections": {
    "follows_from": ["story.id"],
    "leads_to": ["story.id"],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```

**Prose sections:**

```markdown
# Story: {Name}

## What This Story Is About
[2–3 sentences: the emotional/narrative core]

## Why It Matters
[1–2 sentences: how does this story impact the overall journey?]

## Scenes
1. `scene.id-1` — What happens
2. `scene.id-2` — What happens next
3. `scene.id-3` — Climax or resolution

## Connections
Follows from: `story.prior`
Leads to: `story.next`

## Entry Conditions
This story cannot begin until:
- [typed precondition: source scene + outcome]

## World Effects
After this story:
- [world fact 1]
- [world fact 2]
```

**Checklist for each story:**
- [ ] All scenes for this story listed in order
- [ ] Entry conditions specified (what must be true before this story starts?)
- [ ] World effects listed (what becomes true after this story?)
- [ ] Follows_from and leads_to connections set
- [ ] Prose sections filled (What/Why/Scenes/Connections)
- [ ] At least one character appears in all scenes

**Example (Curse of Strahd):**

```markdown
# Story: Gather the Allies

Scenes: searching-for-van-richten → van-richten-first-contact → convincing-van-richten → ezmerelda-joins

Entry conditions: scene.tarokka-reading produced outcome key-ally-identified

World effects: van-richten-allied, ezmerelda-allied, the party has expert knowledge

Follows from: story.tarokka-reading
Leads to: story.assault-on-castle-ravenloft
```

---

### Step 2: Author Anchor Scenes

**For each anchor scene, expand from stub to full scene node.**

**Scene node structure:**

```json
{
  "id": "scene.{kebab-case-name}",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "{constellation-name}",
  "primary_character": "character.{id}",
  "secondary_characters": ["character.id-1", "character.id-2"],
  "location": "location.{id}",
  "object": "object.{id}",
  "scene_type": "entry|combat|investigation|revelation|decision|climax|victory|tragedy|redemption|adversarial",
  "prominence": "major|moderate",
  "pass_threshold": 1.0,
  "tags": ["{constellation-tag}", "arc-tag", "scene-type-tag"],
  "world_change": [
    {
      "id": "outcome-id-1",
      "description": "What becomes true after this scene"
    }
  ],
  "preconditions": [
    { "source": "scene.prior-id", "outcome": "prior-outcome-id" }
  ],
  "connections": {
    "follows_from": ["scene.id"],
    "leads_to": ["scene.id"],
    "contrasts_with": [],
    "rules_in_effect": ["rule.id"]
  }
}
```

**Prose sections:**

```markdown
# Scene: {Name}

## Setup
[2–3 sentences: what is the party walking into? What do they see/hear/feel?]

## The Interaction
[2–4 sentences: what happens? What choices/conflicts arise?]

## Expected Outcomes
- **Severity: blocking** — [What must happen for success?]
- **Severity: warning** — [What's the risk/cost?]

## When It Goes Wrong
[1–2 sentences: what's the failure mode? What could go sideways?]

## World Change
[2–3 sentences: what facts become true after this scene?]
- outcome-id-1: description
- outcome-id-2: description

## Connections
Follows from: `scene.id`
Leads to: `scene.id`
```

**Checklist for each anchor scene:**
- [ ] Setup section describes the entry state
- [ ] Interaction section describes what happens
- [ ] Expected Outcomes section lists what success looks like (blocking, warning, info)
- [ ] When It Goes Wrong section describes failure mode
- [ ] World Change section lists all outcome IDs and descriptions
- [ ] Preconditions reference prior scene outcomes (or empty for entry scenes)
- [ ] All referenced character/location/object/rule IDs exist
- [ ] Scene type is accurate (combat vs. revelation vs. decision, etc.)
- [ ] Pass threshold is 1.0 (anchor scenes always have clear success criteria)

**Example (Curse of Strahd):**

```json
{
  "id": "scene.confronting-strahd",
  "primary_character": "character.returning-student",
  "secondary_characters": ["character.strahd-von-zarovich", "character.ireena-kolyana"],
  "location": "location.castle-ravenloft",
  "object": "object.sunsword",
  "scene_type": "climax",
  "world_change": [
    { "id": "strahd-defeated", "description": "Strahd destroyed" },
    { "id": "party-defeated", "description": "Party falls" },
    { "id": "strahd-redeemed", "description": "Strahd redeemed" }
  ],
  "preconditions": [
    { "source": "scene.navigating-the-castle", "outcome": "strahd-engaged" }
  ]
}
```

---

### Step 3: Model Non-Linear Branching (If Applicable)

**If your source has Tarokka-style branching (randomization, non-linear paths):**

**Pattern: Create condition nodes.**

```json
{
  "id": "condition.{fact-name}",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "{constellation-name}",
  "tags": ["{constellation-tag}", "world-state"]
}
```

**Prose:**

```markdown
# Condition: {Fact Name}

This condition is true when: [description of the world state]
Produced by: scene.tarokka-reading (outcome: some-outcome)
Referenced by: [all downstream scenes that depend on this fact]
```

**How it works:**

1. **One scene produces conditions:** `scene.tarokka-reading` produces 4 condition nodes (artifact locations, ally identity)
2. **Downstream scenes reference conditions as preconditions:**
   - `scene.locating-holy-symbol` has precondition: `{ "source": "scene.tarokka-reading", "outcome": "holy-symbol-location-known" }`
3. **Graph stays flat:** No branching paths, just conditional gates

**Checklist:**
- [ ] Non-linear branching point identified (Tarokka, prophecy, choice)
- [ ] World-state facts extracted as condition nodes
- [ ] Downstream scenes reference conditions as preconditions
- [ ] No 2^n combinatorial paths (only flat references)

**Example (Curse of Strahd):**

```
condition.holy-symbol-location-known
condition.sunsword-location-known
condition.tome-location-known
condition.key-ally-identified

All produced by: scene.tarokka-reading
Referenced by: scene.locating-holy-symbol, scene.retrieving-sunsword, etc.
```

---

### Step 4: Author Terminal Endings

**Identify 2+ possible endings. Author each as a separate scene.**

**Victory ending:**

```json
{
  "id": "scene.strahd-defeated",
  "scene_type": "victory",
  "world_change": [
    { "id": "strahd-destroyed", "description": "Enemy defeated" },
    { "id": "curse-broken", "description": "Curse lifted" }
  ],
  "preconditions": [
    { "source": "scene.confronting-strahd", "outcome": "strahd-defeated" }
  ]
}
```

**Failure/Tragedy ending:**

```json
{
  "id": "scene.party-defeated",
  "scene_type": "tragedy",
  "world_change": [
    { "id": "party-defeated", "description": "Party falls" },
    { "id": "darkness-eternal", "description": "Darkness persists" }
  ],
  "preconditions": [
    { "source": "scene.confronting-strahd", "outcome": "party-defeated" }
  ]
}
```

**Alternate ending (if applicable):**

```json
{
  "id": "scene.strahd-redeemed",
  "scene_type": "redemption",
  "world_change": [
    { "id": "strahd-redeemed", "description": "Enemy redeemed" },
    { "id": "curse-transformed", "description": "Curse changes, not breaks" }
  ],
  "preconditions": [
    { "source": "scene.confronting-strahd", "outcome": "strahd-redeemed" }
  ]
}
```

**Checklist:**
- [ ] Victory ending scene exists and is terminal
- [ ] Failure/tragedy ending exists and is terminal
- [ ] (Optional) Alternate ending exists if story has 3+ possible outcomes
- [ ] Each ending's preconditions source from the climax scene
- [ ] Each ending produces world_change outcomes

---

### Step 5: Populate Condition Nodes (If Used)

**Create full condition nodes** (not stubs).

```markdown
# Condition: Holy Symbol Location Known

## What This Means
The party has learned (via the Tarokka reading) where the holy symbol of Ravenloft rests. This is a fixed fact—not prophecy, but revelation of what already is.

## Who Knows This
The party and Madam Eva. Possibly others who consulted the reading before.

## Consequences
The party can now seek the holy symbol without wandering randomly. The location is fixed for this run of the narrative.

## Produced By
scene.tarokka-reading (outcome: holy-symbol-location-known)

## Referenced By
scene.locating-holy-symbol (precondition: must know location before searching)
scene.interpreting-the-reading (precondition: is part of the reading results)
```

**Checklist:**
- [ ] All condition nodes have What/Who/Consequences sections
- [ ] Produced by and Referenced by sections list dependent scenes
- [ ] Conditions are world-state facts, not narrative actions

---

### Step 6: Update README

**Update:** `constellations/{name}/README.md`

**Change Phase from 1 to 2:**

```markdown
**Phase:** 2 — Story Arcs and Anchor Scenes (Complete)
**Nodes Authored:** [new count]
- Characters: X
- Locations: Y
- Objects: Z
- Conditions: C
- Rules: R
- Stories: S (all full)
- Scenes: SC (anchor scenes full)

**Next Phase:** Fill precondition chains, complete all scene descriptions, add adversarial variants
```

**Add Design Notes section:**

```markdown
### How We're Handling Non-Linear Branching

[Description of your Tarokka pattern or choice system]

### Narrative Arcs

[Summary of your 5 stories and how they connect]

### Multiple Endings

[Summary of your 2+ terminal states]
```

---

## Quality Gate: Phase 2 Complete

✅ All 5+ stories have full nodes with entry conditions and world effects  
✅ All anchor scenes (15+) have full Setup/Interaction/Outcomes/World Change sections  
✅ All preconditions source from prior scene outcomes (typed preconditions)  
✅ All world_change outcomes are traceable through the narrative  
✅ 2+ terminal ending scenes exist  
✅ Condition nodes created (if using Tarokka pattern)  
✅ All referenced character/location/object/rule IDs exist  
✅ README updated with Phase 2 completion status  
✅ Commit message: `feat(scene): add 5 story arcs and 23 anchor scenes for {name}`

---

## Example: Curse of Strahd Phase 2

**Commit:** `feat(scene): map 5 story arcs and author 23 anchor scenes for curse-of-strahd`

**Node count added:**
- Stories: 5 (all full)
- Scenes: 23 anchor scenes
- Conditions: 4 (Tarokka outcomes)

**Stories:**
1. arrival-in-barovia (5 scenes)
2. tarokka-reading (3 scenes)
3. gather-the-allies (4 scenes)
4. collect-the-artifacts (4 scenes)
5. assault-on-castle-ravenloft (7 scenes + 3 endings)

**Effort:** ~4 days

**Next:** Phase 3 will fix precondition chains, add adversarial scenes, complete stubs, and verify graph integrity.

---

## Tips for Phase 2

**1. Write Setup before Interaction.** The setup must clearly establish preconditions; the interaction shows what happens next.

**2. Outcomes are assertions, not narration.** Don't write "The party defeats the guards and exits the castle." Write "The party has breached the castle defenses and entered the main hall."

**3. World_change is a fact list, not a story.** Each outcome should be one sentence, stating what becomes true (or false) after this scene.

**4. Preconditions are guards, not backstory.** If a scene has a precondition, that fact must exist before the scene can happen. If the precondition is not always relevant, remove it.

**5. Use scene_type intentionally.** `combat`, `decision`, `revelation`, `entry`, `climax` all have different narrative weight. Choose accurately.

**6. Commit after each story arc.** Don't wait until all 5 stories are done. Commit incrementally:
   - `feat(story): add story.arrival-in-barovia`
   - `feat(scene): add arrival arc scenes (5 scenes)`
   - Then move to next arc

**7. Anchor scenes only.** Don't author every minor scene. Phase 3 can add detail/transition scenes if needed. Focus on scenes where:
   - Decisions are made
   - Relationships change
   - Information is revealed
   - Combat happens
   - World state shifts

**8. Reference Curse of Strahd constantly.** When in doubt about structure, look at how Curse of Strahd modeled a similar scenario.

---

**Ready?** Use this template as a checklist. Expect 3–5 days of work. Reference Curse of Strahd as your gold standard.
