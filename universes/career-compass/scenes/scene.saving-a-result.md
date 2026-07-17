```json
{
  "id": "scene.saving-a-result",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "scene_type": ["threshold", "resolution"],
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.job-matching",
  "pass_threshold": 0.85,
  "prominence": "minor",
  "tags": ["career-compass", "v1", "happy-path"],
  "preconditions": [
    { "source": "scene.first-match-encounter", "condition": "character has seen at least one match result" },
    { "condition": "character.search_count >= 1" },
    { "condition": "character.saved_results_count == 0" }
  ],
  "world_change": [
    {
      "id": "result-saved",
      "description": "character has at least one saved result; location.saved-jobs is now accessible",
      "outcome_type": "state-change"
    },
    {
      "id": "intent-recorded",
      "description": "character's engagement status advances to intent — they have committed to at least one result for follow-up",
      "outcome_type": "verification"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.saving-a-result/o1",
      "outcome": "**The save action is visible and operable from the result card without secondary interaction** — the control must be findable by a user who is not exploring the interface."
    },
    {
      "id": "scene.saving-a-result/o2",
      "outcome": "**The save state is confirmed immediately after the action** — the card reflects the saved state without delay; no spinner, no confirmation modal, no friction."
    },
    {
      "id": "scene.saving-a-result/o3",
      "outcome": "**The saved results are accessible after the session ends** — the save must persist; a result that appears saved during a session but is lost on return is a trust violation."
    },
    {
      "id": "scene.saving-a-result/o4",
      "outcome": "**The data-privacy rule governs what is stored** — saving a result must not expose the character's profile data to the result's source."
    },
    {
      "id": "scene.saving-a-result/o5",
      "outcome": "**{{character.name}} is not prompted to apply, upgrade, or take any action beyond saving** — the save completes silently; no upsell, no redirect."
    },
    {
      "id": "scene.saving-a-result/o6",
      "outcome": "**The saved state is visually distinct from unsaved results in the same list** — {{character.name}} should be able to tell at a glance which results she has already saved."
    }
  ],
  "connections": {
    "follows_from": ["scene.first-match-encounter"],
    "leads_to": [],
    "rules_in_effect": ["rule.response-latency", "rule.data-privacy"]
  },
  "character_state": {
    "emotional": "confident",
    "expectation": "She expects the save to work the way basic digital actions work — that clicking a control produces a result without ceremony or interrogation",
    "fear": "That saving will trigger a paywall or a prompt to apply before she is ready — that committing to a shortlist will be treated by the system as a signal to escalate when she wants to stay in deliberation"
  },
  "character_state_after": {
    "emotional": "relieved",
    "shift": "The save was frictionless and silent — the result is hers now, without anyone asking why or what she intends to do with it; she has staked a claim on her own terms and the system respected that"
  }
}
```

# Scene: Saving a Result

This scene closes `story.job-search-journey`. {{character.name}} has read at least one result, evaluated its relevance signal, and decided one result is worth returning to. The save action is the moment the session converts from exploration to intent.

## Setup

{{character.name}} is still at {{location.name}}. She has read at least the top two results. One of them — a Healthcare Data Analyst role — has earned her attention. She does not want to apply now: she wants to read the full job description later, on her own time, without losing the result. She is looking for a way to hold onto it.

The conditions entering this scene: `{{preconditions.1.condition}}` (a search has been run), `{{preconditions.2.condition}}` (she has not yet saved anything), and `{{preconditions.0.condition}}` via `{{preconditions.0.source}}`.

She is not in a hurry. She is deliberate. She does not want to apply to something she has not read thoroughly. The save action is not a commitment — it is a shortlist.

## The Interaction

{{character.name}} sees a save control on the result card she has been reading. The control is visible without requiring hover or secondary interaction — it is part of the card's visible surface, not buried in a menu. She clicks it.

The card responds immediately: the save indicator changes state. There is no loading delay, no modal asking her to confirm, no prompt to "upgrade to save more." The result is saved. The system records the save and notes the result is now accessible from `location.saved-jobs`.

She scans the remaining results. She saves a second one — a Health Data Coordinator role whose relevance signal is lower but whose job description preview seems closer to her prior clinical experience. She is hedging: one ambitious match, one safer one.

She does not save the third result. She closes the page.

## Expected Outcomes

- **The save action is visible and operable from the result card without secondary interaction** — the control must be findable by a user who is not exploring the interface. `severity: blocking`
- **The save state is confirmed immediately after the action** — the card reflects the saved state without delay; no spinner, no confirmation modal, no friction. `severity: blocking`
- **The saved results are accessible after the session ends** — the save must persist; a result that appears saved during a session but is lost on return is a trust violation. `severity: blocking`
- **The data-privacy rule governs what is stored** — saving a result must not expose the character's profile data to the result's source. `severity: blocking`
- **{{character.name}} is not prompted to apply, upgrade, or take any action beyond saving** — the save completes silently; no upsell, no redirect. `severity: warning`
- **The saved state is visually distinct from unsaved results in the same list** — {{character.name}} should be able to tell at a glance which results she has already saved. `severity: warning`

## When It Goes Wrong

**The save control is not visible without hover.** {{character.name}} does not hover. She reads on a touch device or she simply does not explore the card surface for hidden controls. If the save is only discoverable by hover, a significant portion of deliberate users will never find it. The scene fails at first access.

**The save completes but the state does not persist.** {{character.name}} returns in a new session and her saved results are empty. She saved two results she intended to investigate. They are gone. She does not trust the system with her attention a second time. This is an application failure, not a UX failure — it is a hard loss.

**A confirmation modal interrupts the save.** "Are you sure you want to save this result?" {{character.name}} was sure before she clicked. The confirmation adds friction to a low-stakes action and signals that the system treats saving as consequential when it is not. She saves less because it costs more each time.

**The system prompts for account upgrade to save.** {{character.name}} has been deliberate with her profile. She has earned the right to save a result. A paywall on the save action — before she has seen any value from the product — will end the session. This is a trust-breaking moment disguised as a conversion opportunity.

**The privacy rule is violated.** Saving a result causes the result's source system to be notified of {{character.name}}'s interest — before she has consented to contact. A save is an internal action; it must not be visible outside the platform.

## World Change

After this scene:

- `character.saved_results_count >= 1` — {{character.name}} has at least one saved result; this is a new world state produced here and available as a precondition for subsequent scenes
- `location.saved-jobs` is now accessible to {{character.name}} — the saved-jobs context did not exist before this scene; it is created by the first save
- {{character.name}}'s engagement is recorded as `intent` — she has moved from observer to someone with a shortlist; the system can treat her differently in `story.return-visit-job-search`
- `story.job-search-journey` is complete — all scenes in the story have been traversed; {{character.name}} has a match history, has calibrated to the relevance signal, and has at least one saved result

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
