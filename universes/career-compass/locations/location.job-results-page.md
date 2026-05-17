```json
{
  "id": "location.job-results-page",
  "type": "location",
  "version": "1.0",
  "name": "The Job Results Page",
  "status": "active",
  "owned_by": "product-team",
  "spine_function": "acquisition",
  "system_state": {
    "profile_complete": true,
    "search_run": true,
    "results_returned": true,
    "result_count_minimum": 1
  },
  "connections": {
    "reached_from": ["location.profile-setup"],
    "characters_who_visit": ["character.returning-student"],
    "objects_present": ["object.job-matching"],
    "rules_in_effect": ["rule.response-latency", "rule.data-privacy"]
  }
}
```

# Location: {{self.name}}

## What This Place Is

{{self.name}} is not a page. It is a system state.

The state is defined by three conditions: a profile with sufficient data exists (`profile_complete: {{self.system_state.profile_complete}}`), a search has been run (`search_run: {{self.system_state.search_run}}`), and at least {{self.system_state.result_count_minimum}} result has been returned. The visual surface — a ranked list of job cards, each with a relevance signal — is how this state presents itself to the character. But two characters arriving at visually identical screens are in the same location only if the underlying state is the same.

The definitional boundary matters: the empty-results state is a different location (`location.no-results`), representing a system failure that needs its own scene coverage. Characters should not arrive at this location with zero results.

## The Atmosphere

The character arrives here having put effort into their profile. The emotional register of this moment is similar to opening a test result: they want good news and are braced for disappointment in roughly equal measure.

The atmosphere must support that weight. The layout, the relevance signal, and the copy should collectively communicate: *we looked carefully at what you told us, here is what we found, here is the basis for the ranking.* A list of job titles with no signal is not this location in any meaningful sense — it is a page that looks like results without functioning as results.

The character is in an interpretive mode. They are trying to understand what the system is telling them, not just read job titles. They will spend time with the top two or three results. They will look at the signal before they look at the job description.

If the character encounters one result that is obviously wrong, the atmosphere shifts to distrust. The location persists technically, but the character has left it emotionally. Subsequent results will be read with suspicion.

## What Is Present Here

- A ranked list of job match cards produced by `{{connections.objects_present.0}}`
- A per-card relevance signal (normalised; not a raw score; interpretable in comparison to other results)
- An attribution note on the top result indicating why it ranked highest
- The ability to open a result card for full explanation (transitions to `location.match-explanation-panel`, planned)
- The ability to save a result (transitions to `location.saved-jobs`, planned)
- Filtering controls (v1 scope: basic; triggers `location.search-refinement`, planned)

What is not present: raw scores, model-internal scores, percentile ranks against other users, or any signal that requires outside context to interpret.

## How You Arrive

You arrive here from `{{connections.reached_from.0}}` after a profile with sufficient data is submitted and a search runs successfully — meaning the system returns at least `{{self.system_state.result_count_minimum}}` result within the latency bound set by `{{connections.rules_in_effect.0}}`.

You may also arrive from `location.search-refinement` (planned) after adjusting a prior search.

A character with an incomplete profile cannot arrive here directly. The sparse-profile variant of this location has the same system state but different scene expectations — see `scene.sparse-profile-first-match`.

## How You Leave

- Opening a result for full explanation → `location.match-explanation-panel` (planned)
- Saving a result → `location.saved-jobs` (planned; returns here after saving)
- Refining the search → `location.search-refinement` (planned)
- Restarting the profile → `location.profile-setup`
- Session end

A character who leaves this location without having engaged with at least one result is a character the journey lost. That outcome warrants an adversarial scene.
