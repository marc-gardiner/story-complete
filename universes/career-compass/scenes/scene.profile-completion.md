```json
{
  "id": "scene.profile-completion",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.profile-setup",
  "object": "object.onboarding",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "condition": "character.account_created == true"
    },
    {
      "condition": "character.profile_entries == 0"
    }
  ],
  "tags": [
    "career-compass",
    "v1",
    "happy-path"
  ],
  "world_change": [
    {
      "id": "profile-complete",
      "description": "character has submitted a profile with sufficient entries for confident matching; onboarding outcome profile-saved is recorded",
      "outcome_type": "state-change"
    },
    {
      "id": "target-field-recorded",
      "description": "character's declared target field is persisted and available to the matching system for every subsequent search",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "follows_from": [
      "story.account-creation"
    ],
    "leads_to": [
      "scene.first-match-encounter"
    ],
    "contrasts_with": [
      "scene.sparse-profile-first-match"
    ],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "anxious",
    "expectation": "She expects the form to be like every other platform — indifferent to the complexity of her history, designed for someone whose career was linear",
    "fear": "That entering the caregiving gap honestly will mark her as less viable, and that giving the system her full self is an exposure she cannot take back"
  },
  "character_state_after": {
    "emotional": "hopeful",
    "shift": "The system accepted her gap without friction and without judgment — she submitted her real history and nothing collapsed; for the first time in this job search, she has acted from authenticity rather than self-protection"
  },
  "expected_outcomes": [
    {
      "id": "scene.profile-completion/o1",
      "outcome": "object.onboarding outcome profile-saved is recorded",
      "severity": "blocking",
      "telemetry": { "event": "profile.completed" }
    },
    {
      "id": "scene.profile-completion/o2",
      "outcome": "The system accepted the caregiving gap without friction or penalty",
      "severity": "blocking",
      "telemetry": { "event": "profile.gap-accepted" }
    },
    {
      "id": "scene.profile-completion/o3",
      "outcome": "Character understands what happens next after submitting",
      "severity": "blocking",
      "telemetry": { "event": "profile.submission-confirmed" }
    },
    {
      "id": "scene.profile-completion/o4",
      "outcome": "character.profile_entries meets the completeness threshold for confident matching",
      "severity": "blocking",
      "telemetry": { "event": "profile.completed" }
    }
  ]
}
```

# Scene: Profile Completion

This is the first scene of `story.job-search-journey` and the scene whose `world_change` satisfies the primary precondition on `scene.first-match-encounter`: `object.onboarding outcome: profile-saved`.

The scene is not about the form. The form is the mechanism. The scene is about whether {{primary_character.name}} decides to put her real history into the system — the complicated history, the career gap, the twelve years that feel both important and potentially disqualifying — or whether she hedges.

## Setup

{{primary_character.name}} has just created her account. She is at `location.profile-setup`. Her current state: `{{preconditions.0.condition}}` and `{{preconditions.1.condition}}`. The system is waiting for her to begin.

She has done this on other platforms. She knows the shape of the questions. She does not yet know whether this platform will do anything different with the answers.

Her profile data is real and complicated: `{{primary_character.context.work_experience}}` as a `{{primary_character.context.prior_field}}`, a caregiving gap she has not publicised before, and a `{{primary_character.context.education_status}}` that does not come with years of matching job experience. She has a declared target: data analytics. She has transferable skills she can articulate but cannot prove by title.

The question the scene turns on is: does she give the system all of this, or does she give it the safe version?

## The Interaction

The onboarding interface asks for work history first. {{primary_character.name}} enters the dental hygiene years — the full `{{primary_character.context.work_experience}}`. She is not sure whether this helps or hurts. She enters it anyway. The system does not react negatively; it asks for more detail about role and responsibilities.

She enters the certificate. The system asks when she completed it. She enters the date. The system asks for her target role. She selects "data analyst" and adds a note: she's open to adjacent roles if the match is strong.

The gap. The system asks about the period between her last job and the certificate program. The system does not call it a gap — it asks about the period in neutral terms. {{primary_character.name}} writes a single sentence: "primary caregiver for family member." The system accepts it without comment.

She submits. The profile has `profile_entries >= {{object.completeness_thresholds.complete_threshold}}`. The system records `object.onboarding outcome: profile-saved` and routes her to `location.job-results-page`.

## Expected Outcomes

- **`object.onboarding outcome: profile-saved` is recorded** — this is the primary postcondition; without it, `scene.first-match-encounter` is unreachable. `severity: blocking`
- **`character.profile_entries >= {{object.completeness_thresholds.complete_threshold}}`** — the threshold that distinguishes this scene from the sparse path. `severity: blocking`
- **The system accepted the caregiving gap without friction** — a field that asks "what were you doing during this period?" must not penalise an honest answer. Any system behaviour that makes {{primary_character.name}} feel she should hide the gap is a failure of this scene. `severity: blocking`
- **{{primary_character.name}} understands what happens next** — she submitted her profile; she should see a clear signal that the system is now doing something with it. Submitting to a black box is not a resolved interaction. `severity: blocking`
- **The form communicated why the requested data matters** — not in a modal or tooltip, but in the framing of the questions themselves; {{primary_character.name}} should leave knowing roughly how her inputs map to her results. `severity: warning`
- **The tone of the interface matched {{primary_character.name}}'s scepticism without amplifying it** — clinical and neutral is better than cheerful and generic. `severity: warning`

## When It Goes Wrong

**The system penalises the career gap.** If the onboarding flow treats the gap as a negative signal — by displaying a warning, skipping fields, or routing to a degraded experience — it has violated the scene's core requirement. {{primary_character.name}} entered honest data. The system must handle it neutrally.

**The form is too long.** {{primary_character.name}} has `{{primary_character.context.job_search_urgency}}` urgency. A profile form that takes more than ten minutes to complete produces abandonment, not completion. Every field beyond the minimum required for confident matching must justify itself against this constraint.

**The form is too short and the results are bad.** The inverse failure: onboarding asks for so little that `profile_entries` never reaches `{{object.completeness_thresholds.complete_threshold}}`, and every user routes to the sparse path. An object that always produces `profile-incomplete` is not functioning as designed.

**The system produces no signal after submission.** {{primary_character.name}} clicks submit and nothing perceptibly changes. She does not know whether the system received her profile, is processing it, or encountered an error. A blank transition is an abandonment point even after a completed profile.

**The target field declaration is lost.** {{primary_character.name}} declared "data analytics" as her target. If `scene.first-match-encounter` produces results that ignore this declaration — because the target field was not stored or not transmitted — the onboarding scene failed to record what it was supposed to record. This is a `contradicts` risk: the world_change here must guarantee the data is available for the next scene's matching logic.

## World Change

After this scene:

- `object.onboarding outcome: profile-saved` — the primary postcondition; satisfies `scene.first-match-encounter`'s precondition
- `character.profile_entries >= {{object.completeness_thresholds.complete_threshold}}`
- `character.search_count == 0` — unchanged; this is the first scene, no search has been run
- {{primary_character.name}}'s target field declaration (`data analytics`) is recorded and available to `object.job-matching`
- {{primary_character.name}}'s caregiving gap is recorded and must not re-surface as a negative signal in any downstream scene

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Contrasts with: `{{connections.contrasts_with.0}}` — same character, same location, same object; different data submitted; different outcome and downstream path
