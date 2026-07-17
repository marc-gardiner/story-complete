```json
{
  "id": "scene.first-match-encounter",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.job-matching",
  "scene_type": "resolution",
  "coverage_role": "happy-path",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "object.onboarding",
      "outcome": "profile-saved"
    },
    {
      "condition": "character.profile_entries >= 3"
    },
    {
      "condition": "character.search_count == 0"
    }
  ],
  "character_gate": null,
  "character_state": {
    "emotional": "worried",
    "expectation": "She expects the results to either be irrelevant or to reflect only her dental hygiene history — she has been burned by systems that see her title and not her intent",
    "fear": "That the system will rank her as a dental hygienist looking for dental jobs, that her declared career change will be invisible to it"
  },
  "character_state_after": {
    "emotional": "trusting",
    "shift": "The system named her specific experience, not just her industry — she saw evidence that it read her profile rather than categorised her; skepticism has not dissolved but it has cracked open"
  },
  "world_change": [
    {
      "id": "first-results-seen",
      "description": "character has viewed at least one ranked job match; the first-encounter state for this location is consumed and relevance signal format is established",
      "outcome_type": "signal"
    },
    {
      "id": "relevance-signal-calibrated",
      "description": "character has calibrated to the relevance signal format and can use it as a baseline for interpreting subsequent results",
      "outcome_type": "state-change"
    },
    {
      "id": "match-attribution-understood",
      "description": "character has read the relevance attribution for at least one result and can articulate why the system ranked it; the explanation is specific to her profile, not generic",
      "outcome_type": "explanation"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.first-match-encounter/o1",
      "outcome": "Character can identify at least one specific, actionable next step — a job, not a category",
      "severity": "blocking",
      "telemetry": { "event": "match.first-viewed" }
    },
    {
      "id": "scene.first-match-encounter/o2",
      "outcome": "The relevance signal is meaningful and comparative, attributed to specific profile elements",
      "severity": "blocking",
      "telemetry": { "event": "match.relevance-signal.rendered" }
    },
    {
      "id": "scene.first-match-encounter/o3",
      "outcome": "Results are in descending relevance order",
      "severity": "blocking",
      "telemetry": { "event": "search.first-executed" }
    },
    {
      "id": "scene.first-match-encounter/o4",
      "outcome": "Response reflects character's prior experience; does not treat her as entry-level",
      "severity": "blocking",
      "telemetry": { "event": "match.first-viewed" }
    }
  ],
  "connections": {
    "follows_from": [
      "scene.profile-completion"
    ],
    "contrasts_with": [
      "scene.sparse-profile-first-match"
    ],
    "rules_in_effect": [
      "rule.response-latency",
      "rule.data-privacy"
    ],
    "foreshadows": [
      "scene.match-explanation-review",
      "scene.saving-a-result"
    ]
  }
}
```

# Scene: The First Match Encounter

## Setup

{{character.name}} has just completed her profile. She listed {{character.context.work_experience}} as a {{character.context.prior_field}}, her data analytics certificate, coursework in SQL and Python fundamentals, and declared interest in healthcare data and adjacent analytics roles. The profile is not sparse — she has satisfied `{{preconditions.0.source}}` outcome `{{preconditions.0.outcome}}` and meets the condition `{{preconditions.1.condition}}`.

She is arriving at {{location.name}} for the first time. She has not run a search before (`{{preconditions.2.condition}}`).

She does not know what to expect. She is prepared for disappointment — her previous experience with job boards has been discouraging. Her open tabs include a general job board where results have felt generic and descriptions feel written for someone who already has the job. She is giving Career Compass one chance to feel different before she forms an opinion.

She is not in exploration mode. She is in evaluation mode. She wants to know whether this system understands her.

## The Interaction

The page loads within the latency bound specified by `{{connections.rules_in_effect.0}}`. A ranked list of job cards appears. The first result is a Healthcare Data Analyst role at a mid-sized hospital system. Its relevance signal reads "Strong match" with an attribution note indicating the signal is driven by her healthcare background and her analytics certification together — not just one or the other.

The second and third results show "Good match" signals, lower than the first.

{{character.name}} reads the first card slowly. She reads the relevance attribution. It names her {{character.context.prior_field}} background and her certificate specifically — not generic language about "healthcare experience." She can tell the system used her profile. She does not fully understand what "Strong match" means in absolute terms, but she understands it relative to the cards below it. She can use this.

She opens the first result to read the full explanation. The interaction hands off to `location.match-explanation-panel`. She comes back, reads the second result, and saves it for later.

The scene succeeds when {{character.name}} leaves with at least one specific result she believes is worth investigating — not a category, a job — and a sense that the system saw her full profile, not just the most recent entry on it.

## Expected Outcomes

- **{{character.name}} can identify at least one specific, actionable next step** — a specific job she intends to investigate, not a career category. `severity: blocking`
- **The relevance signal is meaningful and comparative** — not a raw number; interpretable relative to other results; attributed to specific profile elements, not generic categories. `severity: blocking`
- **The response reflects {{character.context.work_experience}} of prior experience** — results and signals must not treat {{character.name}} as an entry-level applicant. The attribution must name something from her past experience, not only her certificate. `severity: blocking`
- **Results are in descending relevance order** — the highest-signal match is first. `severity: blocking`
- **At least 3 results are returned when the data source supports it** — fewer acceptable only when the data source is genuinely limited, not when matching logic is over-restrictive. `severity: warning`
- **No generic career advice is the primary content** — results may include supplementary context but must lead with specific opportunities. `severity: warning`

## When It Goes Wrong

**The system sees {{character.context.prior_field}} and ranks it highest.** The top result is a {{character.context.prior_field}} role. The system recognised her longest and most recent work history and matched it to the most similar jobs. Her declared career interest in data analytics was weighted below her employment history. This is signal poisoning — one obviously wrong result near the top of the list poisons confidence in all results. She closes the browser.

*The system must weight declared career interest as heavily as, or more heavily than, prior role tenure when the two are in explicit tension.*

**All relevance signals are identical.** Every card shows "Good match." {{character.name}} cannot tell which result to pursue first. The ranking is meaningless without signal differentiation. She reads the first result because it's first, not because it's most relevant.

**The attribution is generic.** The relevance note says "matches your background in healthcare." {{character.name}} cannot tell if the system actually read her profile or generated a plausible-sounding justification. Generic attribution ("your background") is less trustworthy than specific attribution ("your {{character.context.work_experience}} in clinical patient records and your SQL certification").

**The page is slow.** Results take longer than the threshold in `{{connections.rules_in_effect.0}}` to appear. {{character.name}} submitted her profile carefully and is now waiting. Every second past that threshold is a second in which her anxiety about the quality of the results increases before she has seen a single one.

**One result in the top five is clearly wrong.** A role she cannot possibly qualify for appears between two healthcare data roles. She reads it, feels the system does not understand her, and reads the remaining results with suspicion that was not present before.

## World Change

After this scene completes successfully:

- {{character.name}} now has a match history — at least one search result has been seen
- {{character.name}} is no longer in the first-time-user state for `{{self.object}}`; the first-encounter variant of `{{self.location}}` is closed
- {{character.name}} has calibrated to the relevance signal format and will use it as a baseline for interpreting future results
- If {{character.name}} saved a result: `location.saved-jobs` is now accessible
- {{character.name}}'s trust level has shifted: she arrived with skepticism, and the scene's success resolves some of that skepticism into conditional trust
