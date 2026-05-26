```json
{
  "id": "location.saved-jobs",
  "type": "location",
  "version": "1.0",
  "name": "The Saved Jobs List",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["career-compass", "v1"],
  "spine_function": "return",
  "system_state": {
    "saved_results_count_minimum": 1,
    "character_has_prior_search": true
  },
  "connections": {
    "reached_from": ["location.job-results-page"],
    "leads_to": ["location.job-results-page"],
    "characters_who_visit": ["character.returning-student"],
    "objects_present": ["object.job-matching"],
    "rules_in_effect": ["rule.data-privacy"]
  }
}
```

# Location: {{self.name}}

## What This Place Is

{{self.name}} is the state the system enters when a character has at least one saved result and chooses to review it. The defining conditions: `saved_results_count >= {{self.system_state.saved_results_count_minimum}}` and `character_has_prior_search: {{self.system_state.character_has_prior_search}}`.

This location does not exist until `scene.saving-a-result` completes. Before the first save, there is nothing here. After the first save, the character has a persistent shortlist they can return to across sessions.

This is a deliberate space. The character came here because they chose to. They are not browsing — they are reviewing candidates they already evaluated. The emotional register is different from `location.job-results-page`: less "let's see what the system says," more "let me look again at what I already decided was worth a second look."

## The Atmosphere

The character arrives with prior commitment. They saved these results for a reason. The location reinforces that the reason still holds — it does not re-rank or re-explain. It presents the shortlist as the character left it.

The atmosphere is focused and lower-stakes than the initial results encounter. The character is past the first-impression phase. They are now in the decision phase: which of these saved results do I actually pursue?

A failure of this location is not wrong results — the results were already evaluated. A failure is a list that feels stale, disorganised, or abandoned. The character should feel that their effort in saving these results was worthwhile — that the system held onto what they cared about.

## What Is Present Here

- The character's saved result cards, in the order they were saved
- The relevance signals as they were at save time (not re-computed unless the character explicitly refreshes)
- The ability to open a saved result for its full explanation (transitions to `location.match-explanation-panel`)
- The ability to remove a result from the saved list
- A clear path back to `{{connections.leads_to.0}}` to run a new or refined search

What is not present: new unsaved results, recommended additions to the shortlist, or any prompt to upgrade or take immediate action. This location is the character's space, not the product's upsell surface.

## How You Arrive

From `{{connections.reached_from.0}}`: the character has saved at least one result during a prior search session and navigated to this list. This location does not exist before `scene.saving-a-result` produces `character.saved_results_count >= 1`.

## How You Leave

- Back to `{{connections.leads_to.0}}` to run another search or review the full results list
- Into `location.match-explanation-panel` by opening a saved result's explanation
- Session end

A character who leaves this location having removed all saved results has returned to the state before `scene.saving-a-result`. `location.saved-jobs` is technically still accessible, but it is now empty — and an empty saved list is an important failure signal for the return-visit journey.
