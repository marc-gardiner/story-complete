# Decision Memo: Butterfly Effect Path-Level UI — Ship or Not?

**Date:** 2026-06-04
**Branch / PR:** `feat/butterfly-effect-path-derivation-stage1` → PR #117 (open)
**Companion plan:** [`butterfly-effect-path-graph-extension.md`](./butterfly-effect-path-graph-extension.md)
**Status:** Pipeline + audit complete. Awaiting a go/no-go on the UI.

---

## TL;DR

The path-level derivation pipeline works. The graph does not contain enough genuine
path-divergence to justify shipping the butterfly-effect path-selection UI under the
plan's original bar. The plan set a **≥20-scenario** gate to ship; the graph's real
ceiling is **3 tool-worthy decision points**. This is **rule #7 working as intended**,
not a defect. A decision is needed: redefine the bar, author new branching content, or
shelve the UI.

---

## What was built (PR #117)

| Layer | Deliverable | State |
|---|---|---|
| Derivation pipeline | `scripts/derive_path_affects.py` — walks `world_change → precondition` edges to compute each path's downstream `affects` set | ✅ Done |
| Path map | `data/path-scene-map.json` — scenario→path→scene mapping (Case A list form + Case B-split `{scenes, outcomes}` form) | ✅ Done |
| Generated output | `data/path-affects.json` | ✅ Generated |
| Graph extension | Path-specific `world_change` outcome IDs on 3 scenes (festival, winery-quest, doru-fate); 1 repointed precondition | ✅ Done, prose-cited |
| Triage tool | `scripts/audit_decision_points.py` — classifies each candidate fork by the shape of its derived `affects` | ✅ Done |
| UI (`butterfly-effect.html`) | Path-selection + `affects`-based highlighting | ⛔ Not started — lives in the **separate consumer repo**, not here |

Validator: `curse-of-strahd` passes (WARN-only — pre-existing adversarial-coverage
warnings, no errors; Pass 4 green). Working tree clean.

---

## The evidence

Audit run (`python scripts/audit_decision_points.py`), 76 scenes, 9 candidate decision
points:

| Classification | Count | Examples |
|---|---|---|
| **TRUE FORK** (≥2 divergent non-empty sides — genuinely tool-worthy) | **0** | — |
| **GATE** (presence/absence — one side has content) | **2** | `winery-quest` (accept→2 / refuse→0), `festival` (baron→1 / wachter→0) |
| **WEAK FORK** (≥2 sides but overlapping/subset) | **1** | `meeting-baron` vs `meeting-lady-wachter` (subset, Jaccard 0.50) |
| **FAILURE VARIANT** (one side is an adversarial dead-end, not a choice) | **4** | van-richten, strahd-outcome, castle-assault, artifact-lost |
| **UPSTREAM ARTIFACT** (path lights ≥25% of all scenes — root-position breadth) | **1** | `entering-svalich-woods` (26 scenes, 34% of graph) |
| **FLAT / LEAF** (all paths empty) | **1** | `doru-fate` (slay/spare/release all → 0; graph leaf) |

**Tool-worthy total (TRUE FORK + GATE + WEAK FORK) = 3. Plan gate ≥20. NOT MET.**

---

## Why — and why it's not a bug

The plan assumed ~49 path-bearing scenarios would each yield a divergent fan-out. The
actual Curse of Strahd graph is deliberately **flat**: per **rule #7**, the framework
prefers world-state conditions (`condition.` nodes) over permutative branching, so most
"choices" reconverge downstream:

- Both Doru paths (slay / spare / release) still lead to Tser Pool → `doru-fate` derives empty.
- Both Death House escape routes still exit to the village.
- `entering-svalich-woods` is a root node, so it "affects" a third of the graph — breadth, not a fork.
- Several apparent forks are really success/failure pairs (`van-richten-refuses`,
  `premature-castle-assault`), where one side is an adversarial dead-end, not a player choice.

So the ~3 ceiling is a property of an intentionally flat narrative graph. The ≥20 gate
was the wrong target; it was set before the graph's branching structure was measured.

---

## Options

### Option A — Merge pipeline + audit, defer the UI
Land PR #117 for the derivation and triage tooling (valuable on their own). Update the
plan to record the ~3 ceiling and mark the UI deferred.
- **Effort:** low. **Ships:** tooling, no UI. **Risk:** none. Honest close of in-flight work.

### Option B — Redefine the gate to the real ceiling (~3) and ship a scoped UI
Treat the 3 tool-worthy points (2 gates + 1 weak fork) as the shippable scope. Document
flatness as intended. Hand the `affects` data to the consumer repo for a scoped UI.
- **Effort:** medium (UI work in the other repo). **Ships:** a small but truthful feature.
- **Risk:** a 3-fork UI may underwhelm relative to the original "butterfly effect" framing.

### Option C — Author new divergent downstream scenes
Add genuinely branching narrative content in `universes/curse-of-strahd/` to raise the
fork count toward the gate.
- **Effort:** high (new authored content, not derivation). **Risk:** works against rule #7;
  manufacturing branches to hit a metric is the kind of permutative explosion rule #7 exists
  to prevent. Not recommended without an independent narrative reason.

---

## Recommendation

**Option A now, Option B as a fast-follow.** Merge the pipeline and audit (they stand on
their own and the audit is the artifact that proves the ceiling). Then decide whether a
3-fork scoped UI in the consumer repo is worth building. Reject Option C unless new
branching content is justified by the narrative, not by the metric.

---

## Reproduce

```bash
python tools/serialize.py --universe curse-of-strahd   # regenerate gitignored graph JSON
python scripts/derive_path_affects.py                  # → data/path-affects.json
python scripts/audit_decision_points.py                # classification verdict
```
