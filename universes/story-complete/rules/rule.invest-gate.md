```json
{
  "id": "rule.invest-gate",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Every story must pass the INVEST quality gate: Independent (follows_from non-empty triggers review), Valuable (at least one scene with scene_type: happy-path), Estimable (non-empty scenes[], world_effects declared), Small (scenes <= 7), and Testable (adversarial scene present or contrasts_with referencing one). All six checks are enforced via Pass 3; genre profiles may suppress specific checks.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Stories failing INVEST checks receive Pass 3 warnings. Hard block only on invest.e-no-scenes (empty scenes[]). All six INVEST checks (I, V, E x2, S, T) are active; scene_type compound arrays (e.g. [\"resolution\", \"happy-path\"]) satisfy the V and T criteria.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: INVEST Quality Gate

## The World Physics

Every story in a Story Complete universe must be deliverable, testable, and valuable. INVEST is the quality rubric that makes this concrete. It converts intent ("this story should be good") into structural assertions ("this story has these measurable properties"). Violation of INVEST criteria is a warning — a signal to the author that the story may not be ready — except for the E criterion (empty scenes[]), which is a block.

**The full assertion:** `{{self.assertion}}`

## The Criteria — Pass 3 Structural Checks

**I — Independent (`invest.i-dependent-story`):** A story with a non-empty `follows_from[]` is explicitly dependent. This is a signal, not a verdict. Some dependencies are acceptable (onboarding → core journey). The check surfaces the dependency for human review.

**V — Valuable (`invest.v-no-happy-path`):** No scene in the story carries `scene_type: happy-path` (including as part of a compound array such as `["resolution", "happy-path"]`). A story with no happy-path scene cannot demonstrate value delivery.

**E — Estimable (`invest.e-no-scenes`, `invest.e-no-world-effects`):** An active story with no scenes is a block. A story with no `world_effects` is a warning — the definition of done is unspecified.

**S — Small (`invest.s-oversized`):** Stories with more than 7 scenes are warned as decomposition candidates. SPIDR (a complementary gate) identifies the decomposition axes.

**T — Testable (`invest.t-no-adversarial`):** No scene in the story carries `scene_type: adversarial` and no `contrasts_with` edge references one. A story with no adversarial coverage has unspecified failure modes and cannot be confirmed testable. Compound scene_type arrays (e.g. `["adversarial", "warning"]`) satisfy this check.

## Connections

```json
{
  "rules": [],
  "applies_to": ["object.nsm-validator"]
}
```
