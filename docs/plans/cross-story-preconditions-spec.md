# Typed preconditions across a story boundary

**Date:** 2026-07-21
**Status:** spec — approved in principle 2026-07-21, priority not yet set, nothing implemented
**Rule affected:** BR-I1 (`scene preconditions satisfiable`, block)
**Code:** `nsm/_pass3_graph.py::_p3_check_orphaned_preconditions` (check 3.4)

---

## 1. What the check does today

```python
prior = story_scene_ids[:i]
if source_id not in prior and override_precond:
    → block: "not reachable via {story} scene chain prior to {scene}"
```

A typed precondition `{ source: "scene.x", outcome: "y" }` resolves **only** against scenes
earlier in the *same story's* ordered `scenes[]`. Anything else is an orphan.

That is narrower than the rule it enforces. BR-I1 says a precondition must be producible
"by any prior scene's `world_change` **in any story containing this scene**". The
implementation reads one story's list and stops.

## 2. Why it matters — the number

The fallback is a prose precondition plus the story's `entry_conditions`. Prose
preconditions are not a weaker typed form; they are **outside the graph entirely**. Nothing
resolves them, nothing checks them, nothing reports them missing.

> **85 of 190 preconditions across the corpus (45%) are prose.**

So the satisfiability guarantee — Rule #6, the thing that makes a scene a contract — covers
just over half of what it appears to cover. Every cross-story dependency in the corpus is an
unchecked claim, and the check is what put it there.

This is the argument for priority. It is not authoring friction; it is a hole in the
guarantee, and the hole is invisible because prose preconditions produce no findings.

## 3. Why the change is low-risk

**It is a loosening.** The reachable set grows; findings can only disappear. No universe
that validates today can be broken by it. That is the safe direction for a `block`-severity
rule, and it is why this does not need a deprecation window or a staged severity.

**The data it needs already exists.** Two facts settle the design:

| | |
|---|---|
| **34 of 45 stories** already declare `connections.follows_from` | the story ordering is authored and dense, just unread by this check |
| **`_get_story_predecessors()`** already exists at `_pass3_graph.py:46` | built for `_p3_check_cross_story_coherence` (3.10), 40 lines below the check that needs it |

Nothing new is invented. Check 3.4 needs to read the edges check 3.10 already reads.

**Termination is already guaranteed.** Circular `follows_from` is a blocking error
(`_p3_check_circular_follows_from`, 3.1), so the walk cannot loop. Belt-and-braces: the
traversal carries a `visited` set regardless, because 3.4 must not depend on another
check's finding to terminate.

## 4. Proposed rule

> A typed precondition sourcing `scene.S` from a scene in story `T` resolves when `scene.S`
> appears in the `scenes[]` of `T` **before** the consuming scene, **or** in the `scenes[]`
> of any story transitively upstream of `T` via `follows_from` / `leads_to`.

Two deliberate constraints on that:

**Position is only checked within the consuming story.** Inside `T`, order still matters —
`scenes[:i]`. In an upstream story, *any* scene qualifies: the whole story is understood to
have executed before `T` begins. Trying to order scenes across a story boundary would
require a global scene ordering the graph does not have and should not invent.

**Episodic universes keep the current behaviour.** `coherence_model` already distinguishes
`continuous` (stories share a world-line) from `episodic` (each story stands alone), it is
read from the genre profile, and it is already plumbed into Pass 3 as `c.coherence_model`.
In an episodic universe, a scene depending on another story's outcome is exactly the defect
the current check catches, and it should keep catching it.

Only `episodic-comedy` carries `coherence_model: episodic`, and no universe uses it today —
so this gate changes nothing in the current corpus. It is here so that the loosening is
scoped to the model that justifies it rather than applied universally.

## 5. What the finding says when it still fires

The message must now distinguish two different failures, because they need different fixes:

| Situation | Message |
|---|---|
| Source exists, no story path | `source 'scene.x' is not reachable from {story}: scene.x is in {other-story}, which is not upstream of {story} via follows_from. Declare the dependency on {story}.connections.follows_from, or move the scene` |
| Source exists, later in same story | current message (real ordering bug) |
| Episodic universe | `...; this universe's genre is episodic, so stories may not depend on each other's outcomes` |

The first is the common case after this change and it must name the fix. A finding that says
"unreachable" when the answer is "declare one edge" trains authors to reach for prose.

## 6. Sequence (per CLAUDE.md)

1. **`docs/BUSINESS-RULES.md`** — BR-I1's condition column is now wrong (it already describes
   the wider rule, so this is a correction, not a new BR). Add the episodic carve-out to the
   condition text. No new BR ID: the rule is unchanged, the implementation was narrower than
   the rule.
2. **`universes/story-complete/`** — the self-model must state that precondition
   satisfiability resolves across the story graph, not within one story. Check
   `object.nsm-validator` and the Pass 3 scenes before writing.
3. **`nsm/meta.*.yaml`** — no schema change. No new field, no new connection type. This is
   the strongest signal that the change is right: it reads edges that already exist.
4. **Fixtures — three, before any code:**
   - `test.cross-story-precondition-resolvable` — story B `follows_from` story A; scene in B
     sources an outcome from a scene in A. **Must pass.** This is the new capability
   - `test.cross-story-precondition-undeclared` — same shape, but B declares no
     `follows_from`. **Must still block**, with the message naming the missing edge
   - `test.cross-story-precondition-episodic` — resolvable shape in an episodic universe.
     **Must still block.** This is the carve-out's regression guard
   - `test.orphaned-precondition` must pass **unchanged** — its two scenes are in one story
     with no story graph, so the widened rule must not rescue it
5. **`nsm/_pass3_graph.py`** — transitive closure over `_get_story_predecessors()`, memoised
   per run; widen the reachable set in 3.4; branch the message.

## 7. What this does *not* do

It does not make prose preconditions typed. The 85 prose preconditions stay prose until
someone rewrites them — this change removes the *reason* they had to be prose, and a
follow-up can measure how many are now convertible. Worth a separate item: a
`nsm-context`-style report listing prose preconditions whose text names a scene that is now
reachable, so the migration is mechanical rather than archaeological.

It does not address scenes shared by several stories. That already works — 5 scenes appear
in more than one story's `scenes[]` today — and needs nothing.

It does not change `entry_conditions`. A story may still declare its opening world state
directly; this only stops that from being the *only* way to express a cross-story dependency.
