```json
{
  "id": "location.profile-setup",
  "type": "location",
  "version": "1.0",
  "name": "Profile Setup",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["career-compass", "v1"],
  "spine_function": "departure",
  "context_refs": { "onboarding": "object.onboarding" },
  "system_state": {
    "account_created": true,
    "profile_complete": false,
    "profile_entries": 0,
    "prior_searches": 0
  },
  "connections": {
    "reached_from": ["story.account-creation"],
    "leads_to": ["location.job-results-page"],
    "characters_who_visit": ["character.returning-student"],
    "objects_present": ["object.onboarding"],
    "rules_in_effect": []
  }
}
```

# Location: Profile Setup

## What This Place Is

The first meaningful interaction the character has with Career Compass after account creation. The system state here is defined by what is not yet true: `profile_complete: {{self.system_state.profile_complete}}`, `profile_entries: {{self.system_state.profile_entries}}`, `prior_searches: {{self.system_state.prior_searches}}`.

This is the place where the character decides how much of themselves to put into the system before the system shows them anything in return. That is the fundamental tension of this location. The system needs data to produce useful results, but the character does not yet know whether the results will justify the investment of disclosure.

The character arrives here with a history the system has not seen yet. By the time they leave, the system has either enough to match them confidently or it will tell them honestly that it doesn't.

## The Atmosphere

Quiet. The interface is asking questions. The character is deciding how to answer them — not whether the answers are true, but how much context to give, which parts of a complicated history are relevant, and whether to include the career gap or frame around it.

For {{connections.characters_who_visit.0}}, this location has a specific texture: she has done this before on other platforms. She has watched carefully constructed answers get filtered out before a human ever reads them. She is filling out this form with accumulated skepticism about whether the effort will translate.

The profile-setup location is where trust is either established or pre-emptively withheld. A character who feels interrogated here — asked for data without explanation of how it will be used — submits a sparse profile. Not laziness. Rational caution.

## What Is Present Here

`{{connections.objects_present.0}}` — the only object active at this location. The profile setup is entirely `object.onboarding`; nothing else is accessible here.

There are no rules in effect at this location. Performance, latency, and privacy rules activate at `location.job-results-page` and downstream. Profile setup has a different failure mode — the risk here is not latency, it is abandonment.

## How You Arrive

From `{{connections.reached_from.0}}`. The character has an account and has been directed to complete their profile. This location is not optional in the main journey — it is the prerequisite to everything that follows.

## How You Leave

One of three ways:

**Completed profile** — `character.profile_entries >= {{onboarding.completeness_thresholds.complete_threshold}}`. The system records `object.onboarding outcome: profile-saved`. The character moves to `{{connections.leads_to.0}}`. Preconditions for `scene.first-match-encounter` are now satisfiable.

**Sparse profile** — `character.profile_entries` is between `{{onboarding.completeness_thresholds.minimum_entries}}` and `{{onboarding.completeness_thresholds.sparse_threshold}}`. The system records `object.onboarding outcome: profile-incomplete`. The character moves to `{{connections.leads_to.0}}` via the sparse path, which routes to `scene.sparse-profile-first-match`.

**Abandonment** — the character exits without submitting. `object.onboarding outcome: profile-abandoned`. The character is not in any downstream story. The system has nothing to work with.

## Connections

- Reached from: `{{connections.reached_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Objects present: `{{connections.objects_present.0}}`
