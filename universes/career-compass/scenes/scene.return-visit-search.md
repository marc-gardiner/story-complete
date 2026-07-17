```json
{
  "id": "scene.return-visit-search",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.job-matching",
  "scene_type": ["threshold", "resolution"],
  "coverage_role": "happy-path",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    { "condition": "character.search_count >= 1" },
    { "condition": "character.account_created == true" },
    { "condition": "character is returning after a prior session" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "return-search-completed",
      "description": "character has run a follow-up job search against an existing profile; results may differ from the prior search due to updated job data or profile changes",
      "outcome_type": "state-change"
    },
    {
      "id": "search-count-incremented",
      "description": "character.search_count has incremented; the product has a longitudinal view of her search behaviour",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.return-visit-search/o1",
      "outcome": "**`return-search-completed` recorded** — a new search was run against her existing profile."
    },
    {
      "id": "scene.return-visit-search/o2",
      "outcome": "**Results differ from the prior run in at least one way** — stale results showing unchanged data from weeks ago signal that the job index is not being updated."
    },
    {
      "id": "scene.return-visit-search/o3",
      "outcome": "**Response time within `rule.response-latency` p95 threshold** — cached or live, the results must arrive within 2000ms."
    },
    {
      "id": "scene.return-visit-search/o4",
      "outcome": "**The product surfaced whether results are fresh or cached** — {{primary_character.name}} should know if she is looking at today's data or last week's."
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": ["scene.return-visit-stale-results"],
    "rules_in_effect": ["rule.response-latency", "rule.data-privacy"]
  },
  "character_state": {
    "emotional": "purposeful",
    "expectation": "New results will reflect the time elapsed since her last search — some roles she saw before may be filled; new roles may have appeared; the ranking should be current",
    "fear": "The results will be identical to her last search and the product will not signal that anything has changed — she will not know whether the system is live or cached"
  },
  "character_state_after": {
    "emotional": "calibrated",
    "shift": "She has completed a follow-up search. The results differ from her first run — some in good ways (new relevant roles), some in neutral ways (closed roles no longer shown). She has a current view of her market position."
  }
}
```

# Scene: Return Visit Search

{{primary_character.name}} returns to Career Compass in a subsequent session and runs a follow-up job search against her existing profile. This scene tests whether the product delivers persistent, cumulative value rather than a one-time discovery event.

## Setup

{{primary_character.name}} has returned to Career Compass after at least one prior session. Her profile is on file. She has `{{preconditions.0.condition}}` and `{{preconditions.1.condition}}`. She is `{{preconditions.2.condition}}`.

She arrives at `location.job-results-page` (or navigates there from her entry point). She runs a search, or the product surfaces updated results automatically.

## The Interaction

`object.job-matching` runs against her existing profile and returns a current result set. Results may differ from prior runs: some previously-seen roles may have closed; new roles meeting her profile criteria may have appeared.

The `return-search-completed` outcome records that a follow-up search was completed. `search-count-incremented` updates her longitudinal search record.

`rule.response-latency` governs this scene: the search must complete within the p95 threshold. `rule.data-privacy` governs the matching operation: her profile data does not leave the platform boundary.

## Expected Outcomes

- **`return-search-completed` recorded** — a new search was run against her existing profile. `severity: blocking`
- **Results differ from the prior run in at least one way** — stale results showing unchanged data from weeks ago signal that the job index is not being updated. `severity: blocking`
- **Response time within `rule.response-latency` p95 threshold** — cached or live, the results must arrive within 2000ms. `severity: blocking`
- **The product surfaced whether results are fresh or cached** — {{primary_character.name}} should know if she is looking at today's data or last week's. `severity: warning`

## When It Goes Wrong

**Results are identical to the prior search.** Every role from her last session appears again; no new roles have been added; no closed roles have been removed. She cannot tell whether the product is surfacing fresh data or returning a cached set from her last visit. If the market has moved and Career Compass has not, the product has lost its claim to being a current signal.

**The product does not remember her.** She arrives and is asked to log in, then returned to the home page rather than her prior results context. Re-authentication must not erase session continuity.
