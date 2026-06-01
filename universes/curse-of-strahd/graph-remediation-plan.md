# cos-universe Graph Remediation Plan

> Companion to: `cos-graph-audit-2026-06-01.html`  
> Generated: 2026-06-01  
> Scope: 24 findings (6 Critical, 5 High, 8 Medium, 5 Low) against the canonical Curse of Strahd PDF (WotC 2016 first printing)

---

## Root Cause Summary

The 24 audit findings cluster into four failure modes:

| Cause | Findings | Description |
|---|---|---|
| LLM authoring without RAG | F1, F4, F5, F7, F13, F15 | Model wrote from training-data recall instead of injected source text |
| Canonical proper-noun errors | F2, F6 | High-frequency word substituted for specific one; tag typo not validated |
| No completeness checklist | F3, F8, F10–F12, F14, F16–F18, F20–F24 | No required fields enforced during character/object node authoring |
| No post-authoring verification | all 6 Critical | No citation requirement; no second-pass review before commit |

All 6 Critical errors were avoidable. The hallucination errors (F1, F4, F5, F7, F13, F15) would have been prevented by RAG. The mechanical errors (F2, F6) would have been caught by a validator.

---

## The /new-universe Skill Is the Root Cause

The `/new-universe` skill sits at the origin of all these problems. When a universe is authored, `/new-universe` drives the LLM prompts that generate character, location, condition, scene, and story nodes. The audit findings reveal that the skill currently:

- **Does not inject source material** — nodes are authored from model recall, not from the canonical text. This is the direct cause of all hallucination errors.
- **Does not enforce a canonical glossary** — proper nouns are not validated against a known-valid whitelist, enabling artifact name errors (F2) and tag typos (F6).
- **Does not use a completeness checklist** — character nodes have no required fields, so key facts (aliases, family relationships, true identities, backstories) are silently omitted.
- **Does not require source citations** — every factual claim in a character or condition node is unattributed, making errors invisible until a human audits them.
- **Does not run a verification pass** — there is no second-pass review step that checks authored content against the source before it is committed.

The fix is not to distrust the model — it is to force grounding by construction. An LLM writing unanchored prose produces an essay; a knowledge base requires citations.

---

## Immediate Fixes — Existing Graph

### 1. Critical hallucination corrections (RAG-grounded re-author)

For each node below: open the relevant Appendix D section of the PDF, inject it as context, and re-author the affected field only.

| Finding | Node(s) | Fix |
|---|---|---|
| F1 Arabelle false kinship | `character.arabelle`, `character.madam-eva` | Remove "granddaughter of Madam Eva" from prose and aliases. Add "Arrigal's niece." |
| F4 Van Richten/Metus | `character.rudolph-van-richten` | Replace "lost everything to Strahd" with accurate Baron Metus backstory: son Erasmus sold to Metus by Vistani, Van Richten staked his own son, Metus killed his wife in revenge, Vistani curse placed on him. |
| F5 Madam Eva manipulation | `character.madam-eva` | Remove "not manipulating events for her own gain." Add: luring adventurers to Barovia for 400+ years to destroy Strahd and free herself. |
| F7 Madam Eva identity | `character.madam-eva` | Add real name Katarina; Strahd's half-sister (daughter of King Barov and a Vistani woman); traded youth to Mother Night for foresight; none of her Vistani kin know her true identity. |
| F13 Baba Lysaga/flooding | `character.baba-lysaga` | Remove "at her implied encouragement." Strahd flooded Berez after Marina's death; Lysaga moved into the ruins afterward. |
| F15 Kasimir/Rahadin attribution | `character.kasimir-velikov`, `character.rahadin` | Specify Rahadin carried out the killings personally on Strahd's order. Note Kasimir's mutilated ears and cowl. |

### 2. Name and tag fixes (validator script)

Write a validation script (`scripts/validate_graph.py`) that:
- Checks all `tags` arrays against a known-valid vocabulary (`wereraven`, not `werevaven`)
- Checks all prose and header fields for the string "Ravenloft" adjacent to "symbol" → flag for manual review
- Renames `object.holy-symbol-of-ravenloft` → `object.holy-symbol-of-ravenkind` and updates all references

**Affected immediately:**
- `character.davian-martikov` — fix tag `werevaven` → `wereraven`
- `object.holy-symbol-of-ravenloft` and all references — rename to Ravenkind

### 3. Critical omissions (targeted additions)

| Finding | Node(s) | Fix |
|---|---|---|
| F3 Izek/Ireena siblings | `character.izek-strazni`, `character.ireena-kolyana` | Add sibling relationship to both. Add `condition.izek-ireena-connection-revealed`. |
| F8 Heart of Sorrow | missing | Create `object.heart-of-sorrow` (location K20, 50 HP, resets each dawn). Create `condition.heart-of-sorrow-destroyed`. |
| F11 Rictavio alias | `character.rudolph-van-richten` | Add "Rictavio" and "the carnival ringmaster" to aliases. Add hat of disguise, ring of mind shielding. |
| F24 Vasili von Holtz alias | `character.strahd-von-zarovich` | Add "Vasili von Holtz" to aliases. |

---

## Structural Fixes — Schedule as Phases

### Phase A: Character connections wiring pass
All 33 character nodes have empty `appears_in` and `connections` arrays. This is non-functional for any NSM query.

**Priority order:**
1. Story-gating characters: Strahd, Ireena, Arrigal, Father Lucian, The Abbot, Van Richten, Madam Eva
2. Supporting cast by arc (Phase 1 → 2 → 3 → 4 → 5)
3. Location wiring: all 27 location nodes have zero character/scene links

### Phase B: Missing NPC nodes
| NPC | Role | Why urgent |
|---|---|---|
| Exethanter | Amber Temple lich | Gates Kasimir's arc; only being who knows full history of Strahd's pact |
| Patrina Velikovna | Kasimir's sister | Is the entire driver of Kasimir's arc |
| Sir Godfrey Gwilym | Vladimir's beloved | Only revenant the party can productively engage at Argynvostholt |
| Emil Toranescu | Deposed werewolf alpha | Secondary resolution path for Werewolf Den story |
| Vasilka | The Abbot's flesh golem bride | Gates Krezk moral choice |

### Phase C: Missing condition scenes (backlog)
Four conditions reference scenes not yet authored:
- `condition.amber-temple-accessed` 
- `condition.bones-returned`
- `condition.dragon-skull-restored`
- `condition.bones-stolen` (partial)

Prioritize in arc order: Phase 2 (bones) → Phase 3 (winery gems, bonegrinder) → Phase 4 (beacon/skull) → Phase 5 (Amber Temple entry).

### Phase D: Enrichment (Low severity)
- F10: Strahd's three canonical goals as a named DM framework in his node
- F14: Baba Lysaga's Yester Hill druid alliance → cross-reference to winery conflict
- F16: Vladimir/Godfrey relationship added to Vladimir's node
- F17: Kasimir's borrowed Velikov name origin
- F20: Izek arm origin (dire wolf, spontaneous regrowth)
- F21: Ezmerelda's prosthetic leg + Vistani curse constraint
- F22: `rule.tarokka-reading-procedure` node
- F23: `mechanical` section (CR, alignment, HP) on all character nodes

---

## Preventing Future Issues — /new-universe Skill Improvements

The following changes must be made to the `/new-universe` skill before any future universe is authored.

### 1. Mandatory RAG for all node authoring
Every node authoring prompt must inject the relevant canonical source section as context. For Curse of Strahd:
- Character nodes → inject the character's Appendix D entry + any chapter appearances
- Condition nodes → inject the relevant story chapter sections
- Scene nodes → inject the specific encounter text

The model must never write character facts from recall. If source material is not available to inject, the field must be left blank with a `TODO: verify against source` marker.

### 2. Source citation requirement
Every factual claim in a character or condition node must end with a parenthetical source reference: `(Appendix D, p.231)` or `(Chapter 5, p.99)`. Claims without citations must fail the authoring step.

### 3. Canonical glossary validation
Maintain a `scripts/canonical-glossary.json` containing:
- Artifact names (e.g., `Holy Symbol of Ravenkind`, `Sunsword`, `Tome of Strahd`)
- Faction names and creature type tags
- Key proper nouns that are commonly confused

Every authored node must pass a glossary check before being accepted. This is a 10-line script.

### 4. Character node required-fields schema
Enforce a required-fields schema on every character node:

```
aliases[]           — all known names, aliases, disguises
family_relationships — biological and adopted; none if not applicable
true_identity       — populated if the character operates under a false identity
backstory_source    — canonical page/section reference
motivation_source   — canonical page/section reference
```

If a field is not populated, the skill must prompt the author to verify and either fill it or mark it explicitly as "not applicable."

### 5. Post-authoring verification pass
After every node is authored, run a verification step:
- Second model pass: inject the same source text + the authored node → ask "does any claim in this node contradict or go beyond the source text?"
- Human checkpoint: surface any flagged claims for review before commit

### 6. Tag vocabulary validator
Maintain `scripts/valid-tags.json`. Every tag on every node must match an entry in that file. The authoring pipeline must reject nodes with unknown tags. This is the fix for the `werevaven` class of error.

---

## Audit Finding Index (quick reference)

| # | Title | Sev | Status |
|---|---|---|---|
| F1 | Arabelle false kinship with Madam Eva | Critical | Pending |
| F2 | Holy Symbol name: Ravenloft → Ravenkind | Critical | Pending |
| F3 | Izek/Ireena siblings entirely absent | Critical | Pending |
| F4 | Van Richten's losses attributed to Strahd (should be Baron Metus) | Critical | Pending |
| F5 | Madam Eva "not manipulating" — directly false | Critical | Pending |
| F6 | Davian Martikov tagged "werevaven" | Critical | Pending |
| F7 | Madam Eva true identity (Katarina) absent | High | Pending |
| F8 | Heart of Sorrow mechanic not modeled | High | Pending |
| F9 | Character connections graph empty (all 33 nodes) | High | Pending |
| F10 | Strahd's three canonical goals not structured | High | Pending |
| F11 | "Rictavio" alias missing from Van Richten | High | Pending |
| F12 | Missing NPC nodes: Exethanter, Emil, Patrina, Vasilka, Godfrey | Medium | Pending |
| F13 | Baba Lysaga flooding attribution misleading | Medium | Pending |
| F14 | Baba Lysaga Yester Hill alliance absent | Medium | Pending |
| F15 | Dusk elf massacre attributed to Strahd (should be Rahadin) | Medium | Pending |
| F16 | Vladimir/Godfrey Gwilym relationship not captured | Medium | Pending |
| F17 | Kasimir's name origin omitted | Medium | Pending |
| F18 | Conditions reference unauthored scenes — no gap map | Medium | Pending |
| F19 | Location node connections entirely empty (27 nodes, 0 wired) | Medium | Pending |
| F20 | Izek's fiendish arm origin understated | Low | Pending |
| F21 | Ezmerelda's prosthetic leg and Vistani curse absent | Low | Pending |
| F22 | Tarokka deck not modeled as a rule node | Low | Pending |
| F23 | Character nodes lack mechanical anchors (CR, alignment) | Low | Pending |
| F24 | "Vasili von Holtz" alias missing from Strahd | Low | Pending |

> **Note on F19:** The audit report states location nodes are "entirely absent." This is inaccurate — 27 location nodes exist in the graph. The correct finding is that all 27 are unwired (no character, scene, or story connections on any of them).
