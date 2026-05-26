```json
{
  "id": "rule.response-latency",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "platform-team",
  "category": "performance",
  "assertion": "p95 response time for object.job-matching < 2000ms under 100 concurrent users. p99 < 5000ms.",
  "applies_to": ["object.job-matching"],
  "review_frequency": "every-release",
  "actant_roles": {
    "story.job-search-journey": "Helper",
    "story.applying-to-a-match": "Helper",
    "story.return-visit-job-search": "Helper",
    "story.sparse-profile-journey": "Helper"
  },
  "thresholds": {
    "p95_target_ms": 2000,
    "p99_target_ms": 5000,
    "p95_escalation_ms": 5000,
    "p99_activation_ms": 10000,
    "load_concurrent_users": 100,
    "cache_staleness_hours": 24
  },
  "mitigation": "Cache results by profile hash. Return cached with staleness indicator while fresh matching runs async. Max staleness: 24h."
}
```

# Rule: Response Latency

## The World Physics

In this story-world, the system responds to job matching requests within `{{self.thresholds.p95_target_ms}}ms` for 95% of users under a load of `{{self.thresholds.load_concurrent_users}}` concurrent users. This is not a product feature — it is a law of physics. Every scene that takes place at `location.job-results-page` is governed by this rule whether it references it explicitly or not.

**The full assertion:** `{{self.assertion}}`

When this rule holds, it is invisible. Characters arrive at results and results are there. When this rule breaks, it becomes the scene. A character waiting beyond `{{self.thresholds.p95_target_ms}}ms` for results is living a different story than the one described in `scene.first-match-encounter` — a story that needs its own scene coverage, its own expected outcomes, and its own adversarial analysis.

## Why {{self.thresholds.p95_target_ms}}ms

The `{{self.thresholds.p95_target_ms}}ms` threshold is grounded in research showing user engagement drops significantly beyond two seconds for search-like interactions. For Career Compass specifically, the character arrives at results having already invested effort. Every additional millisecond past `{{self.thresholds.p95_target_ms}}ms` converts anxiety about the quality of results into skepticism about whether the system is working at all.

`{{self.thresholds.p95_target_ms}}ms` is the threshold between "the system is working" and "something might be wrong."

## When the Rule Breaks

| Threshold | Consequence |
|---|---|
| p95 > `{{self.thresholds.p95_target_ms}}ms` | Rule violated — scenes assuming timely delivery are invalid |
| p95 > `{{self.thresholds.p95_escalation_ms}}ms` | Escalate to architecture review |
| p99 > `{{self.thresholds.p99_activation_ms}}ms` | Mitigation activates |

**Mitigation:** {{self.mitigation}}

The cached experience is honest: the character sees results and knows they may not be current (max staleness: `{{self.thresholds.cache_staleness_hours}}` hours). This is preferable to making the character wait indefinitely.

## Applies To

This rule currently governs `{{self.applies_to.0}}`. When `object.skills-gap-analysis` and other latency-sensitive objects are authored, they should be added to the `applies_to` array and this rule re-evaluated for each.

## Measurement

Evaluated before every production release (`{{self.review_frequency}}`). A release that fails this rule is held until the threshold is met or the mitigation is explicitly activated and documented.

The `{{self.thresholds.load_concurrent_users}}` concurrent user load target is v1 scope. A future `rule.scalability` node will govern higher load targets.
