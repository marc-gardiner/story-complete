```json
{
  "id": "rule.spidr-gate",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Stories triggering 3 or more SPIDR dimensions (Paths, Interfaces, Data, Rules) across their scenes must be split before merging. Stories triggering exactly 2 dimensions receive a soft-block warning requiring a decision_log justification. Single-dimension stories receive an inform only.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "escalation_threshold": 3,
  "mitigation": "Run 'nsm assess --spidr story.X' for structured split candidates along each triggered dimension. Document the decomposition decision in story.decision_log if splitting is deferred.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: SPIDR Decomposition Gate

## The World Physics

SPIDR (Mike Cohn's Spike, Paths, Interfaces, Data, Rules) answers the question INVEST S raises: not "is this story too large?" but "along which dimensions should it be split?" A story that spans multiple independent complexity dimensions is an integration story masquerading as a unit story. When it fails, the failure cannot be attributed cleanly.

**The full assertion:** `{{self.assertion}}`

## The Dimensions — Pass 3 Structural Signals

SPIDR is Mike Cohn's split: Spike, Paths, Interfaces, Data, Rules.

**P — Paths:** A scene leads to two or more participating scenes in the same story. The user can go more than one way within the story, and each way is a candidate story of its own. A branch into another story is already split off.

**I — Interfaces:** The scene's object declares `depends_on`. The story spans an object dependency boundary — an implicit integration test.

**D — Data:** A scene has more than 3 preconditions. The scene requires convergence of multiple accumulated world states.

**R — Rules:** A scene references more than 2 rules in `rules_in_effect`, or a rule with `escalation_threshold` declared. Several constraints at once, or a measurable bound, are rules a first story can relax and a later one enforce.

**S — Spike (Pass 4 only):** Whether the team must learn something before it can size the story. No structural signal — it needs prose analysis.

## Severity Thresholds

| Dimensions triggered | Severity | Required action |
|---|---|---|
| 0 | None | Clean |
| 1 | Inform | No action required |
| 2 | Warn (soft block) | Split recommended; override with `decision_log` |
| 3+ | Block (hard block) | Story must be split before merge |

**Escalation threshold:** `{{self.escalation_threshold}}` dimensions triggers a hard block.

## Connections

```json
{
  "rules": [],
  "applies_to": ["object.nsm-validator"]
}
```

