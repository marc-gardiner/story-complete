```json
{
  "id": "scene.initial-landing",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.profile-setup",
  "object": "object.onboarding",
  "scene_type": "resolution",
  "coverage_role": "happy-path",
  "prominence": "major",
  "pass_threshold": 0.90,
  "preconditions": [
    { "source": "scene.email-verification", "outcome": "identity-verified" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "onboarding-entry-confirmed",
      "description": "character has arrived at location.profile-setup with account_created == true and profile_entries == 0; she is ready to begin onboarding",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.initial-landing/o1",
      "outcome": "**Character is at `location.profile-setup`** — the routing is correct; she did not land on a generic home page or an empty dashboard."
    },
    {
      "id": "scene.initial-landing/o2",
      "outcome": "**`onboarding-entry-confirmed` recorded** — the precondition for `scene.profile-completion` is now satisfiable."
    },
    {
      "id": "scene.initial-landing/o3",
      "outcome": "**The interface communicates the next step without requiring exploration** — she should not need to navigate to find where to build her profile."
    }
  ],
  "connections": {
    "follows_from": ["scene.email-verification"],
    "leads_to": ["scene.profile-completion"],
    "contrasts_with": ["scene.registration-abandoned"],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "attentive",
    "expectation": "She expects to land on a generic product home page and spend time figuring out what to do next; she is prepared for that friction",
    "fear": "That the handoff after verification will lose her context and leave her searching for the starting point"
  },
  "character_state_after": {
    "emotional": "focused",
    "shift": "The system routed her directly to profile setup without an intermediate home page — the handoff was clean. This is the first product decision that demonstrated it was designed for what she actually needs to do next."
  }
}
```

# Scene: Initial Landing

After email verification, {{primary_character.name}} is routed directly to `location.profile-setup` — not to a generic home page, not to a dashboard of other users' activity, not to featured content. She arrives exactly where the product needs her to be.

This scene is a product design assertion. The routing decision here — directly to profile setup rather than to a generic home — is the first concrete signal that Career Compass was designed for the user in front of it rather than the abstract average user.

## Setup

{{primary_character.name}} has completed `scene.email-verification`. The system has confirmed her identity. She is now logged in for the first time.

The handoff question: where does the product send a first-time user with `account_created == true` and `profile_entries == 0`?

The correct answer, enforced by this scene: `location.profile-setup`.

## The Interaction

{{primary_character.name}} is routed to `location.profile-setup`. The interface communicates what she needs to do next (build her profile) and why (so the system can find relevant matches for her specifically). The `onboarding-entry-confirmed` outcome is recorded: `account_created == true`, `profile_entries == 0`, character is at `location.profile-setup`.

This scene closes the account-creation loop. `story.account-creation` is complete. The world effects are satisfied: she has a verified account and she is positioned at the start of the onboarding flow.

## Expected Outcomes

- **Character is at `location.profile-setup`** — the routing is correct; she did not land on a generic home page or an empty dashboard. `severity: blocking`
- **`onboarding-entry-confirmed` recorded** — the precondition for `scene.profile-completion` is now satisfiable. `severity: blocking`
- **The interface communicates the next step without requiring exploration** — she should not need to navigate to find where to build her profile. `severity: blocking`

## When It Goes Wrong

**The character lands on a generic home page.** She is routed to a dashboard of trending jobs, featured roles, or other users' activity. None of it is about her. She needs to build her profile to get results. Instead, she is shown results for someone else. She has to navigate to find profile setup. Some users will not find it.

**The interface describes what to do but not why.** She sees "Build your profile." She does not see "Build your profile so we can find matches relevant to your specific background." The absence of framing converts a product-designed moment into a form-filling task. She complies but does not invest.
