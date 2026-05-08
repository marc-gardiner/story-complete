---
id: scene.first-match-encounter
version: "1.0"
character: character.returning-student
location: location.job-results-page
object: object.job-matching
status: draft
owned_by: product-team
pass_threshold: 0.85

preconditions:
  - "character has completed onboarding (object.onboarding outcome: profile-saved)"
  - "character profile has at least 3 substantive experience or education entries"
  - "this is the character's first job search on this profile"

connections:
  follows_from:
    - scene.profile-completion
  leads_to:
    - scene.match-explanation-review
    - scene.saving-a-result
  contrasts_with:
    - scene.sparse-profile-first-match
  rules_in_effect:
    - rule.response-latency
    - rule.data-privacy
---

# Scene: The First Match Encounter

## Setup

Maria has just completed her profile. She listed twelve years as a dental hygienist, her data analytics certificate, coursework in SQL and Python fundamentals, and declared interest in healthcare data and adjacent analytics roles. She is thorough — three experience entries, two education entries, a stated target domain. The profile is not sparse.

She submitted the profile ten minutes ago and is now looking at her results for the first time.

She does not know what to expect. She is prepared for disappointment — her previous experience with job boards has been discouraging. Her open tabs include a general job board where she's been searching manually, where results have felt generic and the descriptions have felt like they were written for someone who already has the job. She is giving Career Compass one chance to feel different before she forms an opinion.

She is not in exploration mode. She is in evaluation mode. She wants to know whether this system understands her.

## The Interaction

The page loads within the latency bound specified by `rule.response-latency`. A ranked list of job cards appears. The first result is a Healthcare Data Analyst role at a mid-sized hospital system. Its relevance signal reads "Strong match" with a secondary attribution note indicating the signal is driven by her healthcare background and her analytics certification together — not just one or the other.

The second and third results are in adjacent territory: a Clinical Operations Analyst role and a Quality Assurance Data Specialist role. Both show "Good match" signals, lower than the first.

Maria reads the first card slowly. She reads the relevance attribution. It names her hygiene background and her certificate specifically — not generic language about "healthcare experience." She can tell the system used her profile. She does not fully understand what "Strong match" means in absolute terms, but she understands it relative to the cards below it: the first result is more relevant than the second, and the second is more relevant than the third. She can use this.

She opens the first result to read the full explanation. The interaction hands off to `location.match-explanation-panel`. She comes back, reads the second result, and saves it for later.

The scene succeeds when Maria leaves with at least one specific result she believes is worth investigating — not a category, a job — and a sense that the system saw her full profile, not just the most recent entry on it.

## Expected Outcomes

- **The character can identify at least one specific, actionable next step** — a specific job she intends to investigate further, not a career category like "healthcare data roles." `severity: blocking`
- **The relevance signal is meaningful and comparative** — not a raw number without context; interpretable relative to other results in the list; attributed to specific profile elements, not generic categories. `severity: blocking`
- **The response demonstrates awareness of prior experience** — results and signals reflect the character's twelve years of work history. The system does not treat her as an entry-level applicant. The relevance attribution must name something from her past experience, not only her certificate. `severity: blocking`
- **Results are returned in descending relevance order** — the highest-signal match is first; no result with a lower signal appears above a result with a higher signal. `severity: blocking`
- **At least 3 results are returned when the data source supports it** — fewer than 3 is acceptable only when the data source is genuinely limited, not when matching logic is over-restrictive. `severity: warning`
- **No generic career advice is the primary content** — results may include supplementary context ("consider roles in adjacent fields") but must lead with specific opportunities; advice-first output fails this outcome. `severity: warning`

## When It Goes Wrong

**The system sees the most recent experience and ranks it highest.** The top result is a dental hygienist role. The system recognized Maria's longest and most recent work history and matched it to the most similar jobs. Her declared career interest in data analytics was weighted below her employment history. This is signal poisoning — one obviously wrong result near the top of the list poisons confidence in all results. She closes the browser.

*Why this matters: the system must weight declared career interest as heavily as, or more heavily than, prior role tenure when the two are in explicit tension.*

**All relevance signals are identical.** Every card shows "Good match." Maria cannot tell which result to pursue first. The ranking is meaningless without signal differentiation. She reads the first result because it's first, not because it's most relevant, and has no basis for prioritizing her attention.

*Why this matters: a uniform signal is equivalent to no signal. The comparative value of the ranking is the product.*

**The attribution is generic.** The relevance note says "matches your background in healthcare." Maria cannot tell if the system actually read her profile or generated a plausible-sounding justification. Generic attribution ("your background") is less trustworthy than specific attribution ("your 12 years in clinical patient records and your SQL certification").

**The page is slow.** The results take four seconds to appear. Maria submitted her profile carefully and is now waiting. Every second past two is a second in which her anxiety about the quality of the results increases before she has seen a single result. She arrives at the results in a worse emotional state than the scene assumes. See `rule.response-latency`.

**One result in the top five is clearly wrong.** A software engineering role appears between two healthcare data roles. Maria does not have software engineering experience or interest. She reads this result, feels the system does not understand her, and reads the remaining results with skepticism that was not present before.

## World Change

After this scene completes successfully:

- The character now has a match history — at least one search result has been seen
- The character is no longer in the first-time-user state for job matching; the "first encounter" variant of this location is closed
- The character has calibrated to the relevance signal format and will use it as a baseline for interpreting future results
- If the character saved a result: they now have a saved job and the saved-jobs location is accessible
- The character's prior trust level has shifted: they arrived with skepticism, and the scene's success resolves some of that skepticism into conditional trust

## Connections

```yaml
follows_from:
  - scene.profile-completion
leads_to:
  - scene.match-explanation-review
  - scene.saving-a-result
contrasts_with:
  - scene.sparse-profile-first-match
rules_in_effect:
  - rule.response-latency
  - rule.data-privacy
```
