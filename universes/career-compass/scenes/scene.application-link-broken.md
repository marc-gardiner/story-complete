```json
{
  "id": "scene.application-link-broken",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.saved-jobs",
  "object": "object.job-matching",
  "scene_type": "resolution",
  "coverage_role": "adversarial",
  "prominence": "moderate",
  "pass_threshold": 0.80,
  "preconditions": [
    { "source": "scene.saving-a-result", "outcome": "result-saved" },
    { "condition": "character.saved_results_count >= 1" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "application-blocked",
      "description": "character attempted to follow a saved result to an external posting but the link was broken, stale, or routed to a generic page; no application was initiated",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "follows_from": ["scene.saving-a-result"],
    "leads_to": [],
    "contrasts_with": ["scene.application-action"],
    "rules_in_effect": ["rule.data-privacy"]
  },
  "character_state": {
    "emotional": "committed",
    "expectation": "The link will open the specific job posting she saved",
    "fear": "The link will fail — the role is filled, the posting is removed, or the employer's site routes her to a generic careers page"
  },
  "character_state_after": {
    "emotional": "disillusioned",
    "shift": "The product carried her to a threshold it could not cross — the signal was correct but the link was broken; she has lost the specific opportunity and, depending on how often this happens, may lose trust in the product's data freshness"
  }
}
```

# Scene: Application Link Broken

{{primary_character.name}} follows a saved result to an external application but encounters a broken or stale link. This is the adversarial contrast to `scene.application-action` — the product's terminal failure: delivering a confident signal to a closed door.

## Setup

{{primary_character.name}} is at `location.saved-jobs`. She has a saved result she has decided to apply to. She clicks the application link.

## The Interaction

The link resolves to one of three failure states:
1. **The posting is removed** — the role has been filled or withdrawn; the employer's page returns 404 or a "this position is no longer available" message
2. **The posting is stale** — the application deadline has passed; the posting is visible but no longer accepting applications
3. **The link routes to a generic careers page** — the URL was not deep-linked to the specific role; she must search the employer's site manually

In all three cases, `application-blocked` is recorded. No application was initiated.

## Expected Outcomes (adversarial verification)

- **Career Compass surfaces a staleness indicator** — if the system knows the posting is no longer active, it must surface this before the character invests in clicking. `severity: blocking`
- **The character is not silently routed to a broken link** — if the posting is unavailable, a clear message is shown rather than a 404 or empty page. `severity: blocking`
- **No profile data was transmitted** — even in failure, `rule.data-privacy` governs the handoff. `severity: blocking`

## Mitigation

`rule.response-latency` mitigation defines a maximum data staleness of 24 hours. The job index must be refreshed at least daily. Any saved result whose external posting has changed status within 24 hours represents a mitigation boundary failure.
