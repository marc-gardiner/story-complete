```json
{
  "id": "rule.data-privacy",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "platform-team",
  "category": "privacy",
  "assertion": "User profile data is never transmitted to external job data sources. Match signals are computed internally and reference profile IDs. No personally identifiable profile content leaves the platform boundary without explicit user-initiated action.",
  "applies_to": ["object.job-matching", "object.match-explanation", "object.onboarding"],
  "review_frequency": "every-release",
  "actant_roles": {
    "story.job-search-journey": "Helper",
    "story.applying-to-a-match": "Helper",
    "story.career-path-exploration": "Helper",
    "story.return-visit-job-search": "Helper",
    "story.skills-gap-exploration": "Helper",
    "story.sparse-profile-journey": "Helper"
  },
  "thresholds": {
    "data_boundary": "platform",
    "user_initiated_exports_only": true,
    "pii_fields_masked_in_logs": true
  },
  "mitigation": "All matching and explanation operations run against internal profile representations. External job data sources receive only anonymised query parameters (target field, skill keywords). Profile IDs never leave the platform."
}
```

# Rule: Data Privacy

## The World Physics

In this story-world, a character's profile belongs to the character. The system uses it internally — to rank matches, to explain rankings, to suggest improvements — but the data does not cross the platform boundary as a consequence of any of these operations. A character who gives the system her caregiving history has not given that information to the companies in her results list. She has given it to the system to act on her behalf.

**The full assertion:** `{{self.assertion}}`

This rule exists because the characters most likely to be harmed by a privacy violation are the same characters most likely to have disclosed sensitive information during onboarding. A returning professional who disclosed a career gap, a caregiving period, or a non-linear history has taken a calculated risk by trusting the platform. The rule closes the gap between "we use your data to rank results" and "we share your data with results."

## Why This Boundary

Match computation is the system's central value proposition. Explanation is how the system earns trust. Neither requires the external data source to know who is asking. A job listing at a hospital system does not need to know {{character_example}}'s name, employment history, or caregiving gap to be a valid match in the results list.

The boundary is platform. Query parameters sent to external sources are anonymised: target field and skill keywords, not profile content. This constraint also protects the platform commercially — a job seeker who suspects the platform is sharing their history with potential employers will leave before trusting the matching output.

## When the Rule Breaks

| Violation | Consequence |
|---|---|
| Profile content transmitted to external source | Immediate scene failure; adversarial case for `scene.saving-a-result` |
| PII present in platform logs | Privacy incident; rule escalation required |
| User-saving a result implicitly notifies the employer | Blocking failure for `scene.saving-a-result` expected outcomes |
| Explanation content cites employer-visible profile data | Rule violation in `scene.match-explanation-review` |

**Mitigation:** `{{self.mitigation}}`

## Applies To

This rule governs every object that touches profile data:
- `{{self.applies_to.0}}` — ranking uses profile data internally; result signals must not expose raw profile content
- `{{self.applies_to.1}}` — explanations derive from profile data; they must not leak PII to external parties
- `{{self.applies_to.2}}` — onboarding collects profile data; its storage and handling establish the trust contract

## Review

Evaluated before every production release (`{{self.review_frequency}}`). Any change to the data flow between matching, explanation, and external sources triggers an out-of-cycle review regardless of release timing.
