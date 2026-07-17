```json
{
  "id": "scene.profile-improvement-prompt",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "scene_type": "resolution",
  "coverage_role": "happy-path",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.onboarding",
  "pass_threshold": 0.80,
  "prominence": "moderate",
  "tags": ["career-compass", "v1", "adversarial-path"],
  "preconditions": [
    { "source": "scene.sparse-profile-first-match", "condition": "character has seen sparse results" },
    { "condition": "character.profile_entries < 3" },
    { "condition": "character.search_count >= 1" }
  ],
  "world_change": [
    {
      "id": "improvement-path-explained",
      "description": "character has received a specific explanation of which profile fields are missing and what adding them would produce; the system has fulfilled its honest-feedback obligation",
      "outcome_type": "explanation"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.profile-improvement-prompt/o1",
      "outcome": "**The prompt is specific about what data is missing and why it matters** — not \"complete your profile\" but \"adding your work history and education would significantly improve match accuracy for data analytics roles.\""
    },
    {
      "id": "scene.profile-improvement-prompt/o2",
      "outcome": "**The prompt does not appear before the character has seen the results** — the character must first have evidence that the system can produce something useful before being asked to invest more."
    },
    {
      "id": "scene.profile-improvement-prompt/o3",
      "outcome": "**If the character chooses to improve, the profile-setup form is pre-filled with their existing data** — starting from scratch is a punishing ask; the system should preserve what it already has."
    },
    {
      "id": "scene.profile-improvement-prompt/o4",
      "outcome": "**The prompt does not apply pressure** — no countdown, no \"limited offer,\" no language that treats the profile improvement as urgent. The character is deliberating about whether to trust the product with more of her history. Urgency is the wrong register."
    },
    {
      "id": "scene.profile-improvement-prompt/o5",
      "outcome": "**The exit path is clear and unobstructed** — a character who decides not to improve her profile should not encounter friction in leaving. She may return. Make leaving easy."
    }
  ],
  "connections": {
    "follows_from": ["scene.sparse-profile-first-match"],
    "leads_to": [],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "confused",
    "expectation": "She expects the prompt to be generic pressure — 'complete your profile' language that has not earned the ask and treats her as a form to be filled rather than a person making a judgment",
    "fear": "That committing to the full profile is an irreversible investment in a product that may still fail to understand her — that once she gives it everything, she cannot take back what she learns about whether it was worth it"
  },
  "character_state_after": {
    "emotional": "courageous",
    "shift": "Whether she clicks or exits, she has made an informed decision rather than a reactive one — the system gave her specific reasons to reconsider and she has weighed them; the outcome is owned, not coerced"
  }
}
```

# Scene: The Profile Improvement Prompt

{{character.name}} has seen sparse results. The system told her, honestly, that the results would improve with more profile data. This scene covers what happens next: whether she decides to give the system more.

The scene is a decision, not an action. The action — returning to `location.profile-setup` and completing the full profile — is covered in `scene.profile-completion`. This scene is the moment before that decision is made, when the system's prompt either succeeds or fails to persuade.

## Setup

{{character.name}} has been through `{{connections.follows_from.0}}`. She saw results. She saw lower-confidence signals. She saw a prompt telling her that more profile data would improve the results. The prompt named specific things to add: work history, education history, prior role details.

She is still at `location.job-results-page`. She is evaluating the ask.

Her state: `{{preconditions.0.condition}}` via `{{preconditions.0.source}}`, `{{preconditions.1.condition}}`, `{{preconditions.2.condition}}`.

She entered minimal data because she was not ready to invest. Now she has information: the system returned something, not nothing. The signals were lower than she would want. The prompt was specific, not generic. She is running the calculation: is this product worth thirty minutes to fill in properly?

## The Interaction

The improvement prompt is visible on the sparse results page. It is not a modal — it does not interrupt. It is a persistent offer alongside the results. It names what is missing and what adding it is likely to produce.

{{character.name}} reads it. She makes one of two decisions:

**She decides to improve the profile.** She clicks the prompt. She is navigated to `location.profile-setup` with her existing sparse data pre-filled — she does not start from scratch. She enters the full history: the dental hygiene years, the caregiving gap, the certificate. She submits again. The system produces a `profile-saved` outcome. This path continues into `scene.profile-completion`, then `scene.first-match-encounter`. The adversarial path has resolved into the happy path.

**She decides to exit.** The results were not compelling enough, the ask was too large, or the timing was wrong. She closes the session. The system has not lost her permanently — she may return — but it has not converted her in this session.

Both decisions are valid. The scene passes if the prompt was specific and honest enough that the character's decision — whichever it is — was informed.

## Expected Outcomes

- **The prompt is specific about what data is missing and why it matters** — not "complete your profile" but "adding your work history and education would significantly improve match accuracy for data analytics roles." `severity: blocking`
- **The prompt does not appear before the character has seen the results** — the character must first have evidence that the system can produce something useful before being asked to invest more. `severity: blocking`
- **If the character chooses to improve, the profile-setup form is pre-filled with their existing data** — starting from scratch is a punishing ask; the system should preserve what it already has. `severity: blocking`
- **The prompt does not apply pressure** — no countdown, no "limited offer," no language that treats the profile improvement as urgent. The character is deliberating about whether to trust the product with more of her history. Urgency is the wrong register. `severity: warning`
- **The exit path is clear and unobstructed** — a character who decides not to improve her profile should not encounter friction in leaving. She may return. Make leaving easy. `severity: warning`

## When It Goes Wrong

**The prompt is generic.** "Tell us more about yourself to get better results." {{character.name}} has heard this from every product she has used. It tells her nothing about what specifically the system needs or what specifically would improve. She is not persuaded.

**The prompt appears before the results.** Before {{character.name}} has seen what the system can do with sparse data, she is asked to give it more. The ask has no basis yet. She has no evidence it is worth complying. She exits.

**The character is sent back to a blank profile form.** She has to re-enter her declared target, her skill, everything she already entered. The system lost her data. Starting over is more than a UX failure — it is a trust failure. She submitted data; she should not have to submit it again.

**The prompt fires every session.** {{character.name}} returns to the platform in a later session, still with a sparse profile. The prompt appears again, identical to last time. It was not persuasive last time. It is not persuasive now. A system that cannot track that the prompt has already been declined — and that does not adjust its approach — is not paying attention to the character.

## World Change

After this scene, the world changes in one of two directions:

**If the character improves her profile:**
- The story branches to `location.profile-setup`, then continues into `scene.profile-completion` and the happy path
- {{character.name}}'s profile is no longer sparse — the improvement prompt has succeeded
- The world state now matches what it would have been had she submitted a full profile initially

**If the character exits:**
- `character.profile_entries` remains below threshold
- The session ends without conversion
- The world state is unchanged — the character exists in the system with a sparse profile, and the system must handle her return without treating her absence as abandonment

## Connections

- Follows from: `{{connections.follows_from.0}}`
