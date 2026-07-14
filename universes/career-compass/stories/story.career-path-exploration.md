```json
{
  "id": "story.career-path-exploration",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "story_type": "core-journey",
  "character": "character.returning-student",
  "tags": ["career-compass", "v1"],
  "scenes": [
    "scene.match-explanation-review",
    "scene.career-path-discovery"
  ],
  "entry_conditions": [
    { "source": "scene.first-match-encounter", "condition": "character has seen at least one match result" },
    { "condition": "character.search_count >= 1" }
  ],
  "world_effects": [
    "character has reviewed the explanation for her top match result",
    "character has identified at least one adjacent career path she had not previously considered",
    "character has an expanded mental model of her reachable opportunity space"
  ],
  "decision_log": "follows_from story.job-search-journey: career path exploration requires an existing match result to explain and to derive adjacent paths from. The first scene (match-explanation-review) is the credibility foundation for the second — neither scene is reachable without a prior result to examine. State dependency, not sequencing preference.",
  "connections": {
    "follows_from": ["story.job-search-journey"],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    {
      "scene": "scene.match-explanation-review",
      "beat": "She reads why a role ranked as relevant and finds the explanation credible — it named her specific background, not a generic category; that credibility is the precondition for trusting what the product surfaces next"
    },
    {
      "scene": "scene.career-path-discovery",
      "beat": "The product names a role type she had not considered that is reachable from her profile — and names why it is reachable; she leaves with an expanded definition of her opportunity space, which is a more durable outcome than any individual job application"
    }
  ]
}
```

# Story: Career Path Exploration

{{character.name}} reviews the explanation for her top match result and then discovers adjacent career paths derived from the same profile signals. This story models the product's highest-order value for career returners: not just confirming a declared target, but expanding the horizon of what is reachable.

## The Journey

This story begins after `story.job-search-journey`: {{character.name}} has seen her first match results and has viewed at least one promising result.

In `scene.match-explanation-review`, she reads the specific explanation for why her top result ranked where it did. The explanation is the foundation for what comes next: she can only trust adjacent path suggestions if she trusts the underlying signal.

In `scene.career-path-discovery`, `object.match-explanation` surfaces roles adjacent to her declared target that her profile also supports — paths derived from the same profile elements that drove her top match, not generic lateral moves. She discovers at least one role type she had not considered.

## How We Know It Worked

1. **Character reviewed a specific match explanation** — `explanation-reviewed` outcome recorded. `severity: blocking`
2. **Character identified at least one adjacent path she had not considered** — `adjacent-path-identified` recorded. `severity: blocking`
3. **Adjacent paths were derived from her specific profile signals** — not generic lateral moves. `severity: blocking`
4. **Character has an expanded mental model of her opportunity space** — the story's terminal state is a cognitive outcome, not just a click. `severity: warning`

## Where It Can Go Wrong

**Adjacent paths are generic.** She already knew that data analysts become business analysts and that healthcare workers consider health IT. Surfacing known categories is not discovery — it is confirmation of what she did not need confirmed.

**The explanation was not credible enough to trust the adjacent suggestions.** If `scene.match-explanation-review` failed to produce a specific, believable explanation, `scene.career-path-discovery` has no credibility foundation. Adjacent suggestions from a source she does not trust are suggestions she will not act on.

## Connections

- Follows from: `{{connections.follows_from.0}}` — requires a completed job search and at least one match result viewed
