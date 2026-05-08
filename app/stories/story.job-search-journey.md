---
id: story.job-search-journey
version: "1.0"
character: character.returning-student
status: draft
owned_by: product-team

scenes:
  - scene.profile-completion
  - scene.first-match-encounter
  - scene.match-explanation-review
  - scene.saving-a-result

entry_conditions:
  - "character has an account (object.onboarding initiated)"
  - "character has not previously run a job search on this account"

world_effects:
  - "character has run at least one job search"
  - "character has a match history"
  - "character has calibrated to the relevance signal format"
  - "character may have at least one saved result"
  - "character's trust in the system is established (conditional on story outcome)"

connections:
  follows_from:
    - story.account-creation
  leads_to:
    - story.return-visit-job-search
    - story.applying-to-a-match
  contrasts_with:
    - story.sparse-profile-journey
  foreshadows:
    - story.skills-gap-exploration
    - story.career-path-exploration
---

# Story: The Job Search Journey

## The Journey

Maria creates her profile, works through onboarding, and runs her first job search. She arrives at the results page for the first time and sees a ranked list of matches with relevance signals. She opens the explanation for the top result and learns why the system ranked it first — not just that it matched, but what specifically in her background drove the match. She saves a result she wants to return to.

This is the core journey. Every other story in the Career Compass constellation either precedes this one (account creation, onboarding) or branches from it (return visits, applying, skills gap exploration). Getting this story right is the primary success condition for v1. If this story fails — if Maria arrives at results and leaves without trust, without direction, without a saved result — the product has failed in its most essential moment.

The journey ends when Maria has at least one saved result and understands, at a general level, why the system showed her what it showed her. She does not need to have applied to anything. She does not need to agree with every result. She needs to trust the system enough to come back.

## How We Know It Worked

The story succeeds when all of the following are true at its conclusion:

1. **Maria can name at least one specific job she intends to investigate further.** Not a category. Not "something in healthcare data." A role, at a company, that she saved or noted. The product's job is to move her from "I am exploring" to "I have a next step."

2. **She understands what the relevance signal means.** She may not be able to define it technically, but she can use it — she knows why the first result ranked above the second, and she used that knowledge in deciding what to open. The signal did work.

3. **She felt seen, not processed.** The results and their attributions reflected her specific history — her years in clinical care, her certificate, her declared target — not a generic template for "career changers." She left feeling that the system actually read her profile.

4. **She knows what to do next.** The path from "I have results" to "I take action" is visible to her. Whether that next step is applying, saving, or running a refined search, she is not confused about how to move forward.

## Where It Can Go Wrong

**The story loses Maria at results.** She completes onboarding carefully and arrives at the results page, but one or two obviously wrong results in the top five cause her to distrust the entire list. She does not save anything. She closes the browser. The system showed her nine good results and one bad one, and the bad one overwrote everything. The story ends at `scene.first-match-encounter` without reaching the remaining scenes.

**The story stalls at explanation.** Maria opens the match explanation for the top result. The explanation tells her something she already knew — "this job is in healthcare" — without adding the specificity that would justify the ranking. She reads it, closes it, and is no more confident about whether to apply than she was before opening it. She saves a result out of obligation, not conviction. The story completes technically but fails in outcome — she does not return.

**The story is structurally correct but emotionally hollow.** Maria gets results, reads signals, opens explanations, saves a job. All the mechanics work. But the copy is generic, the signal attribution says "your background" instead of naming her experience, and the explanation panel reads like documentation rather than insight. The journey completes but leaves no impression. She does not return because nothing distinguished this from any other job board.

**The trust breaks before results load.** The page takes six seconds to return results. Maria submitted a detailed profile and is now waiting, wondering whether the system is working or whether she did something wrong. She arrives at the results in an anxious, skeptical state. The results would need to be exceptional to recover trust from that deficit. Latency is not a technical metric here — it is the atmosphere of the arrival, and it shapes whether the scene in `scene.first-match-encounter` has any chance of succeeding.

## Connections

```yaml
follows_from:
  - story.account-creation
leads_to:
  - story.return-visit-job-search
  - story.applying-to-a-match
contrasts_with:
  - story.sparse-profile-journey
foreshadows:
  - story.skills-gap-exploration
  - story.career-path-exploration
```
