```json
{
  "id": "rule.severity-classification",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "category": "reliability",
  "assertion": "Every issue must have a severity label (Critical, High, Medium, or Low) assigned before investigation work begins.",
  "applies_to": ["object.issue-classifier"],
  "review_frequency": "every-sprint",
  "owned_by": "issue-triage",
  "mitigation": "If classification is blocked by insufficient information, set status to Needs Info and defer investigation until the reporter responds. Do not begin investigation on an unlabelled issue.",
  "actant_roles": {
    "story.issue-triage-journey": "Helper",
    "story.cannot-reproduce-journey": "Helper"
  }
}
```

# Rule: Severity Classification

This rule is the gate between intake and investigation. No issue in this universe progresses to reproduction or fix work without a severity label. The label sets the SLA clock, determines escalation requirements, and communicates urgency to the reporter. An investigation that begins without a severity label has no committed response window, no escalation criteria, and no basis for prioritisation against concurrent work.

**Why this rule exists.** Without a severity classification gate, support work has no agreed-upon urgency ordering. An engineer who skips classification and begins investigation immediately may be working a cosmetic issue while a Critical data-loss report waits in the queue unnoticed. The classification step forces a moment of explicit urgency assessment before resources are committed.

**How it is enforced.** The issue tracker does not permit status transitions from New or In Progress to any investigation status without a severity field set. If the report lacks sufficient information to classify, the engineer sets Needs Info — which is a valid classification state, distinct from an unclassified state. Needs Info does not start the SLA clock. Unclassified has no legal state in this universe.

**When it is reviewed.** Every sprint, after the support rotation closes out its triage queue. The review checks whether any issues were investigated before classification and whether the classification rubric criteria produced consistent results across engineers. If two engineers would classify the same report differently, the rubric needs clarification.
