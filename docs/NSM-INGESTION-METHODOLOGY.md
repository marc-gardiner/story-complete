# NSM Ingestion Methodology

**Version:** 1.0  
**Status:** Stable (based on Curse of Strahd Phase 1–3 implementation)  
**Last Updated:** 2026-05-12

## Overview

The NSM Ingestion Methodology is a repeatable 3-phase process for converting narrative source material into a complete, graph-verified Narrative State Machine (NSM) constellation.

This methodology was developed through the Curse of Strahd constellation (2026) and is applicable to any narrative work: D&D campaigns, novels, games, film scripts, user journeys, product flows, or any story with:
- Multiple characters with agency
- Distinct locations or scenes
- Non-linear or choice-driven progression
- Clear victory/failure/alternate ending conditions

## Core Philosophy

An NSM constellation models narrative as a **state machine** where:
- **States** = scenes (atomic interactions, decision points, confrontations)
- **Transitions** = follows_from/leads_to connections
- **Guards** = preconditions (what must be true before a scene can occur)
- **Outputs** = world_change (what facts become true after a scene)

The goal is **graph integrity**: a constellation where every scene is reachable, every precondition is satisfiable, every contradiction is resolved, and every world change is traceable.

## Why Three Phases?

**Phase 1 (Extraction)** produces a skeleton—all nodes exist, all connections are rough. It's fast and achieves 80% coverage with 20% effort.

**Phase 2 (Modeling)** fills in narrative arcs, anchor scenes, and story outcomes. It connects skeleton to behavior and establishes the precondition-to-outcome pattern.

**Phase 3 (Integrity)** closes gaps: completes precondition chains, adds adversarial branches, fixes typos and structural issues, and runs full graph verification. It's the 20% effort that produces 80% integrity.

This separation matters because:
- **Phase 1** can be done by someone unfamiliar with NSM (extractive work)
- **Phase 2** requires narrative judgment (which scenes are "anchors"? what are the terminal states?)
- **Phase 3** is mechanical but critical (fixing broken chains is easier than authoring from scratch)

## The Three Phases

### Phase 1: Node Extraction (Skeleton)

**Input:** Source material (book, game, script, specification document)  
**Output:** Skeleton constellation with all node types present, minimal descriptions, no precondition chains  
**Effort:** ~1–2 days for a 50-node constellation  
**Quality Gate:** Node count by type matches source scope; no broken references

**Deliverables:**
- Character nodes (all named characters mentioned in source)
- Location nodes (all distinct places where scenes occur)
- Object nodes (significant items, artifacts, mechanics)
- Rule nodes (world rules, constraints, non-functional requirements)
- Story skeleton (1–3 high-level story arcs)
- 3–5 anchor scene stubs (entry, climax, ending candidates)
- README documenting canonical source and design notes

**See:** `docs/PHASE-1-TEMPLATE.md`

---

### Phase 2: Narrative Modeling (Story Arcs & Anchor Scenes)

**Input:** Phase 1 skeleton  
**Output:** Complete story arcs with anchor scenes, preconditions, world_change, and terminal endings  
**Effort:** ~3–5 days for a 50-node constellation with 5 story arcs  
**Quality Gate:** All preconditions source from prior scenes; world_change is traceable through the narrative

**Deliverables:**
- 5+ story nodes (user journeys from entry to terminal state)
- 15+ anchor scenes across all arcs
- All scenes have Setup, Interaction, Expected Outcomes, When It Goes Wrong sections
- world_change entries for all scenes (what facts become true after this scene?)
- Preconditions on scenes reference prior scene outcomes
- 2–3 terminal ending scenes (victory, failure, alternate)
- Updated README with current phase status and node count

**Key Pattern: The Tarokka Model**

If your source material has **non-linear branching** (multiple paths, randomization, Tarokka-style fate mechanics), model it as a **world-state setter**:

1. One scene/story produces `condition.` nodes (facts that don't branch downstream)
2. Downstream stories reference conditions as typed preconditions
3. Graph stays flat; no combinatorial explosion

*Example:* Curse of Strahd's Tarokka reading produces 4 condition nodes (artifact locations, ally identity). All artifact-retrieval stories reference these, not branching paths.

**See:** `docs/PHASE-2-TEMPLATE.md`

---

### Phase 3: Graph Repair & Integrity Verification

**Input:** Phase 2 complete story arcs  
**Output:** Graph-verified constellation with no broken references, complete chains, adversarial coverage, and passing integrity checks  
**Effort:** ~2–3 days for a 50-node constellation (mostly verification; fixes are small)  
**Quality Gate:** All 7 integrity checks pass; 0 broken references; 0 circular chains

**Deliverables:**
- Fixed all JSON syntax errors
- Completed all precondition chains (no orphaned scenes)
- Created missing stub objects/characters
- Added 4+ adversarial scene branches (contrasts_with connections)
- Completed all partial character/location definitions
- Ran graph integrity verification (7 checks, all pass)
- Updated README with Phase 3 completion status

**The 7 Integrity Checks:**

1. **Connection References** — All character, location, object, rule IDs in scene headers exist
2. **Satisfiable Preconditions** — Every scene's precondition is producible by a prior scene's world_change
3. **Object Coverage** — Every object has at least one scene
4. **Character Coverage** — Every character appears in at least one story
5. **Rule Coverage** — Every rule is referenced by at least one scene
6. **No Circular Chains** — No follows_from creates a loop
7. **No Unresolved Contradicts** — All contradicts connections are resolved (one scene fixed or both updated with design decision)

**See:** `docs/PHASE-3-TEMPLATE.md`

---

## Example: Curse of Strahd

The Curse of Strahd constellation (2026) followed this methodology and serves as a reference implementation:

| Phase | Dates | Nodes Authored | Key Deliverables |
|-------|-------|---|---|
| Phase 1 | 2026-05-12 | 13 (4 characters, 2 locations, 4 objects, 0 scenes, 1 story, 4 rules) | Skeleton with canonical source and design notes |
| Phase 2 | 2026-05-12 | +42 (5 stories, 23 scenes, 4 conditions) | 5 story arcs, 23 anchor scenes, 3 endings |
| Phase 3 | 2026-05-12 | +10 (+1 character, +4 locations, +9 objects, +4 adversarial scenes) | Complete graph, verified, 65 total nodes |

**Total effort:** ~1 week for a complex D&D campaign with 5 story arcs, 31 scenes, 65 nodes.

---

## Adapting to Your Source Material

### For Game Scenarios (D&D, Warhammer, etc.)

- **Characters** = NPCs, player roles, antagonists
- **Locations** = dungeons, cities, regions
- **Objects** = artifacts, weapons, magical items, encounters
- **Rules** = game mechanics that constrain behavior
- **Stories** = campaign acts or module sequences
- **Scenes** = encounters, decisions, revelations

**Non-linear Pattern:** Use condition nodes for party knowledge (what they've learned about the world, what they've acquired). This models "the dungeon doesn't change, but what the party knows about it does."

### For User Journeys (Product Flows)

- **Characters** = user personas
- **Locations** = pages, screens, states
- **Objects** = features, capabilities, forms
- **Rules** = business rules, constraints, SLAs
- **Stories** = user paths (onboarding, core flow, retention)
- **Scenes** = interactions (sign-up, form submission, decision point)

**Non-linear Pattern:** Use condition nodes for user state (account verified? payment method set? preferences configured?). Downstream scenes reference these, not branching paths.

### For Novels / Screenplays

- **Characters** = all named characters
- **Locations** = all significant places
- **Objects** = significant plot devices, artifacts, props
- **Rules** = world rules, magic systems, constraints
- **Stories** = acts or major arcs
- **Scenes** = chapters or sequence beats

**Non-linear Pattern:** Most narratives are linear (one ending). Model alternate endings as separate terminal scenes if they exist. Use condition nodes for "what the reader/audience knows" if the narrative reveals information gradually.

---

## Common Pitfalls & How to Avoid Them

### Pitfall 1: Combinatorial Explosion (Too Many Branches)

**Problem:** Every choice branches into a new path. A 3-choice story becomes 2³ = 8 paths. A 5-choice story becomes 32 paths.

**Solution:** Use condition nodes. Instead of branching paths, branch world-state facts. Downstream scenes reference the facts, not the branching paths themselves.

*Example (Bad):* Four artifact-retrieval stories, each with a "found" and "not found" branch = 2⁴ = 16 scenes.

*Example (Good):* Tarokka reading produces 4 condition nodes (artifact locations known). All four artifact-retrieval stories are linear; they reference the conditions as preconditions.

### Pitfall 2: Orphaned Scenes (Preconditions That Can't Be Satisfied)

**Problem:** A scene has a precondition that no prior scene produces. The scene is unreachable.

**Solution:** In Phase 3, trace every precondition back to its source. If no source exists, either:
- Author the missing source scene, or
- Remove the precondition (the scene is always reachable), or
- Accept that this is an optional branch (document why)

### Pitfall 3: Typos in Node References

**Problem:** A scene references `character.ireena-kolyan` but the file is `character.ireena-kolyana`. The reference breaks silently.

**Solution:** In Phase 3, grep for all node references and verify they exist. This is mechanical and catches 90% of issues.

### Pitfall 4: Missing Adversarial Coverage

**Problem:** Phase 2 has a "happy path" (party defeats Strahd). But what if they fail? The failure mode is only described in prose, never modeled as a scene.

**Solution:** In Phase 3, for every major happy-path scene, author a contrasting adversarial scene. This produces world_change entries for the failure state, which enables recovery paths or terminal failure.

### Pitfall 5: Incomplete Character/Location Definitions

**Problem:** A character node exists but is a stub (bare JSON, no prose sections).

**Solution:** In Phase 3, identify all stub nodes and expand them fully. A complete node has: Who They Are, What They Want, What Frustrates Them, How They Think, What They Fear, The Anti-Character, Connections.

---

## Templates & Checklists

Use the three phase templates as working documents:

- **`docs/PHASE-1-TEMPLATE.md`** — Extraction checklist and skeleton structure
- **`docs/PHASE-2-TEMPLATE.md`** — Story modeling checklist and arc structure
- **`docs/PHASE-3-TEMPLATE.md`** — Integrity verification checklist and repair guide

Each template includes:
- Step-by-step checklist
- Common patterns and examples
- Example node structures
- Verification criteria

---

## Success Criteria

A constellation is **ready for Phase 4 (tooling)** when:

✅ All 7 integrity checks pass  
✅ No broken node references  
✅ No circular follows_from chains  
✅ All precondition chains are satisfiable  
✅ All stub nodes are completed  
✅ 4+ adversarial scenes exist (contrasts_with connections)  
✅ All characters appear in at least one story  
✅ All objects have at least one scene  
✅ All rules have at least one scene  
✅ README documents canonical source and phase status  
✅ Commit messages follow git conventions  

---

## Next Steps

1. **Use the templates** — Start Phase 1 on your constellation using `docs/PHASE-1-TEMPLATE.md`
2. **Reference Curse of Strahd** — When in doubt, look at how Curse of Strahd handled a similar scenario
3. **Run integrity checks manually** — Don't wait for Phase 3 to discover broken chains; check them as you go
4. **Plan Phase 4 features** — Once a constellation is integrity-verified, build tooling to visualize/validate/execute it

---

**Questions?** See the individual phase templates or examine the Curse of Strahd constellation as a reference implementation.
