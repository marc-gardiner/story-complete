```json
{
  "id": "scene.sparse-profile-first-match",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "scene_type": "standard",
  "coverage_role": "adversarial",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.job-matching",
  "pass_threshold": 0.70,
  "character_gate": "character.profile_completeness < 0.5",
  "preconditions": [
    { "source": "object.onboarding", "outcome": "profile-incomplete" },
    { "condition": "character.profile_entries < 3" },
    { "condition": "character.search_count == 0" }
  ],
  "world_change": [
    {
      "id": "sparse-results-seen",
      "description": "character has seen sparse-profile results with reduced confidence signals; the first-encounter sparse state is consumed",
      "outcome_type": "signal"
    },
    {
      "id": "improvement-path-known",
      "description": "character knows specifically what profile data to add to improve their match quality",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.sparse-profile-first-match/o1",
      "outcome": "**The system returns at least one result** — empty results are a blocking failure regardless of profile sparsity."
    },
    {
      "id": "scene.sparse-profile-first-match/o2",
      "outcome": "**The system does not error, time out, or display an unhandled exception** — sparse input is expected, not an edge case."
    },
    {
      "id": "scene.sparse-profile-first-match/o3",
      "outcome": "**The relevance signals are visibly lower than full-profile results produce** — the system communicates uncertainty honestly; a high-confidence signal on a sparse profile is a worse failure than a low-confidence one."
    },
    {
      "id": "scene.sparse-profile-first-match/o4",
      "outcome": "**The system offers a specific path to improve results** — not \"tell us more about yourself\" but a named, actionable prompt; the improvement path references what specific data is missing."
    },
    {
      "id": "scene.sparse-profile-first-match/o5",
      "outcome": "**The top result is in or adjacent to {{character.name}}'s declared target domain** — even with sparse data, the system must use the target-field declaration."
    },
    {
      "id": "scene.sparse-profile-first-match/o6",
      "outcome": "**No result in the top three is a clearly implausible match** — sparse data degrades quality; it does not justify surfacing irrelevant results."
    }
  ],
  "connections": {
    "contrasts_with": ["scene.first-match-encounter"],
    "rules_in_effect": ["rule.response-latency", "rule.data-privacy"],
    "foreshadows": ["scene.minimal-profile-submission", "scene.profile-improvement-prompt"]
  },
  "character_state": {
    "emotional": "nervous",
    "expectation": "She expects the system to either fail silently or return results that prove she was right to withhold — that sparse input produces noise, not signal",
    "fear": "That the results will be so generic as to be useless, confirming her suspicion that no job platform can actually understand her situation"
  },
  "character_state_after": {
    "emotional": "stunned",
    "shift": "The system was honest about what it did not know — it told her the results were limited and named specifically what would improve them; she did not expect the system to admit its own uncertainty, and that admission has made her consider trusting it further"
  }
}
```

# Scene: Sparse Profile — First Match

This is the sparse-profile variant of `{{connections.contrasts_with.0}}`. The character is the same. The location is the same. The object is the same. The data available to the system is not.

The pass threshold for this scene is `{{self.pass_threshold}}`, lower than the `0.85` threshold for the full-profile scene. This is not a concession — it is honesty. A sparse profile produces less confident matches. A system that claims full-profile confidence on sparse input is misrepresenting its certainty.

This scene is only reachable when `{{self.character_gate}}`.

## Setup

{{character.name}} submitted a minimal profile. She indicated `{{character.context.prior_field}}` as her prior field and selected data analytics as her target. She listed one skill: Excel. She did not list specific roles, dates, or education history — her profile satisfies the condition `{{preconditions.1.condition}}`.

She may have been exploring before committing to the full profile process. She may not have understood why the additional detail mattered. The reason does not matter for this scene — what matters is that the system has minimal data to work with.

She arrives at {{location.name}} with lower expectations than she would bring with a full profile. She knows she did not give the system much. She is testing whether it does anything useful with what she gave it.

## The Interaction

The system has less to work with. It returns results — at least one — but they are less confidently ranked than a full-profile search produces. The relevance signal on the top result reads "Possible match" rather than "Strong match" or "Good match." The lower signal is visible and honest.

Alongside the results, the system shows a brief message: "Your matches will improve as you add more detail to your profile. Adding your work history and education could significantly improve your results." The message is specific about what to add, not generic about needing "more information."

{{character.name}} reads the message. She is not offended — it is honest. She expected this. She looks at the results. The top result is a data entry specialist role. It's not what she's aiming for, but she understands why it appeared: the system knows she wants analytics and has Excel, and data entry is the system's best honest answer with the data it has.

She does not trust these results the way she would trust full-profile results. But she trusts that the system told her honestly what it could do with what she gave it.

The scene succeeds when {{character.name}} leaves with a clear understanding that more profile data would produce better results — and a specific path to provide it.

## Expected Outcomes

- **The system returns at least one result** — empty results are a blocking failure regardless of profile sparsity. `severity: blocking`
- **The system does not error, time out, or display an unhandled exception** — sparse input is expected, not an edge case. `severity: blocking`
- **The relevance signals are visibly lower than full-profile results produce** — the system communicates uncertainty honestly; a high-confidence signal on a sparse profile is a worse failure than a low-confidence one. `severity: blocking`
- **The system offers a specific path to improve results** — not "tell us more about yourself" but a named, actionable prompt; the improvement path references what specific data is missing. `severity: blocking`
- **The top result is in or adjacent to {{character.name}}'s declared target domain** — even with sparse data, the system must use the target-field declaration. `severity: warning`
- **No result in the top three is a clearly implausible match** — sparse data degrades quality; it does not justify surfacing irrelevant results. `severity: warning`

## When It Goes Wrong

**The system returns zero results.** Nothing is an acceptable result for any profile above the minimum threshold. If the data source has no matches for the declared target domain, return the closest available with a clear low-confidence signal.

**The system returns high-confidence signals on sparse data.** "Strong match" on a profile satisfying `{{preconditions.1.condition}}` is false confidence. A character who sees high confidence on sparse input will make decisions based on a certainty the system does not have. This is the worst failure mode of this scene — more harmful than returning low-quality results with honest signals.

**The improvement prompt is generic.** "Tell us more about yourself so we can help you!" is a failure to engage. {{character.name}} needs to know specifically what data would help: "Adding your work history from your {{character.context.work_experience}} in {{character.context.prior_field}} could significantly improve your match accuracy." Generic prompts feel like the system covering for a failure.

**All results are in {{character.name}}'s prior field.** She declared "data analytics" and all results are in {{character.context.prior_field}} clinical roles. The system saw her prior-field declaration and ignored her target-field declaration. This is a matching failure — stated target must influence results even when profile data is sparse.

**The sparse-profile experience is identical to the full-profile experience.** If {{character.name}} cannot tell from the results and signals that the system had less data to work with, the system is not being honest about its confidence. The lower threshold and distinct signal level exist to prevent this.

## World Change

After this scene:

- {{character.name}} has seen the sparse-profile results state and has a reference point for what limited-data results look like
- {{character.name}} knows (if the improvement prompt fired correctly) that more profile data would produce better results
- {{character.name}} may proceed to `scene.profile-improvement-prompt` (foreshadowed) or exit the session
- {{character.name}}'s trust is conditional: she trusts that the system was honest about its uncertainty, but she has not yet seen what it can do with full data
