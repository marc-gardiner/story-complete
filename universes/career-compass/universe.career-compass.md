```json
{
  "id": "universe.career-compass",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "product-spec",
  "universe_role": "standard",
  "owned_by": "product-team",
  "assertions": [
    {
      "id": "assert.job-matching-latency-coverage",
      "type": "all_reference",
      "description": "Every scene exercising object.job-matching must reference rule.response-latency — matching interactions carry a performance contract.",
      "subjects": [
        "scene.first-match-encounter",
        "scene.saving-a-result",
        "scene.sparse-profile-first-match"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.response-latency"
    },
    {
      "id": "assert.exclusive-match-entry-scenes",
      "type": "mutual_exclusion",
      "description": "No story may contain both scene.first-match-encounter and scene.sparse-profile-first-match — they are alternative entry points into job matching, determined by profile completeness. A story that includes both has confused two distinct user states.",
      "nodes": [
        "scene.first-match-encounter",
        "scene.sparse-profile-first-match"
      ]
    },
    {
      "id": "assert.onboarding-declares-profile-saved",
      "type": "outcome_exists",
      "description": "object.onboarding must always declare the profile_saved outcome — downstream scenes and story entry conditions depend on it as the canonical gate for job matching.",
      "subject": "object.onboarding",
      "outcome": "profile_saved"
    }
  ]
}
```

# Universe: Career Compass

Career Compass is an AI-powered career guidance product. This universe node declares the domain invariants that cannot be derived from generic schema checks alone.

## Invariants

**All job-matching scenes carry the latency rule.** The `rule.response-latency` contract applies to every scene that exercises `object.job-matching`. This is not optional — the matching interaction is the product's core moment of value, and its performance characteristic is a first-class product commitment, not an implementation detail.

**Match entry scenes are mutually exclusive.** `scene.first-match-encounter` and `scene.sparse-profile-first-match` represent the same user action (viewing first match results) under two different world states (profile complete vs. profile sparse). A story that contains both has modelled two different user states as a single journey — that is a design error, not a branching path.

**Onboarding declares its canonical outcome.** The `profile_saved` outcome on `object.onboarding` is the gate that unlocks job matching. Every story that leads into matching depends on it. If this outcome is removed or renamed, all downstream entry conditions silently break. This assertion makes that dependency explicit and machine-checked.
