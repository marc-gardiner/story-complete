# Curse of Strahd — Narrative State Machine Constellation

## Overview

This constellation models the D&D 5e campaign module "Curse of Strahd" as a narrative state machine. The campaign spans levels 1–10 and follows adventurers drawn into Barovia, a cursed realm ruled by the vampire Strahd von Zarovich. The narrative is non-linear (multiple paths, multiple endings) and driven by player choice, but all paths ultimately converge on confronting Strahd himself.

## Canonical Source

Based on: **Curse of Strahd** (D&D 5e module, Wizards of the Coast, 2016)
- 258 pages
- 13 major locations
- Multiple story arcs and encounter sequences
- Core mechanic: Tarokka card reading determines key locations and NPCs

## Current Status

**Phase:** 2 — Story Arcs and Anchor Scenes (Complete)
**Nodes Authored:** 54
- Characters: 6 (Strahd, Ireena, Van Richten, Madam Eva, Ismark, Ezmerelda)
- Locations: 6 (Barovia realm, Castle Ravenloft, Village of Barovia, Vallaki, Krezk, Svalich Woods)
- Objects: 4 (Tarokka Deck, Holy Symbol, Sunsword, Tome of Strahd)
- Conditions: 4 (Holy Symbol Location Known, Sunsword Location Known, Tome Location Known, Key Ally Identified)
- Stories: 5 (Arrival in Barovia, Tarokka Reading, Gather Allies, Collect Artifacts, Assault on Castle Ravenloft)
- Scenes: 23 anchor scenes across all story arcs
- Rules: 4 (Eternal Curse, Darkness, Servants of Strahd, Strahd's Dominion)

**Next Phase:** Fill precondition chains, author adversarial variants, run full test corpus

## Design Notes

### Why This Story Is Non-Linear

Unlike linear campaigns, Curse of Strahd uses the Tarokka deck to randomize key story elements:
- Which NPC becomes a key ally
- Where critical artifacts are located
- Which villain is the priority target
- Which location holds which treasure

This means the "story" is actually a _state machine_ where scenes can be reached via multiple paths and in different orders, depending on the card reading results and player choices.

### How We're Handling This in SDD

1. **Tarokka as world-state setter** (RESOLVED in Phase 2): The Tarokka reading is a single scene/story that produces four `condition.` nodes representing world-state facts (artifact locations, ally identity). Downstream stories are flat—they reference the conditions as typed preconditions, not as branching paths. This avoids permutative explosion.
2. **Anchor scenes**: High-impact scenes that _must_ happen regardless of Tarokka result (e.g., "Arrival in Barovia," "Confront Strahd"). Phase 2 authored 23 anchor scenes across five story arcs.
3. **World state conditions**: Using `condition.` nodes to track discovered/acquired state, with `world_change` entries on scenes producing those conditions. Enables deterministic typed precondition resolution.

### Connections Philosophy

- Characters are NOT location-specific; they move with the story
- Locations ARE static but lead to each other in a graph
- Rules apply globally or to specific locations (Strahd's Dominion is only in Castle Ravenloft)
- Objects (artifacts) will be tied to specific locations via the Tarokka reading

## Roadmap

### Phase 1 (Complete)
✅ Extract and catalog characters, locations, rules
✅ Author skeleton nodes with minimal precondition complexity
✅ Fixed: typo in `rule.strahd-dominion` reference (was `strahr-dominion`)

### Phase 2 (Complete)
✅ Map 5 story arcs (Arrival, Tarokka, Allies, Artifacts, Assault)
✅ Author 23 anchor scenes across all arcs
✅ Define `world_change` outcomes for each anchor scene
✅ Implement Tarokka as world-state setter using `condition.` nodes (flat graph, no branching explosion)
✅ Create 3 stub character nodes (Ismark, Ezmerelda, referenced but unauthored)
✅ Create 4 object nodes for artifacts and Tarokka mechanism
✅ Create 4 condition nodes for Tarokka outcomes (artifact locations, ally identity)
✅ Model three endings as separate scene nodes (Victory, Tragedy, Redemption)

### Phase 3 (Future)
- [ ] Fill precondition chains between anchors (currently sparse)
- [ ] Author adversarial scene variants and edge-case scenes
- [ ] Complete stub character nodes (Ismark, Ezmerelda)
- [ ] Add object node descriptions for `object.curse-boundary`, `object.village-settlement`, `object.refuge-sought`, `object.journey-north`, `object.expert-hunter`, `object.final-journey`, `object.castle-entrance`, `object.castle-domain`, `object.artifact-trinity`
- [ ] Run full test corpus to validate graph integrity

## Design Decisions (Resolved in Phase 2)

1. **Tarokka Branching**: Modeled as a single `story.tarokka-reading` scene that produces four `condition.` nodes. Downstream stories remain flat, referencing conditions as typed preconditions. Avoids N×M permutative explosion while preserving NSM integrity.

2. **Combat Abstraction**: Individual combat scenes (not world_change abstraction). Scenes like `scene.entering-castle-ravenloft`, `scene.retrieving-sunsword`, and `scene.confronting-strahd` are marked `scene_type: combat` and describe the encounter, expected outcomes, and failure modes. World state changes from combat are captured in `world_change` entries (e.g., `guards-defeated`, `sunsword-acquired`).

3. **Multiple Endings**: Three separate terminal scene nodes:
   - `scene.strahd-defeated` (victory) — Strahd destroyed, curse broken, Barovia freed
   - `scene.party-consumed-by-darkness` (tragedy) — Party falls, Strahd triumphant
   - `scene.strahd-redeemed` (redemption) — Ireena's love or sacrifice redeems Strahd, curse transforms but doesn't break

## File Structure

```
constellations/curse-of-strahd/
├── README.md (this file)
├── characters/ (6 files)
│   ├── character.strahd-von-zarovich.md (active)
│   ├── character.ireena-kolyana.md (active)
│   ├── character.rudolph-van-richten.md (active)
│   ├── character.madam-eva.md (active)
│   ├── character.ismark-kolyanovich.md (stub)
│   └── character.ezmerelda-davenir.md (stub)
├── locations/ (6 files)
│   ├── location.barovia-realm.md (active)
│   ├── location.castle-ravenloft.md (active)
│   ├── location.village-of-barovia.md (active)
│   ├── location.vallaki.md (active)
│   ├── location.krezk.md (active)
│   └── location.svalich-woods.md (stub)
├── objects/ (4 files)
│   ├── object.tarokka-deck.md (active)
│   ├── object.holy-symbol-of-ravenloft.md (active)
│   ├── object.sunsword.md (active)
│   └── object.tome-of-strahd.md (active)
├── conditions/ (4 files)
│   ├── condition.holy-symbol-location-known.md (active)
│   ├── condition.sunsword-location-known.md (active)
│   ├── condition.tome-location-known.md (active)
│   └── condition.key-ally-identified.md (active)
├── stories/ (5 files)
│   ├── story.arrival-in-barovia.md (draft)
│   ├── story.tarokka-reading.md (draft)
│   ├── story.gather-the-allies.md (draft)
│   ├── story.collect-the-artifacts.md (draft)
│   └── story.assault-on-castle-ravenloft.md (draft)
├── scenes/ (23 files)
│   ├── Arrival arc (5): entering-svalich-woods, village-of-barovia-arrival, meeting-ireena-and-ismark, strahd-first-invitation, departure-to-vallaki
│   ├── Tarokka arc (3): finding-madam-eva, tarokka-reading, interpreting-the-reading
│   ├── Allies arc (4): searching-for-van-richten, van-richten-first-contact, convincing-van-richten, ezmerelda-joins
│   ├── Artifacts arc (4): locating-holy-symbol, retrieving-sunsword, retrieving-tome-of-strahd, artifacts-assembled
│   └── Assault arc (7): approaching-castle-ravenloft, entering-castle-ravenloft, navigating-the-castle, confronting-strahd, strahd-defeated, party-consumed-by-darkness, strahd-redeemed
└── rules/ (4 files)
    ├── rule.eternal-curse.md (active)
    ├── rule.darkness-eternal.md (active)
    ├── rule.servants-of-strahd.md (active)
    └── rule.strahd-dominion.md (active)
```

## How To Navigate This Constellation

**For Stakeholders:** Read the story nodes (TBA) to understand the complete journey. Each story summarizes the character's experience end-to-end.

**For Designers:** Read the character and location nodes first to understand the world. Then read the rule nodes to understand constraints. Then read the story and scene nodes to see how they chain.

**For Evaluators/Testers:** The scenes are the fixtures. Start with the Setup section to understand inputs, then Expected Outcomes to understand assertions, then When It Goes Wrong for adversarial cases.

---

**Constellation Created:** 2026-05-12  
**Phase 1 Completed:** 2026-05-12  
**Phase 2 Completed:** 2026-05-12  
**Last Updated:** 2026-05-12  
**Phase Status:** 2 of 3 (Story Arcs and Anchor Scenes)
