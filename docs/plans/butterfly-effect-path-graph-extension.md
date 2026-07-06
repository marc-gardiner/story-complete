# Plan: Path-Level Graph Extension for Butterfly Effect Tool

## Context

The Butterfly Effect tool shows how selecting a scenario cascades downstream through the narrative. Currently, all paths within a scenario are collapsed into a single node — the graph models "did this scene happen" but not "which way did it go." The goal is to support **path-level selection**: a DM clicks a scenario card, picks the path their party took, and only the downstream scenarios coloured by *that specific choice* light up.

This requires extending the upstream graph (Story Complete / `curse-of-strahd.json`) with path-level scene nodes and outcome IDs, then running a derivation script to produce `affects` arrays that the butterfly-effect tool consumes.

**Strict constraint:** All new content must be grounded exclusively in the existing graph prose and the butterfly-effect tool's existing consequence text. No pretraining knowledge of Curse of Strahd may be used to infer connections.

---

## What the Graph Currently Supports

From the exploration:

- **49 butterfly-effect scenarios**, 1 with no sceneRef (`arrigal-spy`)
- **`contrasts_with` is populated for 10 scene pairs** (e.g. `scene.van-richten-refuses` ↔ `scene.convincing-van-richten`) — this is the existing divergent-outcome mechanism and it works
- **16 conditions**, all single-source, only 1 with a violation (`condition.all-artifacts-held`)
- **`world_change` outcomes** are per-scene, not per-path — `doru-fate-resolved` produces `doru-fate-decided` regardless of which path was taken
- **56 scenes** use outcome-based preconditions already — the linkage mechanism is proven

---

## What Needs to Change

### Layer 1 — Story Complete (upstream graph)

For each butterfly-effect scenario path, we need a **distinct `world_change` outcome ID** so downstream scenes can precondition on it.

Two cases:

**Case A — Split already exists in the graph (~8 scenarios)**
e.g. `van-richten`: `scene.convincing-van-richten` and `scene.van-richten-refuses` already exist as separate nodes, linked by `contrasts_with`. The butterfly-effect paths just need to be mapped to their respective scene IDs. Work: populate `contrasts_with` where missing; no new nodes needed.

**Case B — Single scene covers all paths (~40 scenarios)**
e.g. `doru-fate`: only `scene.doru-fate-resolved` exists, producing `doru-fate-decided` for all paths.
Work needed per scenario:
1. Add path-outcome world_change IDs to the existing scene (e.g. `doru-slain`, `doru-spared`, `doru-mercy`) — OR split into `contrasts_with` variant scenes
2. Where a downstream scenario's availability genuinely differs by path, add the appropriate outcome ID to that downstream scene's `preconditions`

**Authoring rule:** New outcome IDs and any new preconditions must be derivable from (a) the existing scene prose in the graph, (b) the butterfly-effect consequence text already written. No inference from external lore.

### Layer 2 — Derivation script (`scripts/derive_path_affects.py`)

New Python script:

1. Load `curse-of-strahd.json`
2. Load a new mapping file `data/path-scene-map.json` (see below)
3. For each scenario→path→scene mapping:
   - Get the scene's path-specific `world_change` outcome IDs
   - Walk the graph: find all downstream scenes whose `preconditions` reference those outcome IDs
   - Map those downstream scenes back to butterfly-effect scenario IDs (via existing sceneRef map)
4. Output `data/path-affects.json`: `{ "doru-fate.slay": ["scenario-id", ...], ... }`

### Layer 3 — New data file (`data/path-scene-map.json`)

Maps each butterfly-effect path to its specific graph scene(s):

```json
{
  "van-richten": {
    "convince": ["scene.convincing-van-richten"],
    "refuses":  ["scene.van-richten-refuses"]
  },
  "doru-fate": {
    "slay":  ["scene.doru-fate-resolved"],
    "spare": ["scene.doru-fate-resolved"],
    "mercy": ["scene.doru-fate-resolved"]
  }
}
```

Initially, Case B scenarios all point to the same scene (current state). As upstream graph work adds path-level outcome IDs, the derivation becomes richer. This means the pipeline can be built and tested before all graph authoring is complete.

### Layer 4 — butterfly-effect.html changes

1. Add `pathSceneRef: { pathId: 'scene.id' }` to each scenario object (populated by a new pass of `inject_metadata.py`)
2. Add `affects: ['scenario-id', ...]` to each path object (populated from `path-affects.json`)
3. **Path selection UI:** within an expanded card, clicking a path label toggles it as the active selection
4. **Highlight logic:** when a path is selected, `highlightDownstream` restricts to `path.affects` instead of the full cascade
5. The existing pin/lit/edge machinery is reused unchanged

---

## Staged Delivery

Story Complete is a separate repo. Graph extension work is PR'd there; this repo pulls the updated JSON. The UI ships only when enough scenarios have real `affects` data to be genuinely useful (Stage 2+).

**Stage 1 — Derivation pipeline (no UI, no graph changes)**
- Write `derive_path_affects.py` and `data/path-scene-map.json`
- Wire up the 8 Case A scenarios (contrasts_with already in graph)
- Confirm derivation produces valid non-empty output grounded in graph relationships
- Does NOT ship to the butterfly-effect UI yet — validates the pipeline only

**Stage 2 — Graph extension PR to Story Complete**
- Draft path-level `world_change` outcome IDs for the highest-connectivity scenarios (LLM-assisted from graph prose + butterfly-effect consequence text, human-reviewed before PR)
- Add downstream `preconditions` where a specific path outcome provably gates a downstream scene
- PR to Story Complete; pull updated JSON; re-run derivation; `affects` arrays fill in
- **UI ships when ≥20 scenarios have non-empty `affects` data**

**Stage 3 — Full coverage**
- Complete remaining scenarios in Story Complete
- Validate: every path whose consequence text asserts a downstream difference must have ≥1 entry in `affects`

---

## Files Touched

| File | Change |
|---|---|
| `data/curse-of-strahd.json` | Upstream: path-level world_change IDs + precondition additions |
| `data/path-scene-map.json` | New: path → scene mapping |
| `data/path-affects.json` | New: generated output of derivation script |
| `scripts/derive_path_affects.py` | New: derivation script |
| `scripts/inject_metadata.py` | Extend: add `pathSceneRef` injection pass |
| `docs/butterfly-effect.html` | Add path selection UI + `affects`-based highlighting |

---

## Authoring Constraints

New `world_change` IDs and downstream `preconditions` must be derived exclusively from:
- Existing scene prose in `curse-of-strahd.json`
- Existing butterfly-effect consequence text already in `docs/butterfly-effect.html`

The LLM produces drafts; the human reviews every connection before it enters Story Complete. Any connection that cannot be explicitly cited to one of those two sources is rejected.

---

## Verification

- Run `derive_path_affects.py` and confirm output for Case A scenarios is non-empty and matches the explicit `contrasts_with` relationships in the graph
- Open `docs/butterfly-effect.html` in browser; expand a van-richten card; select "convince" path; confirm only downstream scenarios connected via `van-richten-allied` light up; select "refuses" path; confirm a different (sparser) set lights up
- Confirm no scenario lights up that is not reachable via an explicit graph precondition chain

---

## Stage 2 — Implementation Notes & Findings (2026-06-03)

### What was built

The derivation pipeline (`scripts/derive_path_affects.py`) was extended to support
**per-path outcome filtering**. A path entry in `data/path-scene-map.json` is now either:

- `["scene.x", ...]` — **Case A**: a contrasts_with split already in the graph; the BFS
  walks all of the seed scenes' `world_change` outcomes.
- `{"scenes": ["scene.x"], "outcomes": ["outcome-a"]}` — **Case B-split**: one shared
  scene carrying path-specific outcome IDs; the first BFS hop is restricted to the named
  outcomes, so each path diverges to only the consumers of *its* outcome.

Three Case B scenes were split with prose-grounded `world_change` outcome IDs
(`outcome_type: state-change`):

| Scene | Path outcomes | Prose grounding |
|---|---|---|
| `scene.festival-of-blazing-sun` | `baron-authority-intact`, `baron-deposed-wachter-rules` | "proceeds in one of two ways"; "the Baron … declares the festival a success" vs "Her people take the Baron into custody … Lady Wachter rules" |
| `scene.winery-quest-start` | `winery-quest-accepted` (existing), `winery-quest-declined` | "If the party refuses the quest … the winery remains closed" |
| `scene.doru-fate-resolved` | `doru-slain`, `doru-spared`, `doru-released` | "destroy him"; "leave him to continue starving … still imprisoned"; "release Doru and he escaped into the village" |

One downstream precondition was repointed where prose provably gates it:
`scene.party-imprisoned-in-vallaki` now preconditions on `baron-authority-intact`
(the stockade is the Baron's instrument; reachable only on the Baron-wins path).

### Derivation result

`8 of 22 paths` derive a non-empty `affects` set:

- **Divergent Case B-split (new in Stage 2):**
  `festival.baron-wins → [party-imprisoned-in-vallaki]` vs `festival.wachter-wins → []`;
  `winery-quest.accept → [winery-cleared, yester-hill-ritual]` vs `winery-quest.refuse → []`
- **Case A (Stage 1):** van-richten, vallaki-alignment, barovia-entry, castle-timing,
  artifact-fate, strahd-outcome
- **Empty by design:** `doru-fate.*` (the scene is a graph leaf — authored outcome IDs
  await downstream scenes that gate on them)

### The honest coverage finding (UI-ship gate NOT met)

The plan anticipated ~49 path-bearing scenarios and a ≥20-scenario gate for shipping the UI.
The actual Curse of Strahd graph supports genuine path-divergence at only **~8 decision points**.
This is not a pipeline gap — it is **rule #7 working as intended**: the graph deliberately
prefers flat world-state conditions over permutative branching, so most "choices" reconverge
(both Doru paths still lead to Tser Pool; both Death House escape paths still exit to the village).

**Conclusion:** the ≥20 gate is not met from graph prose alone. Per the plan's own staging,
the butterfly-effect UI does **not** ship at Stage 2. Reaching the gate would require either
(a) authoring genuinely divergent downstream scenes (new narrative content, not derivation),
or (b) lowering the gate to reflect the graph's intentional flatness.
