```json
{
  "id": "scene.match-explanation-review",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "scene_type": "threshold",
  "coverage_role": "happy-path",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.match-explanation-panel",
  "object": "object.match-explanation",
  "pass_threshold": 0.85,
  "prominence": "major",
  "tags": ["career-compass", "v1", "happy-path"],
  "preconditions": [
    { "source": "scene.first-match-encounter", "condition": "character has seen at least one match result" },
    { "condition": "character.search_count >= 1" },
    { "condition": "character has selected a result to open" }
  ],
  "world_change": [
    {
      "id": "explanation-reviewed",
      "description": "character has read the match explanation and can interpret the relevance signal with specific evidence from their profile",
      "outcome_type": "explanation"
    },
    {
      "id": "trust-conditional",
      "description": "character's trust level has advanced to conditional — the explanation provided named specifics that validate the signal",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.match-explanation-review/o1",
      "outcome": "**The explanation names at least two specific profile elements and articulates their relevance to this job** — not \"your healthcare background\" but the skill within that background; not \"your certificate\" but the skill within that certificate."
    },
    {
      "id": "scene.match-explanation-review/o2",
      "outcome": "**The attribution ranking reflects the role's requirements, not the character's tenure** — a role that values SQL should rank the certificate contribution correctly relative to twelve years of clinical experience; the explanation should not mechanically favour time-in-role."
    },
    {
      "id": "scene.match-explanation-review/o3",
      "outcome": "**{{character.name}} leaves with a calibrated understanding of what the relevance signal means** — she can now interpret \"Strong match\" relative to \"Good match\" because she knows what drove the strong signal; she can use this to evaluate other results without opening each one."
    },
    {
      "id": "scene.match-explanation-review/o4",
      "outcome": "**The explanation is readable without technical vocabulary** — {{character.name}} has moderate technical comfort; the explanation should not require her to interpret statistical language."
    },
    {
      "id": "scene.match-explanation-review/o5",
      "outcome": "**The explanation loaded within the latency bound implied by the session** — she already waited for results; a second wait for the explanation converts patience into anxiety."
    },
    {
      "id": "scene.match-explanation-review/o6",
      "outcome": "**The panel has a clear path back to results without disrupting the results list** — she returns to where she was, with the result card in context."
    }
  ],
  "connections": {
    "follows_from": ["scene.first-match-encounter"],
    "leads_to": ["scene.saving-a-result"],
    "contrasts_with": ["scene.generic-explanation"],
    "rules_in_effect": ["rule.data-privacy"]
  },
  "character_state": {
    "emotional": "curious",
    "expectation": "She expects the explanation to be generic — plausible-sounding language that tells her nothing she could not have guessed from the job title",
    "fear": "That the 'Strong match' signal was generated, not reasoned — that if she looks closely enough she will see the system is performing understanding rather than demonstrating it"
  },
  "character_state_after": {
    "emotional": "fulfilled",
    "shift": "The system named the same thing she would have named — patient record accuracy, not dental hygiene in general — and that alignment is the proof she needed; she now knows the signal can be trusted, not just used"
  }
}
```

# Scene: The Match Explanation Review

{{character.name}} has seen the ranked results. She did not close the page. She opened one. This scene covers what happens inside that decision — whether the explanation she finds is enough to move her from "this looks relevant" to "I understand why this is relevant and I trust the signal."

This is the scene where Career Compass proves it did something more than keyword matching.

## Setup

{{character.name}} is at `location.job-results-page`. The top result — a Healthcare Data Analyst role — has a relevance signal of "Strong match" with a brief attribution note. She read the attribution note on the card. It referenced her healthcare background and her analytics certificate. She wants more. She wants to know if "Strong match" reflects the system actually understanding her or the system generating plausible-sounding text.

She opens the explanation panel. The system enters `location.match-explanation-panel`. She is now looking at `object.match-explanation` for this specific result.

Her state entering this scene: `{{preconditions.0.condition}}` via `{{preconditions.0.source}}`, `{{preconditions.1.condition}}`. She has not yet saved anything (`{{preconditions.2.condition}}` — there is a specific result in front of her now).

She is a careful reader. She will read the full explanation before forming an opinion. She is looking for specificity: does the system know which of her twelve years of dental hygiene experience mattered for this job, or is it referencing "dental hygiene" as a category?

## The Interaction

The explanation panel opens. {{character.name}} reads it.

The explanation has two ranked attribution elements. The first: her experience with clinical patient records is cited as directly relevant to the Health Data Analyst role's requirement for data quality management in a clinical context. The system named the skill — patient record accuracy — not the job title. {{character.name}} recognises this. She knows that her work with clinical records is the part of dental hygiene that translates. The system found the same thing.

The second attribution: her data analytics certificate with coursework in SQL is cited as relevant to the role's data query requirements. The system noted her declared target field matches this role's domain. It did not rank her certificate as more important than her experience — it ranked them in proportion to the role's requirements.

She reads both. She pauses. She was prepared to find generic text. She found something specific. The explanation did not tell her anything she did not know about herself — but it told her something she did not know about how the system saw her, and those two things mapping to each other is the proof she came here for.

She closes the panel and returns to `location.job-results-page`.

## Expected Outcomes

- **The explanation names at least two specific profile elements and articulates their relevance to this job** — not "your healthcare background" but the skill within that background; not "your certificate" but the skill within that certificate. `severity: blocking`
- **The attribution ranking reflects the role's requirements, not the character's tenure** — a role that values SQL should rank the certificate contribution correctly relative to twelve years of clinical experience; the explanation should not mechanically favour time-in-role. `severity: blocking`
- **{{character.name}} leaves with a calibrated understanding of what the relevance signal means** — she can now interpret "Strong match" relative to "Good match" because she knows what drove the strong signal; she can use this to evaluate other results without opening each one. `severity: blocking`
- **The explanation is readable without technical vocabulary** — {{character.name}} has moderate technical comfort; the explanation should not require her to interpret statistical language. `severity: blocking`
- **The explanation loaded within the latency bound implied by the session** — she already waited for results; a second wait for the explanation converts patience into anxiety. `severity: warning`
- **The panel has a clear path back to results without disrupting the results list** — she returns to where she was, with the result card in context. `severity: warning`

## When It Goes Wrong

**The explanation is generic.** "Your background in healthcare matches the healthcare focus of this role." {{character.name}} reads this and learns nothing she did not know from the card's attribution note. She closes the panel less confident than when she opened it — because a generic explanation implies the system generated text, not insight. She does not open another explanation in this session.

**The explanation over-attributes the certificate.** The top attribution is the data analytics certificate. {{character.name}}'s twelve years of clinical experience is mentioned second, briefly. The system has weighted recent, credential-adjacent data over deep applied experience — a ranking that reflects what is easy to parse, not what is most relevant. {{character.name}} notices. A system that can't see what she brings from her prior career has not solved her problem.

**The explanation cites a detail {{character.name}} did not enter.** The system attributes her match to a skill she did not list in her profile. This is a trust-breaking moment — the explanation is either hallucinated or referencing data she did not consent to share. Either way, it is a failure of `rule.data-privacy` or a failure of explanation accuracy.

**The panel fails to load.** A spinner where the explanation should be. {{character.name}} opened the result because the signal was promising. She is now waiting for the explanation the system promised. If it does not load, she returns to results having learned nothing — and less willing to open another.

**The explanation tells her to apply.** "This is a strong match — apply now." The explanation overreaches. The explanation's job is to explain the ranking, not to make the character's decision. A prompt to apply — especially before she has decided to — is a pressure move that signals the system is optimising for action, not for the character's deliberation. {{character.name}} came here to think. She does not want to be pushed.

## World Change

After this scene:

- {{character.name}} has a calibrated understanding of the relevance signal — "Strong match" now maps to specific profile elements she can verify; this calibration persists across subsequent results
- {{character.name}} has seen the explanation for the top result; the first-explanation variant of `location.match-explanation-panel` is closed — subsequent explanation views are informed by this one
- {{character.name}}'s trust level has advanced: she arrived at Career Compass with skepticism; `scene.first-match-encounter` began converting it; this scene completes the conversion — conditional trust, earned by specificity
- {{character.name}} returns to `location.job-results-page` ready to make a decision about which result to save

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
