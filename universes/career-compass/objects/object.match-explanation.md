```json
{
  "id": "object.match-explanation",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["career-compass", "v1"],
  "depends_on": ["object.job-matching"],
  "connections": {
    "scenes": ["scene.match-explanation-review"],
    "rules": ["rule.data-privacy"],
    "depends_on": ["object.job-matching"]
  }
}
```

# Object: Match Explanation

## What This Does

`{{self.id}}` takes a single matched job result — a result already ranked and returned by `{{connections.depends_on.0}}` — and produces a human-readable explanation of why it ranked where it did. The explanation is specific: it names the profile elements that drove the signal (prior experience, declared target field, specific skills), not generic claims about "background relevance."

One job result in. One ranked explanation out. The explanation does not alter the ranking — it articulates it.

The output contract: at least two named attribution elements (profile fields or skills that contributed to the match), ranked by their contribution weight, with plain-language descriptions of why each element was relevant to this specific job. No jargon the character cannot interpret. No attribution so vague it could apply to any result in the list.

## What It Does Not Do

`{{self.id}}` does not produce match rankings. Ranking is `{{connections.depends_on.0}}`. The explanation arrives after the ranking; it cannot modify it. A character who finds the explanation unconvincing cannot use it to re-rank their results — they use it to decide whether to investigate further or move on.

`{{self.id}}` does not identify what the character should improve to get better future matches. That is `object.skills-gap-analysis`. Telling a character they fell short of a job requirement is a different capability than telling them why the system ranked a job as a strong match. These have different tones, different data requirements, and different failure modes.

`{{self.id}}` does not tell the character whether to apply. It explains the system's signal. The character decides what to do with it.

## What It Depends On

`{{self.id}}` requires a ranked result from `{{connections.depends_on.0}}`. It cannot explain a match that has not been produced. It also requires access to the profile data used to produce the match — so that the explanation can reference specific profile fields, not generic category labels.

`rule.data-privacy` governs how profile data is used in explanation generation. The explanation may reference the character's profile content in the explanation text (for the character's benefit), but that content must not be exposed externally as a consequence of generating or displaying the explanation.

## Connections

Scenes that exercise this object:
- `{{connections.scenes.0}}` — the happy-path explanation review; a specific result is opened, the explanation is read, the character calibrates their understanding of the relevance signal
