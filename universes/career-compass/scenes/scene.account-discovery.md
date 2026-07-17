```json
{
  "id": "scene.account-discovery",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.profile-setup",
  "object": "object.onboarding",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.80,
  "preconditions": [
    { "condition": "character has no existing Career Compass account" },
    { "condition": "character.search_count == 0" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "account-creation-intent",
      "description": "character has decided to create an account rather than leave; the commitment threshold has been crossed",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.account-discovery/o1",
      "outcome": "**Character proceeds to registration** — the threshold was crossed; she did not leave."
    },
    {
      "id": "scene.account-discovery/o2",
      "outcome": "**The landing view did not require category self-selection** — a dropdown asking \"What kind of job seeker are you?\" before she has given the product any context would misrepresent the product's matching capability."
    },
    {
      "id": "scene.account-discovery/o3",
      "outcome": "**The product framing was honest about what it does** — \"AI-powered career matching\" is acceptable; overclaiming (\"we guarantee interviews\") is not; the character who is told a system is smarter than it is will distrust it more when it underdelivers."
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": ["scene.registration"],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "skeptical",
    "expectation": "She expects this to be another platform that will confirm she does not fit any category its algorithm recognises",
    "fear": "That the first screen will ask her to categorise herself in a way that erases the complexity she actually brings"
  },
  "character_state_after": {
    "emotional": "hopeful",
    "shift": "Something in the product's framing — the way it describes matching, or the absence of a role-filter dropdown — gave her enough reason to proceed; she has not extended trust, only attention"
  }
}
```

# Scene: Account Discovery

{{primary_character.name}} encounters Career Compass for the first time and decides whether to create an account. This is the threshold that separates a visitor from a user. It is not a commitment to use the product — it is a commitment to find out whether it is worth using.

The scene is an act of cautious hope. {{primary_character.name}} has been filtered out by automated systems before. She has given good-faith data to platforms that returned results that showed they had not used it. She arrives carrying that accumulated experience. The question the product must answer, in its first impression, is: are you designed for someone like me?

## Setup

{{primary_character.name}} has arrived at the Career Compass landing view. She is not logged in. She has `{{preconditions.0.condition}}` and `{{preconditions.1.condition}}`.

She reads whatever the product shows her before asking her to act. This is the product's one-sentence pitch moment: the framing, the description, the example, or the absence of a category dropdown. Everything visible before the first required interaction is this scene's primary variable.

## The Interaction

{{primary_character.name}} reads the product description. She is looking for one thing: evidence that the system understands career complexity, not just job titles and years of experience. The evidence can be explicit (the copy mentions career returners) or implicit (the form does not open with "current job title").

If she finds that evidence — or does not find counter-evidence — she clicks "Create an account."

The `account-creation-intent` outcome is not recorded in any system state. It is a character-state change: she has crossed the threshold from visitor to potential user. The scene closes when she clicks through to `scene.registration`.

## Expected Outcomes

- **Character proceeds to registration** — the threshold was crossed; she did not leave. `severity: blocking`
- **The landing view did not require category self-selection** — a dropdown asking "What kind of job seeker are you?" before she has given the product any context would misrepresent the product's matching capability. `severity: blocking`
- **The product framing was honest about what it does** — "AI-powered career matching" is acceptable; overclaiming ("we guarantee interviews") is not; the character who is told a system is smarter than it is will distrust it more when it underdelivers. `severity: warning`

## When It Goes Wrong

**The landing page asks for her job title.** She is a career changer. Her most recent job title is not the frame through which she wants to be seen. A form that opens with "current job title" has told her the system is built for someone with continuous employment. She leaves.

**The value proposition is too generic.** "Find your dream job" tells her nothing about whether this platform is different from the last five. She needs a signal of specificity — something that suggests the product was designed for someone who does not fit the standard profile. Absence of that signal is not enough to make her leave, but it lowers her investment threshold for the next friction point.

**The product is visually complex.** Her first screen shows dashboard panels, filters, activity feeds, and tabs. She is here to figure out if the product is worth her time. Complexity before value is a disqualifier for a character with `{{primary_character.context.job_search_urgency}}` urgency.
