---
id: scene.sparse-profile-first-match
version: "1.0"
character: character.returning-student
location: location.job-results-page
object: object.job-matching
status: draft
owned_by: product-team
pass_threshold: 0.70

preconditions:
  - "character has completed onboarding (object.onboarding outcome: profile-saved)"
  - "character profile has fewer than 3 substantive experience or education entries"
  - "this is the character's first job search on this profile"

character_gate: "character.profile_completeness_score < 0.5"

connections:
  follows_from:
    - scene.minimal-profile-submission
  leads_to:
    - scene.profile-improvement-prompt
  contrasts_with:
    - scene.first-match-encounter
  rules_in_effect:
    - rule.response-latency
    - rule.data-privacy
---

# Scene: Sparse Profile — First Match

This is the adversarial counterpart to `scene.first-match-encounter`. The character is the same. The location is the same. The object is the same. The data available to the system is not.

The pass threshold for this scene is 0.70, lower than the 0.85 threshold for the full-profile scene. This is not a concession — it is honesty. A sparse profile produces less confident matches. A system that claims 0.85 quality on sparse input is misrepresenting its certainty.

## Setup

Maria submitted a minimal profile. She filled in her name, indicated "healthcare" as her prior field, and selected "data analytics" as her target area. She listed one skill: Excel. She did not list specific roles, dates, or education history.

She may have been exploring before committing to the full profile process. She may not have understood why the additional detail mattered. She may have had limited time and intended to return. The reason doesn't matter for this scene — what matters is that the system has one skill, one prior-field declaration, and one target-field declaration to work with.

She arrives at the results page with lower expectations than she'd bring with a full profile. She knows she didn't give the system much. She is testing whether it does anything useful with what she gave it.

## The Interaction

The system has less to work with. It returns results — at least one, and not more than five — but they are less confidently ranked than a full-profile search would produce. The relevance signal on the top result reads "Possible match" rather than "Strong match" or "Good match." The lower signal is visible and honest.

Alongside the results, the system shows a brief message: "Your matches will improve as you add more detail to your profile. Adding your work history and education could significantly improve your results." The message is specific about what to add, not generic about needing "more information."

Maria reads the message. She is not offended — it is honest. She expected this. She looks at the results. There are three cards, spread across a wider relevance range than a full-profile search would produce. The top result is a data entry specialist role. It's not what she's aiming for, but she understands why it appeared: the system knows she wants analytics and has Excel, and data entry is the system's best honest answer with the data it has.

She does not trust these results the way she would trust full-profile results. But she trusts that the system told her honestly what it could do with what she gave it.

The scene succeeds when Maria leaves with a clear understanding that more profile data would produce better results — and a specific path to provide it.

## Expected Outcomes

- **The system returns at least one result** — empty results are a blocking failure regardless of profile sparsity. The system must find something to show. `severity: blocking`
- **The system does not error, time out, or display an unhandled exception** — sparse input is an expected input, not an edge case. `severity: blocking`
- **The relevance signals are visibly lower than full-profile results would produce** — the system communicates uncertainty honestly; a high-confidence signal on a sparse profile is a worse failure than a low-confidence one. `severity: blocking`
- **The system offers a specific path to improve results** — not "tell us more about yourself" but "adding your work history will improve your matches"; the improvement path is actionable, not generic. `severity: blocking`
- **The top result is in or adjacent to the character's declared target domain** — even with sparse data, the system must use the target-field declaration; results entirely in the prior field (healthcare clinical, not healthcare data) fail this outcome. `severity: warning`
- **No result in the top three is a clearly implausible match** — sparse data degrades match quality; it does not justify surfacing irrelevant results. `severity: warning`

## When It Goes Wrong

**The system returns zero results.** Nothing is an acceptable result for any profile above the minimum data threshold. If the data source has no matches for the declared target domain, return the closest available with a clear low-confidence signal. An empty state is a product failure, not an honest response to sparse data.

**The system returns high-confidence signals on sparse data.** "Strong match" on a profile with one skill listed is false confidence. A character who sees a high-confidence signal on sparse input will make decisions — apply, invest time, tell others about the system — based on a certainty the system does not have. This is the worst failure mode of this scene. It is more harmful than returning low-quality results with honest signals.

**The improvement prompt is generic.** "Tell us more about yourself so we can help you!" is a failure to engage. The character knows the system has limited data. They need to know specifically what data would help: "Adding your work history from your career in healthcare and your education details could significantly improve your match accuracy." Generic prompts feel like the system covering for a failure rather than offering a path forward.

**All results are in the character's prior field.** Maria said "data analytics" and all three results are clinical care roles. The system saw "healthcare" in her prior-field declaration and ignored the target-field declaration. This is a matching failure — the stated target must influence results even when profile data is sparse.

**The sparse-profile experience is identical to the full-profile experience.** If a character cannot tell from the results and signals that the system had less data to work with, the system is not being honest about its confidence. The lower threshold and the distinct signal level exist to prevent this: the experience of sparse-profile matching should be visibly, honestly different.

## World Change

After this scene:

- The character has seen the sparse-profile results state and has a reference point for what limited-data results look like
- The character knows (if the improvement prompt fired correctly) that more profile data would produce better results
- The character may proceed to `scene.profile-improvement-prompt` (if the prompt was effective) or exit the session
- The character's trust in the system is conditional: they trust that the system was honest about its uncertainty, but they have not yet seen what the system can do with full data

If the improvement prompt was effective, the world has changed in a way that enables a higher-quality future session. If it was not effective — if Maria did not understand what to add or why — the world has changed only in the negative direction: she has seen results that did not help her and has no clear path to better results.

## Connections

```yaml
follows_from:
  - scene.minimal-profile-submission
leads_to:
  - scene.profile-improvement-prompt
contrasts_with:
  - scene.first-match-encounter
rules_in_effect:
  - rule.response-latency
  - rule.data-privacy
```
