```json
{
  "id": "object.onboarding",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["career-compass", "v1"],
  "outcomes": {
    "profile_saved": "character has submitted a profile with sufficient data for matching",
    "profile_incomplete": "character has submitted a profile with insufficient data for confident matching",
    "profile_abandoned": "character began profile entry but did not submit"
  },
  "exposes": ["profile_saved", "profile_incomplete"],
  "completeness_thresholds": {
    "minimum_entries": 1,
    "sparse_threshold": 3,
    "complete_threshold": 5
  },
  "connections": {
    "scenes": [
      "scene.profile-completion",
      "scene.sparse-profile-first-match"
    ],
    "rules": [],
    "depends_on": []
  }
}
```

# Object: Onboarding

## What This Does

Onboarding collects the character's professional history, education, declared skills, and target field. It produces one of three outcomes depending on the data submitted: `{{self.outcomes.profile_saved}}`, `{{self.outcomes.profile_incomplete}}`, or `{{self.outcomes.profile_abandoned}}`.

The outcome determines which branch of the story is available downstream. `profile-saved` is the precondition for `scene.first-match-encounter`. `profile-incomplete` is the precondition for `scene.sparse-profile-first-match`. The matching system cannot produce confident results without a threshold of data — onboarding's job is to collect that data, and to communicate honestly when it has not received enough.

The completeness model:

| Threshold | Value | Meaning |
|---|---|---|
| `minimum_entries` | `{{self.completeness_thresholds.minimum_entries}}` | Minimum to produce any result |
| `sparse_threshold` | `{{self.completeness_thresholds.sparse_threshold}}` | Below this: `profile-incomplete` outcome |
| `complete_threshold` | `{{self.completeness_thresholds.complete_threshold}}` | At or above this: `profile-saved` outcome |

A character with `profile_entries < {{self.completeness_thresholds.sparse_threshold}}` submits a sparse profile. The system does not reject this — it accepts the submission and routes to the sparse-profile path. The distinction between `profile-saved` and `profile-incomplete` is not pass/fail; it is a routing decision.

## What It Does Not Do

Onboarding does not validate the accuracy of the character's input. If a character says she has twelve years of experience, the system records twelve years. Whether that claim can be verified is out of scope for this object.

Onboarding does not make match recommendations. It collects. Matching is `object.job-matching`. The boundary between these two objects is the `profile-saved` outcome — onboarding produces it, matching consumes it.

Onboarding does not define what fields are available in a profile. That is a data model concern, not a product story concern. What matters for Story Complete is: how many entries constitute a complete profile, and what happens when the character submits below threshold.

## What It Depends On

Nothing. `{{connections.depends_on}}` is empty. Onboarding is the first object in the career compass journey — it requires only that the character has an account, which is a story-level entry condition on `story.job-search-journey`, not an object dependency.

## Connections

Scenes that exercise this object:
- `{{connections.scenes.0}}` — full-profile path; sufficient data submitted; produces `profile-saved`
- `{{connections.scenes.1}}` — sparse-profile path; minimal data submitted; produces `profile-incomplete` and exercises lower-confidence routing
