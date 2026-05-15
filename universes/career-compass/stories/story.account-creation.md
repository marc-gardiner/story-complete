```json
{
  "id": "story.account-creation",
  "type": "story",
  "version": "1.0",
  "status": "stub",
  "owned_by": "product-team",
  "character": "character.returning-student",
  "tags": ["career-compass", "v1"],
  "scenes": [
    "scene.account-discovery",
    "scene.registration",
    "scene.email-verification",
    "scene.initial-landing"
  ],
  "entry_conditions": [
    { "condition": "character has no existing account" }
  ],
  "world_effects": [
    "character has a verified account",
    "character.account_created == true",
    "character.profile_entries == 0",
    "character is at location.profile-setup, ready to begin onboarding"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": ["story.job-search-journey"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    {
      "scene": "scene.account-discovery",
      "beat": "She arrives carrying the accumulated disappointment of job searches that have not understood her; she is not optimistic, but she has not stopped looking — discovery is an act of stubborn hope rather than belief"
    },
    {
      "scene": "scene.registration",
      "beat": "She commits enough to give the system her email address — a small threshold, but a real one; she is measuring friction against the possibility of a different outcome"
    },
    {
      "scene": "scene.email-verification",
      "beat": "She waits; the pause between submitting and confirming is a moment where doubt can settle — whether the email arrives promptly or not, this is the system's first test of whether it respects her time"
    },
    {
      "scene": "scene.initial-landing",
      "beat": "She is handed off directly to the place where the product needs her to be — profile setup — rather than a generic home page; this handoff is either the first sign the system was designed for her or the first sign it was not"
    }
  ]
}
```

# Story: Account Creation

## The Journey

{{character.name}} discovers Career Compass, evaluates whether to create an account, provides the minimum required information to register, verifies her identity, and arrives at `location.profile-setup` ready to begin onboarding. This story is the gateway to everything that follows.

The story is intentionally minimal in the Story Complete graph. Account creation is a universal precondition — its scene-level detail matters primarily for security and accessibility audits, not for the career guidance product story. The meaningful product experience begins at `story.job-search-journey`. This story establishes the world state that enables it.

The world_effects are the guarantee: `{{world_effects.1}}` and `{{world_effects.2}}`. Every story that follows depends on these being true.

**Note:** This story is `status: stub` — the scene nodes it references (`scene.account-discovery`, `scene.registration`, `scene.email-verification`, `scene.initial-landing`) are authoring backlog items for Phase 1. Pass 2 will emit warnings for each unwritten scene; none will block because this story is not yet `active`. This story satisfies the `follows_from` reference in `story.job-search-journey` and `scene.profile-completion` without over-specifying a flow that is not yet the product's primary evaluation concern.

## How We Know It Worked

At the conclusion of this story:

1. **{{character.name}} has a verified account** — she can log in; her identity is confirmed; the system recognises her
2. **{{character.name}}'s profile is empty** — `character.profile_entries == 0`; onboarding has not yet begun; she is a blank slate
3. **{{character.name}} is at `location.profile-setup`** — she did not land on a dashboard, a feed, or a generic home page; she landed where the product immediately needs her to be

## Where It Can Go Wrong

**Registration friction exceeds {{character.context.job_search_urgency}} tolerance.** {{character.name}} arrived with `{{character.context.job_search_urgency}}` urgency. An account creation flow that takes longer than five minutes — or that requires information she does not have ready — converts urgency into abandonment. She does not return.

**Email verification is delayed.** The verification email does not arrive within the session. {{character.name}} opens a new browser tab. She does not come back. A story that requires a verification step must close that loop within the session or accept the abandonment cost.

**{{character.name}} lands on a generic home page.** She completed registration. She is now looking at a dashboard showing activity from other users, trending jobs, or featured content. None of it is about her. She needed to go directly to profile setup. The handoff was broken.

## Connections

- Leads to: `{{connections.leads_to.0}}`

This story has no `follows_from` — it is the entry point to the Career Compass universe. It has no `contrasts_with` at the story level; the adversarial variant (a character who cannot complete registration, or who abandons mid-flow) is covered by adversarial cases in the individual scenes, which are deferred to Phase 1 authoring.
