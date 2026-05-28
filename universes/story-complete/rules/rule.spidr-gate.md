```json
{
  "id": "rule.spidr-gate",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Stories triggering 3 or more SPIDR dimensions (Performance, Interfaces, Data, Rules) across their scenes must be split before merging. Stories triggering exactly 2 dimensions receive a soft-block warning requiring a decision_log justification. Single-dimension stories receive an inform only.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "escalation_threshold": 3,
  "mitigation": "Run 'nsm assess --spidr story.X' for structured split candidates along each triggered dimension. Document the decomposition decision in story.decision_log if splitting is deferred.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: SPIDR Decomposition Gate

## The World Physics

SPIDR (Split, Performance, Interfaces, Data, Rules) answers the question INVEST S raises: not "is this story too large?" but "along which dimensions should it be split?" A story that spans multiple independent complexity dimensions is an integration story masquerading as a unit story. When it fails, the failure cannot be attributed cleanly.

**The full assertion:** `{{self.assertion}}`

## The Dimensions â€” Pass 3 Structural Signals

**P â€” Performance:** A scene references a rule with `escalation_threshold` declared. The performance contract and the functional contract are separate concerns.

**I â€” Interfaces:** The scene's object declares `depends_on`. The story spans an object dependency boundary â€” an implicit integration test.

**D â€” Data:** A scene has more than 3 preconditions. The scene requires convergence of multiple accumulated world states.

**R â€” Rules:** A scene references more than 2 rules in `rules_in_effect`. The scene exercises multiple independent constraints simultaneously.

**S â€” Split (Pass 4 only):** Whether a scene can be extracted as a standalone story. No structural proxy â€” requires prose analysis.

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

