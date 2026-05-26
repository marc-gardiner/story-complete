```json
{
  "id": "object.job-matching",
  "type": "object",
  "version": "1.0",
  "name": "Job Matching",
  "status": "active",
  "owned_by": "product-team",
  "depends_on": ["object.onboarding"],
  "open_questions": [
    "What is the data source for job opportunities in v1? External API, curated dataset, or both?",
    "Is real-time matching required or is batch-precomputed matching acceptable?",
    "What is the maximum acceptable staleness for job data?"
  ],
  "connections": {
    "scenes": ["scene.first-match-encounter", "scene.sparse-profile-first-match"],
    "rules": ["rule.response-latency", "rule.data-privacy"],
    "depends_on": ["object.onboarding"]
  }
}
```

# Object: {{self.name}}

## What This Does

{{self.name}} takes a user profile and returns a ranked list of job opportunities, ordered by a normalised relevance signal. Every result carries a per-item signal. The ranking is the product — the list is not alphabetical, not reverse-chronological, not arbitrary. The highest-signal match is always first. The signal is normalised and comparative: meaningful relative to other results in the same list, not as an absolute number.

One capability. One output contract. Ranked results with signals.

## What It Does Not Do

{{self.name}} does not explain why a job was matched. Explanation is `object.match-explanation`. {{self.name}} does not identify skills gaps. That is `object.skills-gap-analysis`. {{self.name}} does not collect or refine the user profile. That is `{{connections.depends_on.0}}`.

These boundaries are not arbitrary. They exist because explanation, gap analysis, and profile collection have different acceptance criteria, different failure modes, and different rates of change. Coupling them would make every scene that exercises {{self.name}} responsible for testing all of them.

## What It Depends On

{{self.name}} requires a profile to exist. A profile is produced by `{{connections.depends_on.0}}`. If onboarding is incomplete, {{self.name}} has no input. What the system does in that case is specified in `scene.incomplete-profile-attempt`, not here.

For profiles that are sparse but above the minimum matching threshold, {{self.name}} must return results with an honest lower-confidence signal and a path toward profile improvement. What "sparse" means for signal purposes is defined in `{{connections.scenes.1}}`.

## Open Questions

- {{self.open_questions.0}}
- {{self.open_questions.1}}
- {{self.open_questions.2}}
