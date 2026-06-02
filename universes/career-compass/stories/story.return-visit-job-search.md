```json
{
  "id": "story.return-visit-job-search",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "story_type": "return-visit",
  "character": "character.returning-student",
  "tags": ["career-compass", "v1"],
  "scenes": [
    "scene.return-visit-search"
  ],
  "entry_conditions": [
    { "condition": "character.search_count >= 1" },
    { "condition": "character is returning after a prior session" }
  ],
  "world_effects": [
    "character has run a follow-up job search",
    "character has a current view of her market position",
    "character.search_count has incremented"
  ],
  "decision_log": "follows_from story.job-search-journey: a return visit is semantically impossible without a prior visit. The story's entry_conditions require character.search_count >= 1 and a prior session; both are world state produced by story.job-search-journey. This is not a scope narrowing — it is the definition of a return visit.",
  "connections": {
    "follows_from": ["story.job-search-journey"],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    {
      "scene": "scene.return-visit-search",
      "beat": "She returns not with first-time hope but with a returning user's practical intent — she is checking whether the market has moved, whether a saved role has closed, whether the system has anything new for her; the emotional register is purposeful rather than searching"
    }
  ]
}
```

# Story: Return Visit Job Search

{{character.name}} returns to Career Compass after a prior session and runs a follow-up job search. This story validates that the product delivers ongoing, cumulative value — not just a one-time discovery event.

## The Journey

{{character.name}} has completed at least one prior search session. She arrives in a new session. The product must remember her: her profile is on file, her prior results are accessible, and her search history is preserved.

In `scene.return-visit-search`, she runs a new search against her existing profile. The results reflect the current job market state — not a cached copy of her last search. Some roles she saved may now be filled; new roles matching her profile may have appeared. The product surfaces the difference.

## How We Know It Worked

1. **A new search was completed** — `return-search-completed` recorded. `severity: blocking`
2. **Results were current** — the result set reflects the current job index state, not a cached prior set. `severity: blocking`
3. **The product preserved her prior context** — saved results and search history accessible without re-onboarding. `severity: blocking`

## Where It Can Go Wrong

**The product did not retain her profile.** She must re-enter her work history, target field, and gap context before the search will run. This is equivalent to treating a returning user as a first-time visitor. Career Compass's value compounds with profile completeness — losing profile data between sessions destroys the compounding.

**No new results appeared.** The job market has moved since her last visit; the product's index has not. A return visit that surfaces identical results to the prior run signals that the product is not a live signal — it is a snapshot.

## Connections

- Follows from: `{{connections.follows_from.0}}` — requires a completed prior job search session
