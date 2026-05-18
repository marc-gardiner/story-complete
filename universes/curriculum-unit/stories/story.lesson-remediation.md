```json
{
  "id": "story.lesson-remediation",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "character": "character.novice-learner",
  "story_type": "recovery",
  "owned_by": "curriculum-unit",
  "entry_conditions": [
    { "source": "scene.foundations-mastery-failure", "outcome": "mastery-failed" }
  ],
  "scenes": [
    "scene.remediation-cycle",
    "scene.remediation-reassessment"
  ],
  "world_effects": [
    "character has completed at least one remediation cycle",
    "character holds a new mastery verdict — either remediation-mastery-demonstrated (unlocks Lesson 2) or remediation-mastery-failed (automated path exhausted)"
  ],
  "emotional_arc": [
    {
      "scene": "scene.remediation-cycle",
      "beat": "re-engagement — disappointment met by a different framing; the concept approached from an angle that clicks where the first did not"
    },
    {
      "scene": "scene.remediation-reassessment",
      "beat": "second verdict — the re-attempt lands on a revised understanding; passing turns the failure into a detour rather than a dead end"
    }
  ],
  "tags": ["curriculum-unit"],
  "connections": {
    "follows_from": ["story.data-foundations-lesson"],
    "leads_to": ["story.data-interpretation-lesson"]
  }
}
```

# Story: Lesson Remediation

## The Journey

The learner failed the Lesson 1 mastery check. The curriculum does not leave them there. A remediation module opens immediately — not a replay of the original lesson but a different approach to the same concept. After completing the remediation cycle, the mastery check re-attempt becomes available. The learner sits the check again with a revised understanding. A passing verdict unlocks Lesson 2. A second failing verdict exhausts the standard remediation path.

This story is the NSM encoding of `rule.remediation-required`: the system enforces a return to the material before another attempt is permitted. An immediate re-attempt is not available. The gate is not punitive — it is a learning design constraint: guessing again without re-engaging produces no new understanding.

## How We Know It Worked

- The remediation module presents the concept through a different framing than the original lesson — not a replay
- The mastery check re-attempt is unavailable until the remediation module is confirmed complete
- A passing re-attempt verdict unlocks Lesson 2 on the same terms as a first-attempt pass
- The learner is not penalised for requiring remediation — the progress record reflects completion, not the number of attempts

## Where It Can Go Wrong

**The remediation module is identical to the original lesson.** The learner completes it again without gaining any new understanding and fails the re-attempt. The remediation cycle has consumed a slot without producing learning.

**The learner exhausts the remediation path.** Two failed mastery checks and one remediation cycle later, the system has no further automated path to offer. The learner needs human intervention — a facilitator, a tutor, or a fundamentally different learning modality. This is not a system failure. It is the boundary of what an automated curriculum can do.

## Connections

- Follows from: `story.data-foundations-lesson`
- Leads to: `story.data-interpretation-lesson` (if re-attempt passes)
