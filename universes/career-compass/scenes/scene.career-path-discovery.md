```json
{
  "id": "scene.career-path-discovery",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.match-explanation",
  "scene_type": "resolution",
  "coverage_role": "happy-path",
  "prominence": "major",
  "pass_threshold": 0.80,
  "preconditions": [
    { "source": "scene.match-explanation-review", "outcome": "explanation-reviewed" },
    { "condition": "character.search_count >= 1" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "adjacent-path-identified",
      "description": "character has identified at least one adjacent career path she had not previously considered that is reachable from her current profile",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.career-path-discovery/o1",
      "outcome": "**`adjacent-path-identified` recorded** — at least one adjacent path surfaced and reviewed by the character."
    },
    {
      "id": "scene.career-path-discovery/o2",
      "outcome": "**Adjacent paths were derived from her specific profile signals** — not generic \"people with healthcare backgrounds also consider...\" but \"your clinical records experience and data analytics certificate also match healthcare informatics analyst roles.\""
    },
    {
      "id": "scene.career-path-discovery/o3",
      "outcome": "**Adjacent paths were distinct from her declared target** — if all adjacent paths are \"data analyst at a different company,\" the feature has not expanded her opportunity space."
    },
    {
      "id": "scene.career-path-discovery/o4",
      "outcome": "**`rule.data-privacy` enforced** — adjacent path derivation did not transmit profile content externally."
    }
  ],
  "connections": {
    "follows_from": ["scene.match-explanation-review"],
    "leads_to": [],
    "contrasts_with": ["scene.generic-explanation"],
    "rules_in_effect": ["rule.data-privacy"]
  },
  "character_state": {
    "emotional": "curious",
    "expectation": "The product will surface roles adjacent to her declared target — roles she did not know to ask for — that are within reach of her actual profile",
    "fear": "The adjacent paths will be as generic as the target path — a long list of job titles with no signal about why they are adjacent to her specifically"
  },
  "character_state_after": {
    "emotional": "expanded",
    "shift": "She has learned something she did not know before entering: a role type she had not considered that specifically values the combination of her clinical background and her certificate exists, and the product named it and showed her why it fits"
  }
}
```

# Scene: Career Path Discovery

{{primary_character.name}} reviews adjacent career paths surfaced by `object.match-explanation` after reading her top match explanation. This scene tests the product's ability to expand the character's known opportunity space — not just to rank what she asked for, but to surface what she did not know to ask for.

## Setup

{{primary_character.name}} has completed `scene.match-explanation-review`. She has a concrete understanding of why her top result ranked where it did. The product now surfaces related roles that her profile also supports — adjacent paths derived from the same underlying signals that drove her top match.

Her current state: `{{preconditions.0.source}}` produced `{{preconditions.0.outcome}}` and `{{preconditions.1.condition}}`.

## The Interaction

`object.match-explanation` derives adjacent career paths from the profile signals that drove the character's top match. It surfaces at least one role type she did not declare as her target — a role that is reachable from her profile's actual content, not a generic lateral move.

The explanation for each adjacent path follows the same format as the top match explanation: specific profile elements named, ranked by contribution weight.

`rule.data-privacy` governs the operation: the adjacent path derivation runs against the character's internal profile representation. No profile content is transmitted externally.

The `adjacent-path-identified` outcome records that {{primary_character.name}} has discovered at least one adjacent path she considers relevant.

## Expected Outcomes

- **`adjacent-path-identified` recorded** — at least one adjacent path surfaced and reviewed by the character. `severity: blocking`
- **Adjacent paths were derived from her specific profile signals** — not generic "people with healthcare backgrounds also consider..." but "your clinical records experience and data analytics certificate also match healthcare informatics analyst roles." `severity: blocking`
- **Adjacent paths were distinct from her declared target** — if all adjacent paths are "data analyst at a different company," the feature has not expanded her opportunity space. `severity: blocking`
- **`rule.data-privacy` enforced** — adjacent path derivation did not transmit profile content externally. `severity: blocking`

## When It Goes Wrong

**Adjacent paths are generic lateral moves.** "People with your background also consider: data analyst, business analyst, junior analyst." These are not adjacent paths derived from her profile signals — they are adjacent job title buckets. She already knew these existed. The product has not expanded her opportunity space.

**Adjacent paths are unreachable from her current profile.** The product surfaces senior data scientist roles or machine learning engineer roles — roles that require years of experience she does not have and skills she has not declared. Expanding opportunity space with unreachable paths converts discovery into discouragement.
