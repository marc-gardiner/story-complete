```json
{
  "id": "location.match-explanation-panel",
  "type": "location",
  "version": "1.0",
  "name": "The Match Explanation Panel",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["career-compass", "v1"],
  "spine_function": "acquisition",
  "context_refs": { "persona": "character.returning-student" },
  "system_state": {
    "result_selected": true,
    "explanation_loaded": true,
    "profile_data_available": true
  },
  "connections": {
    "reached_from": ["location.job-results-page"],
    "leads_to": ["location.job-results-page"],
    "characters_who_visit": ["character.returning-student"],
    "objects_present": ["object.match-explanation"],
    "rules_in_effect": ["rule.data-privacy"]
  }
}
```

# Location: {{self.name}}

## What This Place Is

{{self.name}} is the state the system enters when a character has selected a specific match result and requested its explanation. The defining conditions: `result_selected: {{self.system_state.result_selected}}`, `explanation_loaded: {{self.system_state.explanation_loaded}}`, and `profile_data_available: {{self.system_state.profile_data_available}}`.

This is not a separate page. It is a focused state — an expansion of the result card, or a panel overlaid on the results list. The character is still at the results list in the background. They are temporarily zoomed into a single result to understand why it was there.

The distinction matters for narrative: a character in this location has not left the results page. They have gone deeper into one result. The exit is back to where they came from, not forward to a new task.

## The Atmosphere

The character arrives here because the relevance signal caught their attention and they want to know if it is justified. The panel has to earn the trust that the signal implied.

The emotional register is interrogation, not discovery. The character is not learning something new about themselves — they are asking the system to prove it saw them. "You said Strong match. Show me why."

The explanation that earns this moment is specific. It names the character's `{{persona.context.prior_field}}` background not as a category ("healthcare experience") but as a specific applied skill ("clinical patient record accuracy maps to data quality requirements in this role"). The character already knows they have healthcare experience. They need to know why the system thought it mattered for this job.

An explanation that tells the character something they could have guessed from the job title has failed. An explanation that tells them something they could not have connected without the system's signal — and that turns out to be true — builds the kind of trust that brings them back.

## What Is Present Here

- The explanation produced by `{{connections.objects_present.0}}`: named attribution elements ranked by contribution weight
- A reference to the specific profile fields that contributed — written for the character to verify, not just to read
- The relevance signal score in context with the attributed elements — so the character can map from "Strong match" to the specific reasons
- A clear path back to `{{connections.leads_to.0}}`

What is not present: comparison to other results, advice to apply, advice to improve the profile, or any forward-looking recommendation. This location is retrospective — it explains what already happened in the ranking, not what the character should do next.

## How You Arrive

From `{{connections.reached_from.0}}`: the character selected a result card and opened the full explanation. The system loads `{{connections.objects_present.0}}` for the selected result and enters this state. The explanation must load within the latency bound of `rule.response-latency` — a character who waited for job results and then waits again for the explanation is in an anxiety loop, not an insight moment.

## How You Leave

There is one exit: back to `{{connections.leads_to.0}}`. The character has read what they came to read. They return to the results list with a calibrated understanding of what the signal means and how to use it. They may save the result they just read the explanation for, or they may read the explanation of another, or they may exit the session. All of those paths flow through the return to results.

A character who leaves this location confused — who read the explanation and does not understand it better than before — has experienced a failure of `{{connections.objects_present.0}}`, not a failure of this location.
