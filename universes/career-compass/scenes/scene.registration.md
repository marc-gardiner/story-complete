```json
{
  "id": "scene.registration",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.profile-setup",
  "object": "object.onboarding",
  "scene_type": "standard",
  "prominence": "minor",
  "pass_threshold": 0.85,
  "preconditions": [
    { "source": "scene.account-discovery", "outcome": "account-creation-intent" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "registration-submitted",
      "description": "character has submitted a valid email address and password; an unverified account exists in the system",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.registration/o1",
      "outcome": "**`registration-submitted` outcome recorded** — an unverified account exists for the character's email."
    },
    {
      "id": "scene.registration/o2",
      "outcome": "**The form required only email and password** — job title, current employer, and career goals are not asked here."
    },
    {
      "id": "scene.registration/o3",
      "outcome": "**The system communicated that a verification email was sent** — the handoff to the next step must be explicit."
    }
  ],
  "connections": {
    "follows_from": ["scene.account-discovery"],
    "leads_to": ["scene.email-verification"],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "measuring",
    "expectation": "She expects the form to be short — she is giving the minimum required to proceed; she has not yet decided to invest more than an email address",
    "fear": "That the registration form is actually a profile form in disguise — that 'create account' means 'tell us everything about yourself before we let you in'"
  },
  "character_state_after": {
    "emotional": "hopeful",
    "shift": "The form was short. She gave her email and a password. Nothing else was required. The product respected her willingness to start before committing — a small act of product integrity that she will notice even if she cannot name it"
  }
}
```

# Scene: Registration

{{primary_character.name}} completes the minimum required fields to create a Career Compass account: email address and password. This scene is a friction measurement. The shorter it is, the more likely she completes it.

## Setup

{{primary_character.name}} has arrived at the registration form following `scene.account-discovery`. Her precondition: `{{preconditions.0.source}}` produced `{{preconditions.0.outcome}}`.

She is not prepared to fill out a profile. She did not agree to onboard — she agreed to register. If the registration form asks for career history, she will leave.

## The Interaction

The form presents two required fields: email address and password. {{primary_character.name}} enters both and clicks "Create account." The system records `registration-submitted` and routes her to `scene.email-verification`.

## Expected Outcomes

- **`registration-submitted` outcome recorded** — an unverified account exists for the character's email. `severity: blocking`
- **The form required only email and password** — job title, current employer, and career goals are not asked here. `severity: blocking`
- **The system communicated that a verification email was sent** — the handoff to the next step must be explicit. `severity: blocking`

## When It Goes Wrong

**The registration form is a profile form.** Required fields include current employer or years of experience. {{primary_character.name}} expected a door. She found a lobby. She leaves.

**Password requirements are excessive without explanation.** The system rejects her first attempts without showing the rules. Each rejection cycle costs patience she arrived with limited reserves of.
