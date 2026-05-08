---
id: object.job-matching
version: "1.0"
status: draft
owned_by: product-team

depends_on:
  - object.onboarding

connections:
  scenes:
    - scene.first-match-encounter
    - scene.sparse-profile-first-match
  rules:
    - rule.response-latency
    - rule.data-privacy
  depends_on:
    - object.onboarding
---

# Object: Job Matching

## What This Does

Job matching takes a user profile and returns a ranked list of job opportunities, ordered by a normalized relevance signal. Every result carries a per-item signal. The ranking is the product — the list is not alphabetical, not reverse-chronological, not arbitrary. The highest-signal match is always first. The signal is normalized and comparative: it is meaningful relative to other results in the same list, not as an absolute number.

One capability. One output contract. Ranked results with signals.

## What It Does Not Do

Job matching does not explain why a job was matched. Explanation is `object.match-explanation`. Showing an explanation panel is a different object, owned by a different team, exercised in different scenes. Job matching returns the ranked list; explanation unpacks any item in that list on request.

Job matching does not identify skills gaps. That is `object.skills-gap-analysis`. Knowing that a character is a 72% match does not imply knowing what the remaining 28% represents or how to close it.

Job matching does not collect or refine the user profile. That is `object.onboarding`. A profile must exist before matching runs. What happens when a character attempts to access job matching without a profile is handled by `object.onboarding`'s redirect behavior, not by this object.

These boundaries are not arbitrary. They exist because explanation, gap analysis, and profile collection have different acceptance criteria, different failure modes, and different rates of change. Coupling them into one object would mean every scene exercising matching also tests explanation, and a change to the explanation algorithm would require regression across all matching scenes.

## What It Depends On

Job matching requires a profile with at least minimum-viable matching data. That profile is produced and stored by `object.onboarding`. If onboarding is incomplete — if the profile contains insufficient data for any matching to occur — job matching cannot produce results. The minimum data threshold is defined in `object.onboarding`'s specification, not here.

For profiles that are sparse but above the minimum threshold, job matching must return results with an honest lower-confidence signal and a path toward profile improvement. What "sparse" means for signal purposes is defined in `scene.sparse-profile-first-match`.

## Open Questions

- What is the data source for job opportunities in v1? External API, curated dataset, or both? The answer changes the staleness characteristics and the fallback behavior when the source is unavailable.
- Is real-time matching required, or is batch-precomputed matching acceptable? Batch is significantly faster at runtime; real-time reflects the most current profile data.
- What is the maximum acceptable staleness for job data? `rule.response-latency`'s mitigation assumes 24-hour staleness is acceptable — this needs product validation.

## Connections

```yaml
scenes:
  - scene.first-match-encounter
  - scene.sparse-profile-first-match
rules:
  - rule.response-latency
  - rule.data-privacy
depends_on:
  - object.onboarding
```
