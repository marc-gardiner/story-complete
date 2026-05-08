---
id: rule.response-latency
version: "1.0"
category: performance
status: draft
owned_by: platform-team

assertion: >
  p95 response time for object.job-matching is less than 2000ms
  under a load of 100 concurrent users. p99 must not exceed 5000ms.

applies_to:
  - object.job-matching
  - object.skills-gap-analysis

review_frequency: every-release

escalation_threshold: >
  If p95 exceeds 5000ms, escalate to architecture review.
  If p99 exceeds 10000ms, the mitigation below must activate.

mitigation: >
  Cache the most recent match results per user profile hash.
  Return cached results with a staleness indicator while fresh matching
  runs asynchronously. Acceptable staleness: 24 hours.
---

# Rule: Response Latency

## The World Physics

In this story-world, the system responds to job matching requests within two seconds for ninety-five percent of users. This is not a product feature — it is a law of physics. Every scene that takes place at `location.job-results-page` is governed by this rule whether it references it explicitly or not. The rule exists in the world; scenes happen inside the world.

When this rule holds, it is invisible. Characters arrive at results and results are there. The latency is not part of the story — it is the silence between "submitted" and "shown," and when the silence is short enough, characters do not notice it.

When this rule breaks, it becomes the scene. A character waiting four seconds for results is living a different story than the one described in `scene.first-match-encounter`. That story — the slow-results story — needs its own scene coverage, its own expected outcomes, and its own adversarial analysis. It cannot be inlined into the happy-path scene without invalidating the happy-path scene's setup, which assumes the character arrives at results without having had time to form doubts.

## Why Two Seconds

The 2000ms threshold is grounded in research showing user engagement drops significantly beyond two seconds for search-like interactions. For Career Compass specifically, the character arrives at results having already invested effort — they completed onboarding, they submitted a profile, they waited. They are in an evaluative posture. Every additional second of waiting converts anxiety about the quality of results into skepticism about whether the system is working at all.

Two seconds is the threshold between "the system is working" and "something might be wrong." Past two seconds, the character is no longer waiting for results — they are deciding whether to wait longer or leave.

For the sparse-profile variant of this location, the same rule applies. A sparse-profile search is not a reason for slower results. The system has less data to process; the latency should be the same or shorter.

## When the Rule Breaks

If p95 exceeds 5000ms, the system is no longer performing the scenes described in this constellation's results-page scenes. A different, unnamed scene is occurring. That scene should be authored and the gap between the spec and reality should be documented explicitly.

When the rule cannot be satisfied in production, the mitigation activates: cached results from the character's most recent search are returned with a clear staleness indicator ("These results are from your last search — updated results are loading"), and fresh matching runs asynchronously. When fresh results are ready, the page updates.

This is honest. The character sees results and knows they may not reflect the most current matching. This is preferable to making the character wait. A character who receives a clear, honest degraded experience trusts the system more than a character who waits indefinitely for a result that may not be better than what cache would have provided.

## Measurement

Evaluated before every production release against a synthetic load of 100 concurrent users running representative search profiles. Evaluation is a blocking gate — a release that fails this rule is held until the threshold is met or the mitigation is explicitly activated and documented in the release notes.

The 100 concurrent user load target is v1 scope. Higher load targets will be governed by a future `rule.scalability` node, which will be authored when load modeling for v2 is complete.
