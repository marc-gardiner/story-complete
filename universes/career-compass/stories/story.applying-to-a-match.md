```json
{
  "id": "story.applying-to-a-match",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "story_type": "transactional",
  "character": "character.returning-student",
  "tags": ["career-compass", "v1"],
  "scenes": [
    "scene.saving-a-result",
    "scene.application-action"
  ],
  "entry_conditions": [
    { "source": "scene.first-match-encounter", "condition": "character has seen at least one match result" },
    { "condition": "character.search_count >= 1" }
  ],
  "world_effects": [
    "character has saved at least one match result",
    "character has initiated an application to at least one external job posting",
    "the product has delivered its terminal conversion value: a confident application action"
  ],
  "decision_log": "follows_from story.job-search-journey: conversion requires the character to have seen at least one ranked result; saving and applying presuppose a result exists to act on. This is a state dependency — the story's entry_conditions make it unreachable without a prior search — not a sequencing preference.",
  "connections": {
    "follows_from": ["story.job-search-journey"],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    {
      "scene": "scene.saving-a-result",
      "beat": "She saves a result — not because she is ready to apply but because the signal was specific enough to be worth returning to; saving is a commitment of attention, not yet of action"
    },
    {
      "scene": "scene.application-action",
      "beat": "She applies. She has gone from skeptical visitor to applicant. The product carried her to this threshold with a specific signal and a reason to believe this role was worth her investment — the most scarce resource she has."
    }
  ]
}
```

# Story: Applying To A Match

{{character.name}} saves a match result and then follows it to an external application. This is the product's terminal conversion story — the sequence that ends in a real application initiated with a signal the product provided.

## The Journey

This story begins after `story.job-search-journey` has completed: {{character.name}} has seen her first ranked results and has at least one she considers promising enough to save.

In `scene.saving-a-result`, she saves a result to `location.saved-jobs`. This is a commitment of attention: she is not applying yet, but she has flagged a result for follow-up. The product's job is to make this action sticky — the saved result should be easy to return to and should retain the context she evaluated it with.

In `scene.application-action`, she returns to her saved result and clicks through to the external posting. Career Compass's scope ends here — it produced the signal; the application happens outside the product. The handoff must be clean: the external posting must match what she saved, and no profile data may be transmitted.

## How We Know It Worked

1. **Character saved at least one result** — `scene.saving-a-result` world_change recorded. `severity: blocking`
2. **Character initiated an external application** — `scene.application-action` world_change recorded. `severity: blocking`
3. **The external posting matched the saved result** — title, employer, and role type consistent. `severity: blocking`
4. **`rule.data-privacy` enforced at the handoff** — no profile data transmitted to the external employer. `severity: blocking`

## Where It Can Go Wrong

**The role is stale.** The posting was live when she saved it; it has closed since. The product delivered her to a dead link. Application failure attributable to data staleness is the most damaging failure in the conversion chain — she invested real emotional energy in this role.

**She cannot find her saved results.** The saved results list (`location.saved-jobs`) is not prominent enough to return to easily. Her saved results expire, are paginated away, or require re-authentication to access in a return session. Saving a result that cannot be retrieved is identical to not saving it.

## Connections

- Follows from: `{{connections.follows_from.0}}` — requires at least one job search run and one result viewed
