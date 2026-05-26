```json
{
  "id": "location.search-refinement",
  "type": "location",
  "version": "1.0",
  "name": "The Search Refinement Panel",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["career-compass", "v1"],
  "spine_function": "return",
  "system_state": {
    "prior_search_exists": true,
    "results_visible": true
  },
  "connections": {
    "reached_from": ["location.job-results-page"],
    "leads_to": ["location.job-results-page"],
    "characters_who_visit": ["character.returning-student"],
    "objects_present": ["object.job-matching"],
    "rules_in_effect": ["rule.response-latency"]
  }
}
```

# Location: {{self.name}}

## What This Place Is

{{self.name}} is the state the system enters when a character wants to adjust the parameters of an existing search without returning to onboarding. The defining conditions: `prior_search_exists: {{self.system_state.prior_search_exists}}` and `results_visible: {{self.system_state.results_visible}}`. The character has already seen results and wants to change what they are seeing — not by updating their profile, but by narrowing, broadening, or reorienting the search.

Refinement is not onboarding. Onboarding collected the foundational profile. Refinement adjusts the search lens applied to that profile. A character who says "show me only remote roles" or "focus on roles that emphasise SQL over general analytics" is not changing who they are — they are changing what they want to surface from who they are.

## The Atmosphere

The character arrives here as someone who has already engaged with the results. They know the product works at some level — they are not abandoning, they are adjusting. The atmosphere is exploratory and lower-anxiety than the first results encounter.

The risk in this location is frustration: if the refinement controls are too limited, too complex, or if re-running the search with refinements still returns results that feel unresponsive to the adjustment, the character concludes the search is not actually using their parameters. That is a trust loss that is harder to recover than a first-results miss.

## What Is Present Here

- Adjustable search parameters: target role focus, location preference, seniority signal weight
- A clear indication of what will change when the refined search runs
- A re-run trigger (the refined search is not automatic — the character initiates it)
- A path back to `{{connections.leads_to.0}}` without running a new search (for characters who changed their mind)

What is not present: profile editing. If the character wants to change their underlying profile data, they return to `location.profile-setup`. Refinement adjusts the search; onboarding adjusts the profile. These are separate tools because they have different consequences — a profile change is permanent; a refinement is session-scoped.

## How You Arrive

From `{{connections.reached_from.0}}`: the character has reviewed their results and decided the lens needs adjusting. A character without prior results cannot arrive here — refinement requires something to refine.

## How You Leave

Back to `{{connections.leads_to.0}}` with a refreshed results set that reflects the refinement. `rule.response-latency` governs the re-run — a character who waited for original results and then waits again for refined results is running a patience deficit that the quality of results must overcome.
