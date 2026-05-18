```json
{
  "id": "rule.reproduction-required",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "category": "reliability",
  "assertion": "An issue may only be closed as Fixed if reproduction was confirmed; issues that cannot be reproduced must be closed as Cannot Reproduce, never as Fixed.",
  "applies_to": ["object.reproduction-environment", "object.resolution-tracker"],
  "review_frequency": "every-sprint",
  "owned_by": "issue-triage",
  "mitigation": "If reproduction is impossible due to environment constraints, document the constraint, request additional information from the reporter, and close as Cannot Reproduce with a clear reopen condition. Do not apply a speculative fix.",
  "actant_roles": {
    "story.issue-triage-journey": "Helper",
    "story.cannot-reproduce-journey": "Opponent"
  }
}
```

# Rule: Reproduction Required

This rule governs the relationship between the reproduction outcome and the closure outcome. It is the core physics of this universe: the closure type must honestly reflect what was found during investigation. A Fixed closure without confirmed reproduction is a false record. A Cannot Reproduce closure when reproduction succeeded is equally false. The rule enforces that the two outcomes are matched.

**Why this rule exists.** Speculative fixes — changes applied without confirmed reproduction — produce false records and may introduce regressions. If a speculative fix is applied and the issue recurs, the next engineer has incorrect information: the tracker says Fixed, the codebase has a change that may or may not relate to the actual failure, and the reproduction baseline is contaminated. The cost of a false Fixed closure compounds over time.

Equally, Cannot Reproduce is not a dismissal — it is an honest statement about what was found. It leaves the door open. The resolution note names exactly what additional information would allow the investigation to proceed. This is better for the reporter and better for the product than a speculative close.

**How it is enforced.** The resolution tracker enforces this structurally: the Fixed resolution type is only available when a `reproduced` outcome is recorded on the issue. If no reproduction is on record, the tracker offers only Cannot Reproduce and Needs Info. The engineer cannot manually override this gate.

**Why it plays Opponent in `story.cannot-reproduce-journey`.** In the cannot-reproduce path, the rule prevents the engineer from applying the resolution they might instinctively prefer (Fixed) and requires them to accept the honest one (Cannot Reproduce). This creates friction — the engineer must choose the outcome they cannot fully control over the outcome that feels more complete. The rule's opposition is the point: it makes the honest close easier to defend than the comfortable shortcut.

**When it is reviewed.** Every sprint, after the support rotation closes out its triage queue. The review checks whether any issues were closed as Fixed without a reproduction record, and whether any Cannot Reproduce closures lack a reopen condition in the resolution note.
