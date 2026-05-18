```json
{
  "id": "rule.remediation-required",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "curriculum-unit",
  "category": "physics",
  "assertion": "A learner who receives a mastery-failed verdict must complete at least one remediation cycle before the mastery check re-attempt becomes available.",
  "applies_to": ["object.mastery-check"],
  "review_frequency": "on-world-change",
  "mitigation": "If a mastery-failed verdict resulted from a submission error (not a genuine attempt), the system must provide a re-attempt path that does not consume a remediation slot.",
  "actant_roles": {
    "story.data-foundations-lesson": "Opponent",
    "story.data-interpretation-lesson": "Opponent",
    "story.lesson-remediation": "Helper"
  },
  "tags": ["curriculum-unit"]
}
```

# Rule: Remediation Required

## What This Rule Is

A learner who fails a mastery check cannot immediately re-attempt it. The system requires at least one remediation cycle — a return to the lesson content from a different angle — before the check becomes available again. The re-attempt button is locked until remediation is confirmed complete.

**Assertion:** A learner who receives a mastery-failed verdict must complete at least one remediation cycle before the mastery check re-attempt becomes available.

**Consequence of violation:** The re-attempt is not rendered. The remediation module link is the only active next step.

## Why This Rule Exists

An immediate re-attempt after failure produces no new learning. The learner who failed on the first attempt has seen the questions; the second attempt will be a guess at the ones they got wrong, not an application of revised understanding. A remediation cycle forces re-engagement with the material — specifically, with the same concept approached from a different angle.

The rule is not punitive. It is a learning design constraint derived from spaced practice theory: re-engagement with material from a new entry point consolidates understanding in a way that re-reading the same content does not. The remediation module is built to exploit this — it introduces the concept through different examples, not the same ones again.

## Actant Roles

- **Helper** in `story.lesson-remediation`: the rule is the reason the remediation path exists at all — it enforces the re-engagement that makes the re-attempt meaningful rather than a random second chance.
