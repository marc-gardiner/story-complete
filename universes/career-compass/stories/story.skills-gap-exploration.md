```json
{
  "id": "story.skills-gap-exploration",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "story_type": "core-journey",
  "character": "character.returning-student",
  "tags": ["career-compass", "v1"],
  "scenes": [
    "scene.match-explanation-review",
    "scene.profile-improvement-prompt"
  ],
  "entry_conditions": [
    { "source": "scene.first-match-encounter", "condition": "character has seen at least one match result" },
    { "condition": "character.search_count >= 1" }
  ],
  "world_effects": [
    "character understands which profile elements drove her top match ranking",
    "character has identified at least one specific skills gap between her profile and her target match",
    "character has decided whether to act on the gap"
  ],
  "decision_log": "follows_from story.job-search-journey: skills gap exploration analyses a specific match result — both scenes require an existing result the character cares about. The explanation and gap prompt derive their credibility from the same ranked result; neither has meaning without one. State dependency.",
  "connections": {
    "follows_from": ["story.job-search-journey"],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    {
      "scene": "scene.match-explanation-review",
      "beat": "She reads why the system ranked a role as relevant — and finds that the explanation names specific evidence from her profile rather than a generic 'your background fits this role'; that specificity is what she came for, and receiving it shifts her from evaluating the product to using it"
    },
    {
      "scene": "scene.profile-improvement-prompt",
      "beat": "The system shows her what adding more information would do to her results — not as coercion but as honest data; she now has a decision to make rather than a question to ask"
    }
  ]
}
```

# Story: Skills Gap Exploration

{{character.name}} reviews the explanation for her top match result, identifies the specific profile elements driving the ranking, and receives a prompt identifying what additional information would improve her precision. This story is the product's answer to her core question: not just "what matched" but "why."

## The Journey

This story begins where `story.job-search-journey` leaves off: {{character.name}} has seen her first match results and has at least one result she considers promising. Now she wants to understand why it ranked where it did — and what the difference is between a 78% match and a 41% match.

In `scene.match-explanation-review`, `object.match-explanation` produces a named attribution list: the profile elements that contributed to this match, ranked by their contribution weight, in language she can interpret. The explanation is specific — it names her clinical records experience and her data analytics certificate as the signal elements — not generic.

In `scene.profile-improvement-prompt`, the system surfaces what additional data would improve her match precision. This prompt arrives in the context of a result she already cares about; it is not a cold ask but a specific offer. "Adding your target salary range would improve the ranking relevance for this role type" is actionable in a way "complete your profile" is not.

## How We Know It Worked

1. **The explanation named specific profile elements** — not "your background is relevant" but "your clinical records experience and data analytics certificate drove this ranking." `severity: blocking`
2. **The explanation was interpretable without jargon** — {{character.name}}'s `{{character.context.technical_comfort}}` technical comfort means the explanation must be readable by a non-technical user. `severity: blocking`
3. **The improvement prompt named specific missing fields** — generic "complete your profile" messaging does not satisfy this criterion. `severity: blocking`
4. **The character left with a concrete understanding of the gap** — she knows what she is missing and what adding it would do. `severity: warning`

## Where It Can Go Wrong

**The explanation is generic.** "Your healthcare background is relevant to this healthcare data role" is not an explanation — it is a restatement of the match. An explanation that does not name specific profile fields or skills has failed the INVEST V criterion for this story.

**The improvement prompt arrives before the explanation.** Asking for more data before delivering the current analysis inverts the value exchange. The character came to understand, not to fill out forms.

## Connections

- Follows from: `{{connections.follows_from.0}}` — requires a prior job search run and at least one match viewed
