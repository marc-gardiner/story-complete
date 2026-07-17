```json
{
  "id": "scene.application-action",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.saved-jobs",
  "object": "object.job-matching",
  "scene_type": "resolution",
  "coverage_role": "happy-path",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    { "source": "scene.saving-a-result", "outcome": "result-saved" },
    { "condition": "character.saved_results_count >= 1" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "application-initiated",
      "description": "character has navigated from a saved Career Compass result to the external job posting to begin a real application",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.application-action/o1",
      "outcome": "**`application-initiated` recorded** — the character followed the link to the external posting."
    },
    {
      "id": "scene.application-action/o2",
      "outcome": "**The external posting matched the saved result** — title, employer, and role type are consistent."
    },
    {
      "id": "scene.application-action/o3",
      "outcome": "**No profile data transmitted to the external site** — `rule.data-privacy` enforced at the handoff boundary."
    },
    {
      "id": "scene.application-action/o4",
      "outcome": "**Career Compass context was preserved** — returning to the Career Compass tab after opening the posting does not lose her place in `location.saved-jobs`."
    }
  ],
  "connections": {
    "follows_from": ["scene.saving-a-result"],
    "leads_to": [],
    "contrasts_with": ["scene.application-link-broken"],
    "rules_in_effect": ["rule.data-privacy"]
  },
  "character_state": {
    "emotional": "resolved",
    "expectation": "Clicking the link will open the employer's application page; the transition will be smooth and her Career Compass context will not be lost",
    "fear": "The link is broken, outdated, or routes to a generic careers page rather than the specific role; she will have to search the employer's site manually to find what she saved"
  },
  "character_state_after": {
    "emotional": "committed",
    "shift": "She has moved from evaluation to action — the application has begun; whatever happens next is outside the product's scope, but Career Compass carried her to the threshold with a clear, ranked signal and a specific reason to believe this role was worth the investment"
  }
}
```

# Scene: Application Action

{{primary_character.name}} opens a saved result from `location.saved-jobs` and follows the link to the external job posting to begin a real application. This is the terminal conversion event: the moment the product's value proposition is measured in real-world action.

This scene is the resolution of `story.applying-to-a-match` and the product's closest point of contact with the world outside itself. Career Compass does not manage applications — it produces the signal that makes the application decision confident. This scene is the handoff at the boundary.

## Setup

{{primary_character.name}} is at `location.saved-jobs`. She has at least one saved result (`{{preconditions.1.condition}}`). She has been deliberating. She has read the match explanation. She has decided this role is worth an application.

She clicks "Apply" or "View posting."

## The Interaction

The system opens the external job posting in a new tab. The posting is current — the role has not been filled or removed. The job description matches the Career Compass result: the title, the employer, and the role type are consistent with what she saved.

The `application-initiated` outcome is recorded: character has navigated to the external posting. Career Compass's scope ends here. What happens on the employer's site is outside this universe.

`rule.data-privacy` governs the handoff: the character's profile data is not transmitted to the external employer. The link opens the job posting; it does not carry her profile content.

## Expected Outcomes

- **`application-initiated` recorded** — the character followed the link to the external posting. `severity: blocking`
- **The external posting matched the saved result** — title, employer, and role type are consistent. `severity: blocking`
- **No profile data transmitted to the external site** — `rule.data-privacy` enforced at the handoff boundary. `severity: blocking`
- **Career Compass context was preserved** — returning to the Career Compass tab after opening the posting does not lose her place in `location.saved-jobs`. `severity: warning`

## When It Goes Wrong

**The posting is filled or removed.** The role was live when she saved it; it is no longer accepting applications. The character followed the product's signal to a closed door. This is a staleness failure — `object.job-matching` data freshness governs it. A stale posting at application time is the highest-cost failure in the product's value chain.

**The posting does not match the saved result.** The link routes to the employer's general careers page rather than the specific role. She must search the site manually to find what she saved. The friction converts a confident application action into an uncertain search task — and may cause her to lose the specific role entirely.
