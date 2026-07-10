```json
{
  "id": "scene.generic-explanation",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.match-explanation-panel",
  "object": "object.match-explanation",
  "scene_type": "resolution",
  "coverage_role": "adversarial",
  "prominence": "moderate",
  "pass_threshold": 0.80,
  "preconditions": [
    { "source": "scene.first-match-encounter", "condition": "character has seen at least one match result" },
    { "condition": "character.search_count >= 1" }
  ],
  "tags": ["career-compass", "v1"],
  "world_change": [
    {
      "id": "explanation-generic",
      "description": "object.match-explanation returned an explanation that did not name specific profile elements; character's trust level has not advanced",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "follows_from": ["scene.first-match-encounter"],
    "leads_to": [],
    "contrasts_with": ["scene.match-explanation-review"],
    "rules_in_effect": ["rule.data-privacy"]
  },
  "character_state": {
    "emotional": "curious",
    "expectation": "The explanation will name specific evidence — her clinical records experience, her certificate — and show her how they map to this role",
    "fear": "The explanation will be a restatement of the job description: 'your healthcare background matches this healthcare role'"
  },
  "character_state_after": {
    "emotional": "skeptical",
    "shift": "The explanation confirmed her fear — it restated the category match rather than the evidence match; she cannot use it to decide whether this role is worth her application energy; she trusts the system less than she did before reading it"
  }
}
```

# Scene: Generic Explanation

{{primary_character.name}} opens the match explanation panel and receives a generic explanation that does not name specific profile elements. This is the adversarial contrast to `scene.match-explanation-review` — the same interaction, the same question asked, a different quality of answer.

## Setup

{{primary_character.name}} has seen her match results and opened the explanation for her top result. She arrived with a specific question: *why did this rank first?* She expects evidence, not category labels.

## The Interaction

`object.match-explanation` returns an explanation. It names the job category and the character's general background category. It does not name specific profile fields. It does not distinguish why this role ranked above the others in the list.

The explanation reads: "Your healthcare background is relevant to this healthcare data analyst role. Your technical skills match the role requirements." Both sentences would be true for any job seeker with a healthcare background applying to any healthcare data role. The explanation is unfalsifiable and therefore uninformative.

## Expected Outcomes (adversarial verification)

- **The character cannot extract specific evidence from the explanation** — a character who reads the explanation and cannot identify which of her profile entries drove the ranking has received a generic explanation. `severity: blocking`
- **The character's trust level has not advanced** — `explanation-generic` is recorded, not `trust-conditional`. `severity: blocking`
- **The system has not poisoned the well beyond recovery** — one generic explanation should not cause the character to abandon the product; the recovery path (running another search, reviewing a different result) must remain open. `severity: warning`
