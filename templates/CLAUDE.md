# CLAUDE.md — Story Complete Implementation Project

This project implements against a validated Story Complete universe. The spec lives upstream; your job is to build from it.

Read `story-spec/context.md` before doing any implementation work, then look up node detail in `story-spec/universe.json`. Every spec claim in this session must trace to a node ID found in `story-spec/universe.json`.

---

## What Is in `story-spec/`

Both files are read-only exports of one universe. Each holds something the other does not.

| File | What it holds | Use it for |
|---|---|---|
| `story-spec/universe.json` | Every node (ID, header, prose sections — including each scene's `## Expected Outcomes`) and every edge | Node IDs, acceptance criteria, connections, rules |
| `story-spec/context.md` | The authoring view: character state continuity, satisfiable world state, graph gaps, schema quick reference | Where each character's arc stands, which world states are producible, what is still a stub or a gap |

`context.md` is a summary. It does not carry node prose, so it cannot tell you what a scene's expected outcomes are — read `universe.json` for that.

---

## What the Graph Is

Story Complete models a product as a narrative state machine. Every user interaction is a scene. Every scene has one character, one location, one object, a set of preconditions, expected outcomes, adversarial cases, and world changes. Stories are ordered sequences of scenes. Rules are the physics — non-functional requirements declared once, applied everywhere.

The graph is deterministic. Claude API calls are only permitted inside registered reasoning modules (`nsm/meta.reasoning-modules.yaml`). Everything else — validation, reference resolution, coverage checks — is pure Python with no LLM involvement.

---

## Node Types

| Prefix | What it represents | Implementation use |
|---|---|---|
| `character.` | A user, actor, or stakeholder | Persona; defines whose success the system is measured by |
| `location.` | A system state or context (not a screen — a world state) | Precondition context; what must be true for an interaction to occur |
| `object.` | A feature or capability | Bounded context candidate; maps to a service or module |
| `scene.` | One character × one location × one object = one atomic interaction | **The eval unit.** `## Expected Outcomes` = acceptance criteria |
| `story.` | Ordered sequence of scenes forming a user journey | Integration test boundary |
| `arc.` | Sequence of stories | Epic or phase boundary |
| `rule.` | A world rule — a falsifiable NFR applied everywhere | `assertion` field = the measurable contract |
| `condition.` | A named boolean world state | Shared preconditions; reusable guard nodes |
| `eval_result.` | Immutable run record for a scene evaluation | Evidence; never edited after creation |

---

## Connection Semantics

Connections are typed claims, not metadata. Read them as sentences:

| Connection | What it says |
|---|---|
| `follows_from` | "This cannot occur without the referenced node having occurred first" |
| `leads_to` | Inverse view of `follows_from` — informational from the enabling side |
| `contrasts_with` | "Same character + location + object, different outcome — the design boundary between them" |
| `contradicts` | "These expected outcomes cannot both be true — unresolved design decision; **both nodes are merge-blocked**" |
| `runs_parallel_to` | "These occur simultaneously — potential shared-state conflict" |
| `foreshadows` | "This planned node is not yet authored — future work made visible" |
| `rules_in_effect` | "These world rules govern this scene" |
| `satisfied_by` | "These scenes produce the world state this condition asserts" |

---

## Scenes Are the Fixtures

Every scene file is the test fixture. There are no separate fixture files.

| Section | Role |
|---|---|
| `## Setup` | Fixture input — character state entering the scene |
| `## Expected Outcomes` | Assertions — with `severity: blocking` or `severity: warning` |
| `## When It Goes Wrong` | Adversarial cases — specific failure inputs and their consequences |
| `## World Change` | Post-conditions — what the prior scene enables in the next |

`pass_threshold` on the scene header is the declared minimum pass rate. Do not lower it without a spec change upstream.

Typed preconditions like `{ "source": "scene.profile-completion", "outcome": "profile-saved" }` resolve to a specific `world_change[].id` on the source scene. Look it up there — do not infer it from prose.

---

## Before Starting Any Task

**Implementing a feature:**
1. Read `story-spec/context.md` for the current state, then `story-spec/universe.json` for node detail
2. Find the `object.*` node for the capability — read its `outcomes`, `depends_on`, and `## What It Does Not Do`
3. Read every `scene.*` that references this object
4. Read the `rule.*` nodes in `rules_in_effect` for those scenes
5. Check for `contradicts` connections on any scene you are implementing — do not implement against a merge-blocked scene

**Writing an acceptance test:**
1. Read the scene file
2. `## Expected Outcomes` is the assertion list — do not add outcomes not declared there
3. `pass_threshold` is the minimum pass rate
4. `## When It Goes Wrong` are the adversarial cases the spec already specifies

**Defining a service boundary:**
1. Read the `object.*` node — its `outcomes{}` map is the event/contract surface
2. Read `depends_on[]` — this is the build and deploy dependency order
3. Do not merge objects in code without a spec boundary change upstream

**Understanding a user journey:**
1. Read the `story.*` node — `scenes[]` is the ordered sequence
2. Follow `follows_from` edges for causal dependencies
3. Read `entry_conditions` — the gate before the first scene
4. Read `world_effects` — the post-conditions after the full journey completes

---

## Invariants

These are not preferences. Violating them means the implementation diverges from the spec.

- Every acceptance criterion traces to a scene's `## Expected Outcomes`. Criteria that cannot be traced are either absent from the spec (surface it upstream) or invented (remove them).
- NFRs come from `rule.*` nodes. Do not tighten or loosen a `rule.assertion` in code without a spec change upstream.
- Every scene precondition must be satisfiable by a prior scene's `world_change`. If you find one that is not, that is an orphaned scene — report it upstream; do not work around it locally.
- Each `object.*` is one coherent capability. If implementation bleeds across object boundaries, the spec boundary is unclear — surface it, do not merge objects in code.
- A scene with a `contradicts` connection is merge-blocked. Do not implement against it.
- `eval_result.*` nodes are immutable. Create a new node for each run; never edit an existing one.

---

## The Platform Boundary

**Story Complete owns:** node files, schema definitions, connection type semantics, validation rules, reasoning module registry.

**This project owns:** implementation code, test harnesses that execute against scene fixtures, deployment configuration, derived artifacts (architecture briefs, generated tests, API contracts).

**Never:**
- Modify files in `story-spec/` — they are read-only exports from upstream
- Invent node IDs that do not exist in `story-spec/universe.json`
- Add implementation constraints that contradict a `rule.assertion`
- Suppress or skip adversarial cases from `## When It Goes Wrong`
- Reference framework or technology names when making spec claims — those belong in implementation code

---

## Reporting Issues Upstream

When you find a spec gap, orphaned precondition, or ambiguity, do not resolve it locally. Report it to the Story Complete repository with:

1. The affected node ID(s)
2. One sentence describing what is missing, unclear, or conflicting
3. The implementation decision that is blocked

Do not implement an assumption about how a spec ambiguity resolves. Block and surface it. An undocumented assumption becomes a contradiction discovered later.
