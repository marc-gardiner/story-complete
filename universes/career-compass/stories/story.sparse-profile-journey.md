```json
{
  "id": "story.sparse-profile-journey",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "story_type": "adversarial",
  "character": "character.returning-student",
  "tags": ["career-compass", "v1"],
  "scenes": [
    "scene.minimal-profile-submission",
    "scene.sparse-profile-first-match",
    "scene.profile-improvement-prompt"
  ],
  "entry_conditions": [
    { "condition": "character.account_created == true" },
    { "condition": "character.profile_entries == 0" }
  ],
  "world_effects": [
    "character has run a job search with a sparse profile",
    "character has seen degraded match quality",
    "character has been prompted to improve her profile",
    "character has decided whether to invest in a full profile"
  ],
  "decision_log": "follows_from story.account-creation: the sparse profile journey begins from a live account — a character who has registered but not yet committed to a complete profile. Without account-creation world state, the entry_condition (character.account_created == true) is unsatisfiable. State dependency.",
  "connections": {
    "follows_from": ["story.account-creation"],
    "leads_to": [],
    "contrasts_with": ["story.job-search-journey"],
    "foreshadows": []
  },
  "emotional_arc": [
    {
      "scene": "scene.minimal-profile-submission",
      "beat": "She submits the minimum — not from laziness but from distrust; she has given good-faith data to platforms that wasted it, and she is not willing to invest thirty minutes before she knows whether this one is different"
    },
    {
      "scene": "scene.sparse-profile-first-match",
      "beat": "The results confirm her calculation: they are broad, imprecise, and probably not filtered for someone with her specific background; she is not surprised but she is not yet certain whether this is the system's fault or hers"
    },
    {
      "scene": "scene.profile-improvement-prompt",
      "beat": "The system tells her the results are generic because her profile is sparse — which is either the honest truth or a manipulation to extract more data; how she reads this message determines whether she stays"
    }
  ]
}
```

# Story: Sparse Profile Journey

{{character.name}} completes only the minimum fields required to reach job results, receives degraded match quality, and is prompted to improve her profile. This story is the adversarial contrast to `story.job-search-journey` — same character, same product, different input, different outcome.

## Why This Story Exists

`story.job-search-journey` models the product working as designed: a complete profile produces relevant, high-signal matches. This story models the product working honestly under adversarial input: a sparse profile produces generic matches, and the product tells the user why.

The adversarial is not a failure state. It is an honest state. The product cannot invent relevance from data it does not have. What it can do is tell the user clearly: "Your results are limited because your profile is limited. Here is what adding more information would do." That message is the system working correctly under constraint.

## The Journey

{{character.name}} has created her account. She arrived at `location.profile-setup` after `scene.initial-landing`. She decides not to invest in a complete profile — she will give the system the minimum and evaluate the results before committing more.

She submits a sparse profile in `scene.minimal-profile-submission`: job title only, no gap explanation, no target field declaration beyond a category selection. `object.onboarding` records `profile-incomplete`.

She reaches `scene.sparse-profile-first-match`: the results are real but generic. They are data analytics roles, sorted by posting date rather than relevance, because the matching system has insufficient profile signal to rank meaningfully. She sees roles that are clearly wrong for her experience level and roles that might be right, but she cannot tell which.

She receives `scene.profile-improvement-prompt`: the system surfaces a message explaining that her current profile contains insufficient data for confident ranking, and prompting her to add specific fields. The message must be honest without being coercive.

## How We Know It Worked

1. **The system produced results from a sparse profile** — it did not refuse to run; it produced the best ranking it could from limited data. `severity: blocking`
2. **The results were visibly less precise than a complete-profile result set** — the contrast with `story.job-search-journey` is detectable; generic results and relevant results look different. `severity: blocking`
3. **The improvement prompt was specific** — "Add your employment history to improve match precision" is specific; "Complete your profile" is not. The prompt must name what is missing. `severity: blocking`
4. **The improvement prompt was not manipulative** — the system explained the data dependency honestly; it did not imply the character would never find a job with a sparse profile. `severity: warning`

## Where It Can Go Wrong

**The sparse path produces the same results as the complete path.** If `object.job-matching` cannot distinguish between a complete and incomplete profile, the onboarding completeness threshold is meaningless. This is a product invariant failure, not a UX problem.

**The improvement prompt appears before results are shown.** Interrupting the journey to demand more data before delivering any value inverts the trust contract. The character submitted a profile. She is entitled to see what it produces before being asked to invest more.

**The prompt implies the character did something wrong.** She submitted the data she was willing to submit. The product must not frame sparse profiles as user failure — they are a signal that the product has not yet earned the user's full investment.

## Connections

- Follows from: `{{connections.follows_from.0}}` — same entry point as `story.job-search-journey`
- Contrasts with: `{{connections.contrasts_with.0}}` — the same character, the same product, a different level of data investment and a different quality of outcome
