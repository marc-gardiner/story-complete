```json
{
  "id": "scene.registration-abandoned",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.profile-setup",
  "object": "object.onboarding",
  "scene_type": "resolution",
  "coverage_role": "adversarial",
  "prominence": "moderate",
  "pass_threshold": 0.80,
  "preconditions": [
    { "source": "scene.account-discovery", "outcome": "account-creation-intent" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "registration-abandoned",
      "description": "character has exited the registration flow without completing it; no account was created; the product must be re-evaluated from discovery if she returns",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "follows_from": ["scene.account-discovery"],
    "leads_to": [],
    "contrasts_with": ["scene.registration"],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "frustrated",
    "expectation": "The registration form will be short and the friction will be proportional to the commitment being asked",
    "fear": "That the form will require more than she is willing to give before she knows whether the product is worth the investment"
  },
  "character_state_after": {
    "emotional": "resigned",
    "shift": "She encountered friction she was not willing to accept at this stage of trust — too many required fields, a password she could not create, or a page that failed to load; she left without an account, carrying the familiar experience of a product that prioritised data collection over her time"
  }
}
```

# Scene: Registration Abandoned

{{primary_character.name}} abandons the registration flow before completing it. This scene is the adversarial contrast to `scene.registration` — the same entry point, the same decision already made, a different outcome produced by friction the product failed to manage.

## Setup

{{primary_character.name}} has passed `scene.account-discovery` — she decided to try the product. She arrived at the registration form prepared to give her email and a password. Something in the registration flow broke that preparation.

## The Interaction

One of three failure conditions occurs:

**The form asked for too much.** Required fields beyond email and password — current employer, job title, years of experience — appeared before she had given the product any evidence it deserved them. She closed the tab.

**Password requirements defeated her.** Multiple rejections, unexplained rules, or a CAPTCHA that failed repeatedly consumed the patience she arrived with. She closed the tab.

**The form failed technically.** A server error, a blank page on submission, or a verification email that never arrived ended the session. She did not return.

## Expected Outcomes (adversarial verification)

- **No account was created** — the character did not complete registration; the system must not have a partial account in an undefined state. `severity: blocking`
- **The system did not retain form data after abandonment** — if she returns, she starts fresh; the half-completed form should not persist in a way that creates confusion. `severity: warning`

## When It Goes Right (recovery path)

The product surfaces a low-friction re-entry option when she visits again — an email capture on the landing page, or a simplified registration that starts from an email address only. Recovery from abandonment requires that the product not treat her return visit as a first-time visit.
