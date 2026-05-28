```json
{
  "id": "rule.invest-gate",
  "type": "rule",
  "version": "1.0",
  "status": "stub",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Every story must pass the INVEST quality gate: Independent (follows_from non-empty triggers review), Estimable (non-empty scenes[], world_effects declared), Small (scenes <= 7), and Testable (adversarial coverage declared via coverage_role or contrasts_with). Valuable checks are enforced once the coverage_role field is implemented (ROADMAP Goal 5).",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Stories failing INVEST checks receive pass 3 warnings. Hard block only on invest.e-no-scenes (empty scenes[]) and SPIDR 3+ dimensions. INVEST V and T checks (invest.v-no-happy-path, invest.t-no-adversarial) are currently broken â€” they check for scene_type values removed in schema v1.2. See ROADMAP Goal 5.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: INVEST Quality Gate

## The World Physics

Every story in a Story Complete universe must be deliverable, testable, and valuable. INVEST is the quality rubric that makes this concrete. It converts intent ("this story should be good") into structural assertions ("this story has these measurable properties"). Violation of INVEST criteria is a warning â€” a signal to the author that the story may not be ready â€” except for the E criterion (empty scenes[]), which is a block.

**The full assertion:** `{{self.assertion}}`

## The Criteria â€” Pass 3 Structural Checks

**I â€” Independent (`invest.i-dependent-story`):** A story with a non-empty `follows_from[]` is explicitly dependent. This is a signal, not a verdict. Some dependencies are acceptable (onboarding â†’ core journey). The check surfaces the dependency for human review.

**V â€” Valuable (`invest.v-no-happy-path`):** **âš ï¸ SEV-1 BROKEN.** This check requires a scene with `scene_type: happy-path`, which was removed from the schema in v1.2. The check is perpetually unsatisfiable for any correctly-authored universe. Fix in ROADMAP Goal 5: replace the `scene_type` check with a `coverage_role: happy-path` check.

**E â€” Estimable (`invest.e-no-scenes`, `invest.e-no-world-effects`):** An active story with no scenes is a block. A story with no `world_effects` is a warning â€” the definition of done is unspecified.

**S â€” Small (`invest.s-oversized`):** Stories with more than 7 scenes are warned as decomposition candidates. SPIDR (a complementary gate) identifies the decomposition axes.

**T â€” Testable (`invest.t-no-adversarial`):** **âš ï¸ SEV-1 BROKEN.** This check requires a scene with `scene_type: adversarial`, which was removed from the schema in v1.2. The check is perpetually unsatisfiable. Fix in ROADMAP Goal 5: check `coverage_role: adversarial` instead.

## Impact of the SEV-1 Issue

Career Compass currently passes INVEST V and T by accident â€” its scenes carry stale pre-v1.2 `scene_type` labels. Any universe authored correctly under the current schema (including Chronium) fails these checks perpetually regardless of scene content. The checks must not be used to evaluate conformance until ROADMAP Goal 5 is resolved.

## Connections

```json
{
  "rules": [],
  "applies_to": ["object.nsm-validator"]
}
```

