# Phase 3 Template: Graph Repair & Integrity Verification

**Duration:** 2–3 days  
**Effort:** Mechanical (verification, fixing, testing)  
**Input:** Phase 2 complete story arcs  
**Output:** Graph-verified constellation with all 7 integrity checks passing  
**Reference:** `constellations/curse-of-strahd/` Phase 3 completion

---

## Pre-Flight Checklist

- [ ] Phase 2 complete (all stories and anchor scenes authored)
- [ ] All precondition chains reviewed (no orphaned scenes)
- [ ] All node files committed
- [ ] No merge conflicts or uncommitted changes

---

## The 7 Integrity Checks

Phase 3 verifies constellation integrity through 7 systematic checks. **All must pass before moving to Phase 4.**

### Check 1: Connection References Resolve

**Verify:** Every character, location, object, and rule ID referenced in scene/story headers exists.

**How to verify:**

1. **Extract all references:** Grep for all `character.`, `location.`, `object.`, `rule.` patterns in scene/story files
2. **Check existence:** For each reference, verify the corresponding file exists
   - `character.returning-student` → does `characters/character.returning-student.md` exist?
   - `location.barovia-realm` → does `locations/location.barovia-realm.md` exist?
3. **Report broken references:** List any ID that doesn't resolve

**Example (Bash):**
```bash
grep -r "character\." constellations/curse-of-strahd/scenes/ | \
  grep -oP 'character\.[a-z0-9\-]+' | sort -u > /tmp/referenced.txt

ls constellations/curse-of-strahd/characters/ | \
  sed 's/character\.//' | sed 's/\.md//' | sort -u > /tmp/existing.txt

comm -23 /tmp/referenced.txt /tmp/existing.txt  # Show missing
```

**Checklist:**
- [ ] All character references exist
- [ ] All location references exist
- [ ] All object references exist
- [ ] All rule references exist
- [ ] No missing file errors

**Common fixes:**
- Typo in reference (e.g., `character.ireena-kolyan` instead of `character.ireena-kolyana`)
- Missing file (create it or remove the reference)

---

### Check 2: Precondition Chains Are Satisfiable

**Verify:** Every scene's precondition can be produced by a prior scene's world_change.

**How to verify:**

1. **For each scene with preconditions:**
   - Extract the precondition's source and outcome ID
   - Find the source scene file
   - Check if source scene's world_change includes that outcome ID
   - Check if source scene appears before this scene in the story arc

2. **Trace the chain:**
   - Entry scene: should have empty preconditions `[]`
   - Downstream scenes: each precondition must source from a preceding scene

3. **Report unsatisfiable preconditions:** List scenes where preconditions can't be satisfied

**Example (Manual):**

```
scene.confronting-strahd has precondition:
  { "source": "scene.navigating-the-castle", "outcome": "strahd-engaged" }

Check: does scene.navigating-the-castle have world_change with "strahd-engaged"?
  YES ✓ (world_change: [{ "id": "strahd-engaged", ... }])

Check: does scene.navigating-the-castle come before scene.confronting-strahd?
  YES ✓ (follows_from chain: entering-castle → navigating → confronting)
```

**Checklist:**
- [ ] All preconditions reference existing scenes
- [ ] All preconditions reference existing outcome IDs in source scene's world_change
- [ ] All precondition sources precede the dependent scene in the story arc
- [ ] No circular precondition chains (A depends on B, B depends on A)
- [ ] Entry scenes have empty preconditions

**Common fixes:**
- Typo in source scene ID (e.g., `scene.tarokka-reading` vs. `scene.interpreting-the-reading`)
- Typo in outcome ID (check spelling exactly)
- Missing outcome: add it to source scene's world_change
- Precondition from wrong scene: trace back and fix the source

---

### Check 3: Every Object Has at Least One Scene

**Verify:** Every object node is referenced by at least one scene.

**How to verify:**

1. **List all objects:** `ls constellations/{name}/objects/*.md`
2. **For each object, grep for references:** `grep -r "object.{name}" scenes/`
3. **Report unused objects:** Any object with 0 references

**Example:**
```bash
for obj in constellations/curse-of-strahd/objects/object.*.md; do
  objname=$(basename "$obj" | sed 's/object\.//' | sed 's/\.md//')
  count=$(grep -r "object.$objname" constellations/curse-of-strahd/scenes/ | wc -l)
  if [ $count -eq 0 ]; then
    echo "UNUSED: object.$objname"
  fi
done
```

**Checklist:**
- [ ] All objects have at least one scene reference
- [ ] No unused objects in the constellation
- [ ] If an object has no scene, either:
  - Add a scene that references it, or
  - Delete the object, or
  - Accept it as a stub for future use (document why)

**Common fixes:**
- Object referenced but misspelled in scene (fix the reference)
- Object not actually needed (delete it)
- Object needs a scene authored (add one in Phase 3 or mark as future stub)

---

### Check 4: Every Character Appears in at Least One Story

**Verify:** Every character node is mentioned in at least one story's scenes.

**How to verify:**

1. **List all characters:** `ls characters/character.*.md`
2. **For each character, grep for references in scenes:** `grep -r "character.{name}" scenes/`
3. **For each character, check which stories their scenes belong to**
4. **Report isolated characters:** Any character in 0 stories

**Checklist:**
- [ ] All characters appear in at least one story
- [ ] No isolated character nodes
- [ ] If a character has no story, either:
  - Add them to a scene in an existing story, or
  - Delete the character, or
  - Accept as a stub for future introduction

---

### Check 5: Every Rule Is Referenced by at Least One Scene

**Verify:** Every rule node is applied in at least one scene.

**How to verify:**

1. **List all rules:** `ls rules/rule.*.md`
2. **For each rule, grep for references in scene `rules_in_effect` arrays:** `grep -r "rule.{name}" scenes/`
3. **Report unused rules:** Any rule with 0 references

**Checklist:**
- [ ] All rules have at least one scene where `rules_in_effect` includes them
- [ ] No unused rule nodes
- [ ] If a rule has no scene, either:
  - Add it to a scene's rules_in_effect, or
  - Delete the rule, or
  - Accept as a stub for future use

---

### Check 6: No Circular Follows_From Chains

**Verify:** No scene/story creates a loop in the `follows_from` graph.

**How to verify:**

1. **Extract all follows_from relationships**
2. **Build a directed graph:** A → B if A follows_from B
3. **Check for cycles:** If any node points back to itself (directly or transitively), it's a cycle

**Example (Manual):**
```
scene.entering-svalich-woods (follows_from: []) → entry point ✓
scene.village-of-barovia (follows_from: [scene.entering-svalich-woods]) ✓
scene.meeting-ireena (follows_from: [scene.village-of-barovia]) ✓
...no loop detected
```

**Example (Bad):**
```
scene.A (follows_from: [scene.B])
scene.B (follows_from: [scene.C])
scene.C (follows_from: [scene.A])  ← CYCLE! A → B → C → A
```

**Checklist:**
- [ ] All follows_from chains are acyclic
- [ ] At least one scene has follows_from: [] (entry point)
- [ ] All terminal scenes are reachable without going backwards

**Common fixes:**
- Remove a follows_from edge that creates the loop
- Verify the narrative order is correct (should A really follow B?)

---

### Check 7: No Unresolved Contradicts Connections

**Verify:** Every `contradicts` connection is resolved (one scene fixed or design decision documented).

**How to verify:**

1. **Search for all contradicts connections:** `grep -r "contradicts" constellations/{name}/`
2. **For each contradiction, verify it's resolved:**
   - Is one of the contradicting scenes fixed/removed? OR
   - Is a design decision documented in both scenes explaining why both exist?

**Checklist:**
- [ ] No unresolved contradicts connections exist
- [ ] All contradictions are either:
  - Resolved (one scene corrected, or both updated with decision note), or
  - Documented with an explanation of why both exist

**Common fixes:**
- Review the two contradicting scenes
- Determine which one is correct (or if both can coexist)
- Update or remove one
- Document the decision in the scenes' prose if both remain

---

## Step-by-Step Phase 3 Workflow

### Step 1: Fix JSON Syntax Errors

**Search for common errors:**

1. **Stray trailing quotes:** `"pass_threshold": 1.0",` → should be `"pass_threshold": 1.0,`
2. **Unclosed arrays:** `"rules_in_effect": ["rule.eternal-curse"` → should have closing `]`
3. **Typos in field names:** `"precondtions"` → should be `"preconditions"`

**Fix and verify:**

```bash
# Search for stray trailing quotes
grep -r "1.0\"," constellations/curse-of-strahd/scenes/

# Fix each occurrence and test JSON validity
python3 -m json.tool constellations/curse-of-strahd/scenes/scene.*.md
```

**Checklist:**
- [ ] All scene files have valid JSON headers
- [ ] No stray quotes or unclosed brackets
- [ ] `python3 -m json.tool` validates all JSON successfully

---

### Step 2: Complete Precondition Chains

**For each scene with a broken precondition:**

1. **Identify the broken chain:** Which outcome can't be produced?
2. **Options:**
   - **Add the outcome** to source scene's world_change
   - **Fix the precondition** to reference the correct source/outcome
   - **Remove the precondition** if it's not actually required
   - **Author the missing source scene** if it should exist but doesn't

**Example (Curse of Strahd):**

Problem: `scene.artifacts-assembled` has precondition `scene.locating-holy-symbol` producing `holy-symbol-acquired`, but that outcome doesn't exist in scene.locating-holy-symbol.

Solution: Add to scene.locating-holy-symbol's world_change:
```json
{
  "id": "holy-symbol-acquired",
  "description": "The party has located and obtained the holy symbol of Ravenloft"
}
```

**Checklist:**
- [ ] All preconditions trace back to valid sources
- [ ] All referenced outcomes exist in source scenes
- [ ] No orphaned scenes (preconditions that can't be satisfied)
- [ ] Precondition chains form a DAG (directed acyclic graph)

---

### Step 3: Create Missing Objects (Stubs)

**From Check 3, if objects don't have scenes:**

1. **For each unused object:**
   - Author a stub scene that references it (if it should exist), OR
   - Delete it (if it's truly unused)

2. **Create stub object nodes** for structural objects that don't have full definitions yet:

```json
{
  "id": "object.{name}",
  "type": "object",
  "version": "1.0",
  "status": "stub",
  "owned_by": "{constellation}",
  "tags": ["{tag}"]
}
```

**Checklist:**
- [ ] All objects referenced in scenes have files
- [ ] All objects have at least one scene reference
- [ ] Stub objects are labeled as such

---

### Step 4: Add Adversarial Scenes (4+ scenes)

**For each major happy-path scene, create a contrasting adversarial variant.**

**Pattern:**

```json
{
  "id": "scene.{name}-adversarial",
  "scene_type": "adversarial",
  "world_change": [
    { "id": "failure-outcome-1", "description": "..." },
    { "id": "failure-outcome-2", "description": "..." }
  ],
  "connections": {
    "contrasts_with": ["scene.original-happy-path"]
  }
}
```

**Examples (Curse of Strahd):**

| Happy Path | Adversarial Branch |
|---|---|
| scene.entering-svalich-woods | scene.svalich-woods-exhausted (party exhausts resources) |
| scene.convincing-van-richten | scene.van-richten-refuses (alliance fails) |
| scene.retrieving-sunsword | scene.artifact-lost-to-strahd (Strahd steals it) |
| scene.approaching-castle-ravenloft | scene.premature-castle-assault (party not ready, fails) |

**Checklist:**
- [ ] At least 4 adversarial scenes created
- [ ] Each has contrasts_with pointing to happy-path scene
- [ ] Each produces world_change outcomes for failure state
- [ ] Adversarial outcomes can lead to recovery or terminal failure

---

### Step 5: Complete Stub Nodes

**From Phase 2, any character/location/object/rule node marked `status: stub`:**

1. **Identify all stubs:** `grep -r "\"status\": \"stub\"" constellations/{name}/`
2. **For each stub, expand to full node:**

**Character full definition:**
```markdown
## Who They Are
[1–2 sentences]

## What They Want
[1–2 sentences]

## What Frustrates Them
[1–2 sentences]

## How They Think
[1–2 sentences]

## What They Fear Getting Wrong
[1–2 sentences]

## The Anti-Character
[Describe who they are NOT]

## Connections
[appears_in, shares_scenes_with]
```

**Location full definition:**
```markdown
## What This Place Is
[1–2 sentences]

## The Atmosphere
[1–2 sentences]

## What Is Present Here
[What can characters interact with?]

## How You Arrive
[How do characters get here?]

## How You Leave
[How do characters exit?]

## Connections
[reached_from, leads_to, characters_who_visit, rules_in_effect]
```

**Checklist:**
- [ ] All character stubs expanded to full
- [ ] All location stubs expanded to full
- [ ] All object stubs expanded to full (at minimum: one sentence each)
- [ ] All rule stubs expanded to full (at minimum: one sentence each)
- [ ] All nodes have Connections section

---

### Step 6: Run Integrity Verification

**Execute all 7 checks manually:**

1. **Check 1:** Extract all references, verify files exist
2. **Check 2:** Trace all precondition chains, verify satisfiability
3. **Check 3:** List all objects, verify they appear in scenes
4. **Check 4:** List all characters, verify they appear in stories
5. **Check 5:** List all rules, verify they appear in scenes
6. **Check 6:** Build follows_from graph, check for cycles
7. **Check 7:** Search for contradicts, verify all resolved

**Document results:** Create a file `constellations/{name}/PHASE-3-VERIFICATION.md` with:
- Date of verification
- Results of all 7 checks
- Any issues found and fixed
- Signature line indicating all checks pass

**Checklist:**
- [ ] Check 1: All references resolve ✓
- [ ] Check 2: All preconditions satisfiable ✓
- [ ] Check 3: All objects have scenes ✓
- [ ] Check 4: All characters have stories ✓
- [ ] Check 5: All rules have scenes ✓
- [ ] Check 6: No circular chains ✓
- [ ] Check 7: No unresolved contradicts ✓

---

### Step 7: Update README

**Update:** `constellations/{name}/README.md`

```markdown
**Phase:** 3 — Graph Repair & Verification (Complete)
**Nodes Total:** [final count by type]
**Status:** Ready for Phase 4 (Tooling)

## Verification Results

All 7 integrity checks pass:
✓ Connection references resolve
✓ Precondition chains are satisfiable
✓ Every object has at least one scene
✓ Every character appears in at least one story
✓ Every rule is referenced by at least one scene
✓ No circular follows_from chains
✓ No unresolved contradicts connections

**Last Verified:** [date]
```

---

## Quality Gate: Phase 3 Complete

✅ All JSON syntax errors fixed  
✅ All precondition chains complete and satisfiable  
✅ All missing objects created (stubs or full)  
✅ 4+ adversarial scenes with contrasts_with connections  
✅ All stub nodes completed to full definitions  
✅ All 7 integrity checks passing  
✅ README updated with Phase 3 completion status  
✅ Commit message: `feat(constellation): complete Phase 3 graph repair and coverage for {name}`

---

## Example: Curse of Strahd Phase 3

**Commit:** `feat(constellation): complete Phase 3 graph repair and coverage for curse-of-strahd`

**Changes made:**
- Fixed 16 JSON syntax errors
- Fixed 6 precondition chain issues
- Created 11 missing objects (4 active, 5 stubs, 2 in scene headers)
- Created 4 adversarial scenes
- Completed 3 stub characters/locations
- Created 1 missing protagonist character (character.returning-student)
- Verified all 7 integrity checks pass

**Total nodes:**
- Phase 1: 13 nodes
- Phase 2: +42 nodes (55 total)
- Phase 3: +10 nodes (65 total)

**Effort:** ~2 days (mostly verification; fixes are small)

---

## Tips for Phase 3

**1. Automate where possible.** Grep for references, use JSON validators, write scripts to check chains. This is mechanical work.

**2. Don't rewrite Phase 2.** If precondition chains are broken, fix the chains, don't rewrite the scenes. Phase 3 is repair, not redesign.

**3. Adversarial scenes are fast.** They often mirror happy-path scenes with different outcomes. Write them quickly; don't overthink.

**4. Test incrementally.** After each fix, run the relevant integrity check. Don't batch fixes; verify as you go.

**5. Document decisions.** If you choose to accept an unusual structure (e.g., a condition that doesn't branch all paths), document it in the README and the affected scene prose.

**6. Commit incrementally.** Phase 3 produces many small fixes. Commit in groups:
   - `fix(scene): fix JSON syntax errors in 16 scene files`
   - `fix(scene): complete precondition chains (6 fixes)`
   - `feat(object): create 11 missing objects`
   - `feat(scene): add 4 adversarial scenes`
   - `refactor(character): complete 3 stub nodes`

**7. Reference Curse of Strahd.** When in doubt, look at how Curse of Strahd resolved a similar integrity issue.

---

**Ready?** Use this template as a checklist. Expect 2–3 days of systematic verification and mechanical fixes. All 7 checks must pass before committing.

**When Phase 3 is complete, the constellation is ready for Phase 4 (Tooling).**
