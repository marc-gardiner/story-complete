```json
{
  "id": "location.no-results",
  "type": "location",
  "version": "1.0",
  "name": "The No-Results State",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["career-compass", "v1"],
  "spine_function": "lack",
  "system_state": {
    "profile_complete": true,
    "search_run": true,
    "results_returned": false,
    "result_count": 0
  },
  "connections": {
    "reached_from": ["location.job-results-page"],
    "leads_to": ["location.profile-setup", "location.search-refinement"],
    "characters_who_visit": ["character.returning-student"],
    "objects_present": ["object.job-matching"],
    "rules_in_effect": []
  }
}
```

# Location: {{self.name}}

## What This Place Is

{{self.name}} is the state the system enters when a search completes but returns zero matching results. The defining conditions: `profile_complete: {{self.system_state.profile_complete}}`, `search_run: {{self.system_state.search_run}}`, `results_returned: {{self.system_state.results_returned}}`.

This is not `location.job-results-page` with an empty list. It is a distinct system state. The character came expecting to see something. They found nothing. That is a specific failure mode with its own expected behaviour, and it needs its own scene coverage — a blank list is not the same as a results list with no results on it.

This location should be rare. A system that routes characters here frequently has either over-restricted its matching logic or has an insufficient data source. Either way, it is a product failure, not a user failure.

## The Atmosphere

The character arrives here after investing real effort in their profile. They submitted information that felt personal and complicated. They waited for results. They received nothing.

The atmosphere is the hardest of any location in the Career Compass universe to recover from. The character has been told — functionally, if not literally — that the system has nothing for them. The design challenge is to prevent this from feeling like a verdict on the character. It must feel like a system limitation — honest, specific, and with a clear path forward.

A generic "no results found" is a trust-ending moment. A specific explanation — "we did not find roles matching data analytics with a healthcare background in your selected region in our current dataset; here is what we do have and what could help" — is a trust-preserving moment. The system failed to match. It should not pretend otherwise, but it should communicate the failure honestly and specifically.

## What Is Present Here

- A clear statement of why no results were returned, specific to the character's search parameters
- At minimum one of: a path to broaden the search via `{{connections.leads_to.1}}`, or a prompt to check back (if the data source is known to update), or a path to revisit the profile via `{{connections.leads_to.0}}`
- No false positives — do not surface low-relevance results to avoid an empty state; empty is better than misleading

What is not present: job listings the system knows are irrelevant, generic career advice, or any framing that implies the character's profile is the problem rather than the data source's coverage.

## How You Arrive

From `{{connections.reached_from.0}}`: a search ran and returned zero results. This should not be reachable for a character with a complete profile in a functional system with adequate data coverage. If it is reachable, that is a signal to audit either the matching logic or the data source.

## How You Leave

- To `{{connections.leads_to.0}}` to revise the profile (a significant decision — the character is changing their fundamental data, not just their search parameters)
- To `{{connections.leads_to.1}}` to broaden the search parameters without changing the underlying profile
- Session end — the most likely outcome; a character who arrives here is at high risk of not returning
