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

**Phase:** 1 — Foundation (characters, locations, rules)
**Nodes Authored:** 13
- Characters: 4 (Strahd, Ireena, Van Richten, Madam Eva)
- Locations: 5 (Barovia realm, Castle Ravenloft, Village of Barovia, Vallaki, Krezk)
- Rules: 4 (Eternal Curse, Darkness, Servants of Strahd, Strahd's Dominion)

**Next Phase:** Map story arcs and anchor scenes (Arrival, Find Allies, Gather Artifacts, Assault Castle)

## Design Notes

### Why This Story Is Non-Linear

Unlike linear campaigns, Curse of Strahd uses the Tarokka deck to randomize key story elements:
- Which NPC becomes a key ally
- Where critical artifacts are located
- Which villain is the priority target
- Which location holds which treasure

This means the "story" is actually a _state machine_ where scenes can be reached via multiple paths and in different orders, depending on the card reading results and player choices.

### How We're Handling This in SDD

1. **Stub approach for Tarokka variants**: Each Tarokka result path will eventually become a branching story with its own scene sequence
2. **Anchor scenes**: High-impact scenes that _must_ happen regardless of Tarokka result (e.g., "Arrival in Barovia," "Confront Strahd")
3. **World state conditions**: Using `world_change` to track what has been discovered/acquired, which affects preconditions for later scenes

### Connections Philosophy

- Characters are NOT location-specific; they move with the story
- Locations ARE static but lead to each other in a graph
- Rules apply globally or to specific locations (Strahd's Dominion is only in Castle Ravenloft)
- Objects (artifacts) will be tied to specific locations via the Tarokka reading

## Roadmap

### Phase 1 (Complete)
✅ Extract and catalog characters, locations, rules
✅ Author skeleton nodes with minimal precondition complexity

### Phase 2 (In Progress)
- [ ] Map 4–6 story arcs
- [ ] Author 5–10 anchor scenes per arc
- [ ] Define world_change for each anchor scene
- [ ] Create Tarokka branching logic

### Phase 3 (Future)
- [ ] Fill precondition chains between anchors
- [ ] Author adversarial scene variants
- [ ] Create object nodes for artifacts
- [ ] Run full test corpus

## Key Questions / Open Issues

1. **Tarokka Branching**: Should we model each Tarokka result as a separate story, or as conditional branches within one story?
2. **Combat Abstraction**: Should combat encounters be scenes, or should we abstract them as world_change entries (e.g., "party defeated bandits at Tsolenka Pass")?
3. **Multiple Endings**: Strahd can be defeated, redeemed (Shared Ending), or drive the party to despair (Tragedy ending). How do these map to story outcomes?

## File Structure

```
constellations/curse-of-strahd/
├── README.md (this file)
├── characters/
│   ├── character.strahd-von-zarovich.md
│   ├── character.ireena-kolyana.md
│   ├── character.rudolph-van-richten.md
│   ├── character.madam-eva.md
│   └── [others TBA]
├── locations/
│   ├── location.barovia-realm.md
│   ├── location.castle-ravenloft.md
│   ├── location.village-of-barovia.md
│   ├── location.vallaki.md
│   ├── location.krezk.md
│   └── [others TBA]
├── objects/
│   └── [artifact nodes TBA in Phase 2]
├── scenes/
│   └── [scene nodes TBA in Phase 2]
├── stories/
│   └── [story nodes TBA in Phase 2]
└── rules/
    ├── rule.eternal-curse.md
    ├── rule.darkness-eternal.md
    ├── rule.servants-of-strahd.md
    └── rule.strahd-dominion.md
```

## How To Navigate This Constellation

**For Stakeholders:** Read the story nodes (TBA) to understand the complete journey. Each story summarizes the character's experience end-to-end.

**For Designers:** Read the character and location nodes first to understand the world. Then read the rule nodes to understand constraints. Then read the story and scene nodes to see how they chain.

**For Evaluators/Testers:** The scenes are the fixtures. Start with the Setup section to understand inputs, then Expected Outcomes to understand assertions, then When It Goes Wrong for adversarial cases.

---

**Constellation Created:** 2026-05-12  
**Last Updated:** 2026-05-12  
**Phase Status:** 1 of 3 (Foundation)
