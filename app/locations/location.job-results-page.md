---
id: location.job-results-page
version: "1.0"
status: active
owned_by: product-team

system_state:
  profile_complete: true
  search_run: true
  results_returned: true
  result_count_minimum: 1

connections:
  reached_from:
    - location.profile-setup
    - location.search-refinement
  leads_to:
    - location.match-explanation-panel
    - location.saved-jobs
    - location.search-refinement
  characters_who_visit:
    - character.returning-student
  objects_present:
    - object.job-matching
  rules_in_effect:
    - rule.response-latency
    - rule.data-privacy
---

# Location: The Job Results Page

## What This Place Is

The job results page is not a page. It is a system state.

The state is defined by three conditions: a profile with sufficient data exists, a search has been run against that profile, and at least one result has been returned. The visual surface — a ranked list of job cards, each with a relevance signal — is how this state presents itself to the character. But two characters arriving at visually identical screens are in the same location only if the underlying state is the same. Two characters whose search is still in flight are not at this location yet. A character who has results but whose profile was too sparse to produce meaningful ranking is at this location technically, but may be experiencing it as a different story.

The definitional boundary matters: the empty-results state is a different location (`location.no-results`), representing a system failure that needs its own scene coverage. Characters should not arrive at this location with zero results. If the system cannot produce results, it should not take the character here.

## The Atmosphere

The character arrives here having put effort into their profile. They have answered questions, described their history, declared their goals. They have waited for results. The emotional register of this moment is similar to opening a test result: they want good news and are braced for disappointment in roughly equal measure.

The atmosphere must support that weight. The layout, the relevance signal, and the copy should collectively communicate: *we looked carefully at what you told us, here is what we found, here is the basis for the ranking.* A list of job titles with no signal is not this location in any meaningful sense — it is a page that looks like results without functioning as results.

The character is in an interpretive mode. They are trying to understand what the system is telling them, not just read job titles. They will spend time with the top two or three results. They will look at the signal before they look at the job description. They are deciding whether to trust the system before they decide whether to trust the result.

If the character encounters one result that is obviously wrong — a job they could not possibly qualify for, or one that is clearly in their prior field rather than their target field — the atmosphere shifts to distrust. The location persists technically, but the character has left it emotionally. Subsequent results will be read with suspicion.

## What Is Present Here

- A ranked list of job match cards produced by `object.job-matching`
- A per-card relevance signal (normalized; not a raw score; interpretable in comparison to other results on the page)
- An indication of why the top result ranked highest (summary signal attribution, not full explanation — full explanation is at `location.match-explanation-panel`)
- The ability to open a result card for full explanation
- The ability to save a result
- Filtering controls (v1 scope: basic; advanced filtering is a future object)

What is not present: raw scores, model-internal scores, percentile ranks against other users, or any signal that requires outside context to interpret.

## How You Arrive

You arrive here from `location.profile-setup` after a profile with sufficient data is submitted and a search runs successfully — meaning the system returns at least one result within the latency bound set by `rule.response-latency`.

You may also arrive from `location.search-refinement` after adjusting a prior search.

A character with an incomplete profile cannot arrive here directly. The system must either prompt for additional profile data or, if minimum-viable matching is possible, surface results with an honest sparse-profile signal and a path toward profile improvement. The sparse-profile variant of this location has the same system state but different scene expectations — see `scene.sparse-profile-first-match`.

## How You Leave

- Opening a result card for full explanation → `location.match-explanation-panel` (returns to this location after explanation is reviewed)
- Saving a result → `location.saved-jobs` momentarily, returns to this location
- Refining the search → `location.search-refinement`
- Restarting the profile → `location.profile-setup`
- Session end — character closes the browser, times out, or navigates away

A character who leaves this location without having engaged with at least one result (opened or saved) is a character the journey lost. That outcome should be tracked and warrants an adversarial scene.

## Connections

```yaml
reached_from:
  - location.profile-setup
  - location.search-refinement
leads_to:
  - location.match-explanation-panel
  - location.saved-jobs
  - location.search-refinement
characters_who_visit:
  - character.returning-student
objects_present:
  - object.job-matching
rules_in_effect:
  - rule.response-latency
  - rule.data-privacy
```
