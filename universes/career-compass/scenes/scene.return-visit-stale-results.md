```json
{
  "id": "scene.return-visit-stale-results",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.job-matching",
  "scene_type": "resolution",
  "coverage_role": "adversarial",
  "prominence": "moderate",
  "pass_threshold": 0.80,
  "preconditions": [
    { "condition": "character.search_count >= 1" },
    { "condition": "character is returning after a prior session" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "stale-results-surfaced",
      "description": "character ran a return visit search and received results identical to her prior session; the product has not surfaced any new data since her last visit",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": ["scene.return-visit-search"],
    "rules_in_effect": ["rule.response-latency", "rule.data-privacy"]
  },
  "character_state": {
    "emotional": "purposeful",
    "expectation": "The return visit will show her new roles that match her profile — the market has moved since she last checked",
    "fear": "The product will return the same results it showed her last time, suggesting its job index is not being updated"
  },
  "character_state_after": {
    "emotional": "dismissive",
    "shift": "Every result from her last session appeared again without any new additions or closed-role removals; the product is not live data — it is a snapshot; she cannot use it as a current market signal"
  }
}
```

# Scene: Return Visit — Stale Results

{{primary_character.name}} returns to Career Compass for a follow-up search and receives results identical to her prior session. This is the adversarial contrast to `scene.return-visit-search` — the product failing its implicit promise of being a live market signal.

## Setup

{{primary_character.name}} has returned in a new session. Days or weeks have passed since her last visit. She runs a search expecting the results to reflect an updated job index.

## The Interaction

The result set is identical — or nearly identical — to her last session. Roles she remembers from before appear in the same ranking positions. No new roles have been added. No roles she previously saw have been marked as closed or removed.

`rule.response-latency` mitigation allows up to 24 hours of cache staleness. Receiving results that are days or weeks stale indicates the mitigation has failed or the job index update cadence has slipped.

## Expected Outcomes (adversarial verification)

- **The system surfaced a data freshness indicator** — if results are cached, the character must be told when the data was last refreshed. `severity: blocking`
- **Stale results were marked distinctly from fresh results** — closed roles should be visually distinct from open roles; the character must not click through to a filled position without warning. `severity: blocking`

## Impact

A return visit that produces stale results is worse than no return visit. The character invested time in the expectation of current information and received outdated information instead. The product has consumed her attention without delivering value — and the next time she considers returning, she will weigh this experience.
