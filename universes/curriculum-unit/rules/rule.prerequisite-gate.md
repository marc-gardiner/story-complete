```json
{
  "id": "rule.prerequisite-gate",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "curriculum-unit",
  "category": "physics",
  "assertion": "A learner must hold a mastery-demonstrated verdict from lesson N before the system exposes lesson N+1.",
  "applies_to": ["object.mastery-check"],
  "review_frequency": "on-world-change",
  "mitigation": "When a learner attempts to access a locked lesson directly, the system redirects to the most recent mastery check result page with the gate constraint visible.",
  "actant_roles": {
    "story.data-foundations-lesson": "Helper",
    "story.data-interpretation-lesson": "Opponent",
    "story.lesson-remediation": "Opponent"
  },
  "tags": ["curriculum-unit"]
}
```

# Rule: Prerequisite Gate

## What This Rule Is

The prerequisite gate is the physics of a serialized curriculum: you cannot understand Lesson 2 without the foundation that Lesson 1 provides. This rule makes that constraint machine-enforceable. It is not a recommendation. It is not a suggestion. A learner who has not demonstrated Lesson 1 mastery cannot access Lesson 2 content, regardless of how they navigate.

**Assertion:** A learner must hold a mastery-demonstrated verdict from lesson N before the system exposes lesson N+1.

**Consequence of violation:** The lesson N+1 content is not rendered. The learner is redirected to their most recent mastery check result with the prerequisite gap made explicit.

## Why This Rule Exists

A curriculum without enforced prerequisites is not a curriculum — it is a collection of content. The order matters because the concepts build. A learner who skips to Lesson 2 without Lesson 1 mastery will encounter vocabulary and framing that assumes knowledge they don't have. They will not understand why they don't understand — the failure will appear to come from the content, not from the missing foundation.

The rule exists to protect the learner from a path that looks available but is actually inaccessible. Skipping prerequisites is not a shortcut; it is an invisible prerequisite violation.

## Actant Roles

- **Helper** in `story.data-foundations-lesson`: the gate protects the learner from premature advancement, ensuring the foundation is solid before the structure is built.
- **Opponent** in `story.data-interpretation-lesson`: the gate is what the learner must satisfy to access this story — it is an obstacle that was earned by completing Lesson 1.
- **Opponent** in `story.lesson-remediation`: the gate is the reason the learner is here at all — they did not clear it and must now remediate to earn the right to re-attempt.
