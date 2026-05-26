```json
{
  "id": "story.job-search-journey",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "story_type": "core-journey",
  "character": "character.returning-student",
  "scenes": [
    "scene.profile-completion",
    "scene.first-match-encounter"
  ],
  "entry_conditions": [
    { "source": "object.onboarding", "condition": "character has an account" },
    { "condition": "character.search_count == 0" }
  ],
  "world_effects": [
    "character has run at least one job search",
    "character has a match history",
    "character has calibrated to the relevance signal format",
    "character may have at least one saved result",
    "character trust level: conditional — established on story success, broken on story failure"
  ],
  "connections": {
    "contrasts_with": ["story.sparse-profile-journey"],
    "foreshadows": [
      "story.account-creation",
      "story.return-visit-job-search",
      "story.applying-to-a-match",
      "story.skills-gap-exploration",
      "story.career-path-exploration",
      "scene.match-explanation-review",
      "scene.saving-a-result"
    ]
  },
  "success_criteria": [
    {
      "criterion": "character completed profile submission and is observable as having done so",
      "measurement": "telemetry",
      "event": "profile.completed"
    },
    {
      "criterion": "character viewed their first match result",
      "measurement": "telemetry",
      "event": "match.first-viewed"
    }
  ],
  "emotional_arc": [
    {
      "scene": "scene.profile-completion",
      "beat": "She decides to give the system her real history — the complicated history, the caregiving gap — not the safe version; this is an act of courage disguised as form-filling, and the system's neutral acceptance of her gap is the first moment this product earns anything from her"
    },
    {
      "scene": "scene.first-match-encounter",
      "beat": "She arrives braced for disappointment and finds instead that the system named what she brought — her clinical records experience, not just 'dental hygiene' — and that recognition is the crack in the skepticism she arrived with; she leaves not convinced, but no longer closed"
    }
  ]
}
```

# Story: The Job Search Journey

## The Journey

{{character.name}} creates her profile, works through onboarding, and runs her first job search. She arrives at the results page for the first time and sees a ranked list of matches with relevance signals. She opens the explanation for the top result and learns why the system ranked it first — not just that it matched, but what specifically in her background drove the match. She saves a result she wants to return to.

This is the core journey. Every other story in the Career Compass universe either precedes this one (`story.account-creation`) or branches from it (`story.return-visit-job-search`, `story.applying-to-a-match`). Getting this story right is the primary success condition for v1.

The entry conditions are: `{{entry_conditions.0.condition}}` (via `{{entry_conditions.0.source}}`) and `{{entry_conditions.1.condition}}`. The story ends when {{character.name}} has at least one saved result and understands, at a general level, why the system showed her what it showed her. She does not need to have applied to anything. She does not need to agree with every result. She needs to trust the system enough to come back.

## How We Know It Worked

The story succeeds when, at its conclusion:

1. **{{character.name}} can name at least one specific job she intends to investigate further** — not a category, a job. The product's job is to move her from "I am exploring" to "I have a next step."

2. **She understands what the relevance signal means** — she may not define it technically, but she can use it. She knows why the first result ranked above the second, and she used that knowledge in deciding what to open.

3. **She felt seen, not processed** — the results and their attributions reflected her specific history — her {{character.context.work_experience}} in {{character.context.prior_field}}, her certificate, her declared target — not a generic template for career changers.

4. **She knows what to do next** — the path from "I have results" to "I take action" is visible to her. Whether that next step is applying, saving, or running a refined search, she is not confused about how to proceed.

## Where It Can Go Wrong

**The story loses {{character.name}} at results.** She completes onboarding carefully and arrives at the results page, but one or two obviously wrong results in the top five cause her to distrust the entire list. She does not save anything. She closes the browser. The system showed her nine good results and one bad one, and the bad one overwrote everything.

**The story stalls at explanation.** {{character.name}} opens the match explanation for the top result. The explanation tells her something she already knew — "this job is in healthcare" — without adding the specificity that would justify the ranking. She reads it, closes it, and is no more confident about whether to apply than she was before opening it. She saves a result out of obligation, not conviction. The story completes technically but fails in outcome — she does not return.

**The story is structurally correct but emotionally hollow.** {{character.name}} gets results, reads signals, opens explanations, saves a job. All the mechanics work. But the copy is generic, the signal attribution says "your background" instead of naming her experience, and the explanation reads like documentation rather than insight. The journey completes but leaves no impression. She does not return because nothing distinguished this from any other job board.

**The trust breaks before results load.** The page takes longer than the threshold in `rule.response-latency` to return results. {{character.name}} submitted a detailed profile and is now waiting. She arrives at the results in an anxious, skeptical state. The results would need to be exceptional to recover trust from that deficit.

## World Effects

On successful completion, the world has changed in the following ways — these become available as preconditions for subsequent stories:

- {{self.world_effects.0}}
- {{self.world_effects.1}}
- {{self.world_effects.2}}
- {{self.world_effects.3}}
- {{self.world_effects.4}}

This story foreshadows `story.skills-gap-exploration` and `story.career-path-exploration` — both require the world state produced here. It also foreshadows `scene.match-explanation-review` and `scene.saving-a-result`, the next two scenes in this journey.
