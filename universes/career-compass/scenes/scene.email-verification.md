```json
{
  "id": "scene.email-verification",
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
    { "source": "scene.registration", "outcome": "registration-submitted" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "identity-verified",
      "description": "character's email address has been confirmed; the account is active and accessible",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.email-verification/o1",
      "outcome": "**`identity-verified` outcome recorded** — the account is active."
    },
    {
      "id": "scene.email-verification/o2",
      "outcome": "**The verification email arrived within the session** — if the email takes longer than 60 seconds, the character's attention has left the product."
    },
    {
      "id": "scene.email-verification/o3",
      "outcome": "**The link routed her back to an active session** — not to a login screen, not to the landing page, not to a \"verification complete\" dead end."
    }
  ],
  "connections": {
    "follows_from": ["scene.registration"],
    "leads_to": ["scene.initial-landing"],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "impatient",
    "expectation": "The email arrives immediately and the link works; the system respects her time",
    "fear": "The verification email does not arrive, the link expires, or she is forced to open a new browser tab and loses the session context"
  },
  "character_state_after": {
    "emotional": "relieved",
    "shift": "The verification worked. It is not a moment of delight — it is a moment of not being failed. She clicked a link and arrived where she needed to be. The system did what it said it would do."
  }
}
```

# Scene: Email Verification

{{primary_character.name}} receives and clicks the verification link in her inbox. This scene is not a feature — it is a gate the product must not let become a barrier.

## Setup

{{primary_character.name}} has completed `scene.registration`. The system has sent a verification email to the address she provided. She is now in a waiting state: the session is open, but she has switched to her email client.

The critical constraint: she must complete this step without opening a new browser session. If she loses the Career Compass tab, the session context may not survive. The product's job is to close this loop as quickly as possible.

## The Interaction

The verification email arrives within the session window. {{primary_character.name}} opens it. The link is prominently displayed. She clicks it. The system confirms her identity, records `identity-verified`, and routes her to `scene.initial-landing`.

## Expected Outcomes

- **`identity-verified` outcome recorded** — the account is active. `severity: blocking`
- **The verification email arrived within the session** — if the email takes longer than 60 seconds, the character's attention has left the product. `severity: blocking`
- **The link routed her back to an active session** — not to a login screen, not to the landing page, not to a "verification complete" dead end. `severity: blocking`

## When It Goes Wrong

**The verification email is delayed.** {{primary_character.name}} opens a new browser tab while waiting. The Career Compass tab becomes background. She does not return within the session window. Churn at the verification step is invisible in analytics and common in practice — a verification email that takes five minutes has an abandonment rate proportional to the urgency of the user's need.

**The link routes to a login screen.** She verified her email; she should not be asked to log in immediately after. A verification loop that requires additional authentication steps breaks the commitment she just made.
