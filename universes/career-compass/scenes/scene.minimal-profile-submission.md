```json
{
  "id": "scene.minimal-profile-submission",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "scene_type": "threshold",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.profile-setup",
  "object": "object.onboarding",
  "pass_threshold": 0.80,
  "prominence": "moderate",
  "tags": ["career-compass", "v1", "adversarial-path"],
  "preconditions": [
    { "condition": "character.account_created == true" },
    { "condition": "character.profile_entries == 0" }
  ],
  "expected_outcomes": [
    {
      "id": "scene.minimal-profile-submission/o1",
      "outcome": "**The system accepts the sparse submission without blocking or warning** — the character chose to submit minimal data; the system's job is to route her, not to lecture her."
    },
    {
      "id": "scene.minimal-profile-submission/o2",
      "outcome": "**`object.onboarding outcome: profile-incomplete` is recorded** — this is the routing outcome that directs {{character.name}} to `scene.sparse-profile-first-match`; without it, the adversarial path is broken."
    },
    {
      "id": "scene.minimal-profile-submission/o3",
      "outcome": "**The form does not penalise omissions with friction** — no \"are you sure?\" prompts, no grayed-out continue button, no warning banners. The character submitted what she submitted. Accept it."
    },
    {
      "id": "scene.minimal-profile-submission/o4",
      "outcome": "**{{character.name}} understands that results are coming** — even on sparse submission, she sees a clear signal that the system is working on something."
    }
  ],
  "connections": {
    "follows_from": ["story.account-creation"],
    "leads_to": ["scene.sparse-profile-first-match"],
    "contrasts_with": ["scene.profile-completion"],
    "rules_in_effect": []
  },
  "world_change": [
    {
      "id": "profile-incomplete",
      "description": "Character submitted a sparse profile below the completeness threshold; routed to the sparse-profile path"
    },
    {
      "id": "target-and-skills-recorded",
      "description": "Character's declared target (data analytics) and skills are captured in the system, even with minimal entries"
    }
  ],
  "character_state": {
    "emotional": "hesitant",
    "expectation": "She expects the form to be a trap — a place where giving more data produces no better results and only increases her exposure to a system she does not yet trust",
    "fear": "That investing thirty minutes in a detailed profile will produce the same irrelevant results she has gotten everywhere else — that the cost of honesty is effort spent for nothing"
  },
  "character_state_after": {
    "emotional": "nervous",
    "shift": "She submitted just enough to run a test — the profile form did not block her or shame her for the omissions, and now she is waiting to see whether the system earns more"
  }
}
```

# Scene: Minimal Profile Submission

This is the adversarial counterpart to `{{connections.contrasts_with.0}}`. The same character. The same location. The same object. The same questions on screen. A different decision about how much to answer.

## Setup

{{character.name}} has just created her account. She is at `{{location.name}}`. Her state: `{{preconditions.0.condition}}` and `{{preconditions.1.condition}}`.

She is not in a trusting mood today. She may have had a discouraging experience on another platform. She may be time-pressured and unwilling to invest in a form before she knows whether the product is worth it. She may simply want to see what the system does with minimal information before she decides to give it more.

Whatever the reason, she is doing the minimum. She does not want to enter the complicated history — the dental hygiene years, the caregiving gap — until she knows the system will do something useful with it. She will give it enough to run a search and judge from the results.

She enters her declared target: data analytics. She adds one skill: Excel. She does not enter work history, education, or the certificate. She submits.

`character.profile_entries < {{object.completeness_thresholds.sparse_threshold}}`. The system receives a sparse profile.

## The Interaction

The form accepts her submission. It does not block her — the minimum completeness threshold is `object.onboarding.completeness_thresholds.minimum_entries`, and she has met it. It does not warn her or demand more. It accepts what she gave it.

The outcome is `object.onboarding outcome: profile-incomplete`. The system records the sparse profile and routes {{character.name}} to `location.job-results-page` via the sparse-profile path.

She does not know she is on a different path than the full-profile submission. She submitted her profile. She is now going to results.

## Expected Outcomes

- **The system accepts the sparse submission without blocking or warning** — the character chose to submit minimal data; the system's job is to route her, not to lecture her. `severity: blocking`
- **`object.onboarding outcome: profile-incomplete` is recorded** — this is the routing outcome that directs {{character.name}} to `scene.sparse-profile-first-match`; without it, the adversarial path is broken. `severity: blocking`
- **The form does not penalise omissions with friction** — no "are you sure?" prompts, no grayed-out continue button, no warning banners. The character submitted what she submitted. Accept it. `severity: blocking`
- **{{character.name}} understands that results are coming** — even on sparse submission, she sees a clear signal that the system is working on something. `severity: warning`

## When It Goes Wrong

**The system blocks submission.** It requires a minimum number of fields before allowing continue. {{character.name}} cannot see results without giving more data. She exits. The system never gets a chance to show what it can do with sparse input, and the sparse-profile adversarial path does not exist as a real user path.

**The system treats the sparse submission identically to a complete one.** The outcome recorded is `profile-saved` instead of `profile-incomplete`. {{character.name}} arrives at the full-confidence results page with a sparse profile. The matching logic has nothing to differentiate on. Results are either over-confident or meaningless. The `contrasts_with` relationship between this scene and `{{connections.contrasts_with.0}}` exists to prevent this — the routing fork must fire.

**The form asks {{character.name}} to reconsider.** A modal appears: "Your profile is incomplete. Add more detail for better results." {{character.name}} closes it. The system has already told her what she already knew and has not given her a reason to change course. The prompt is friction, not persuasion.

## World Change

After this scene:

- `object.onboarding outcome: profile-incomplete` is recorded — this is the precondition for `{{connections.leads_to.0}}`
- `character.profile_entries < {{object.completeness_thresholds.sparse_threshold}}` — below the threshold that would produce confident matching
- {{character.name}}'s declared target (data analytics) is recorded and must influence the sparse results, even though the profile is thin
- {{character.name}} does not know she is on an adversarial path — from her perspective, she submitted a profile and is waiting for results

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Contrasts with: `{{connections.contrasts_with.0}}`
