# The graph layer: markdown as serialization, not as runtime

**Date:** 2026-07-21
**Status:** **implemented 2026-07-21** — all four slices, one PR, four commits. See CHANGELOG.
Kept as written (plus one inline correction in § 2.1) because the reasoning is the record of
why the shape is what it is. What changed in the doing is noted in § 10.
**Origin:** *"I am still of the mind that the markdown files could be the serialized
versions of a Story Complete universe that is otherwise loaded into a node graph and
validated from there."*

---

## 1. The proposal is already half-implemented

This is not a new architecture. It is an **inconsistency** between two halves of the
product that already exist.

`tools/serialize.py::build_universe_payload()` returns `(universe_meta, nodes, edges)` — a
real typed graph. Its own docstring says what it is for:

> *"Continuity's generation mode depends on this: its self-model spec says it reads the
> serialized universe, **never raw markdown**, and this is that structure."*

So **Continuity already validates from a graph.** `_build_edges()` extracts every typed
directed edge a node declares — `primary_character`, `set_in`, `exercises`, `involves`,
`contains`, `produces`, `precondition_for`, plus every connection type. For the largest
universe that is **213 nodes and 745 edges**.

Passes 1–4 never followed. They walk a `dict[str, NodeFile]` and each check re-derives
whatever relationships it needs from raw headers.

The question this spec answers is not *"should we build a graph?"* — one exists, is
maintained, and is trusted by one arm of the product. It is: **why does the validator not
use it, and what does that cost?**

## 2. What it costs, measured

### 2.1 Every check builds its own indexes

Nine distinct index constructions live inside checks: `rev_map`, `objects_exercised`,
`dependency_objects`, `predecessors`, `ff_graph`, `closure`, `scene_homes`, `closes_map`,
`upstream_scenes`. Two are outright duplicated —

| Duplication | Where |
|---|---|
| `dependency_objects` built identically twice | `_pass3_coverage.py:41` and `:125` |

*(Correction, made during implementation: this spec originally also listed `predecessors`
as built twice. It is not — `_pass3_graph.py:399` is a scene-level ancestor walk, a
different computation from the story-predecessor map at `:467`. It was a third traversal
implementation rather than a duplicate of the second, which is the same argument but not
the same claim, and the spec should not have overstated it.)*

I added two more (`_upstream_story_closure`, `scene_homes`) implementing the cross-story
precondition change, because there was no graph to ask. That is the mechanism by which
this grows: each new check needs a traversal, no traversal layer exists, so the check
builds one and leaves it behind.

### 2.2 "Is this node live?" has at least five answers

**28 status predicates** are scattered across `nsm/` and `tools/`, in five distinct shapes:

| Predicate | Sites | Means |
|---|---|---|
| `not in ("stub", "draft", "deprecated")` | 1 | the Pass 3 partition |
| `not in ("stub", "draft")` | 6 | live-ish, ignores retirement |
| `== "stub"` / `!= "stub"` | ~10 | ignores draft *and* retirement |
| `!= "draft"` | 4 | Pass 2 dispatch |
| `frozenset({"stub", "deprecated"})` | 2 | the Continuity tools |

These disagreed for months, and **the disagreement was the BR-DP1 bug**: Pass 3's partition
omitted `deprecated`, so a retired object still demanded a scene and — silently — a retired
scene still counted as coverage for a live one.

### 2.3 The partition governs 15 of 40 checks

This is the sharpest number in this document. `_pass3.py` partitions nodes by status into
`c.scenes`, `c.stories`, `c.objects`… and **25 of the 40 registered Pass 3 checks are handed
the unpartitioned `c.nodes` instead**, then apply their own status filter.

So the partition is not a rule. It is a suggestion that 62% of checks decline.

### 2.4 The defect that proves it — and it is mine

BR-DP1 says deprecated nodes skip all semantic graph checks. I wrote that rule, implemented
it, shipped it with three fixtures and a byte-identical corpus diff, and **it is
incomplete.** Probed after merge:

```
active story  →  scenes[]  →  deprecated scene with an orphaned typed precondition
Pass 3: [BLOCK] scene.scene-b [preconditions[0]]
```

A deprecated scene still gets semantically checked, because
`_p3_check_orphaned_preconditions` reaches into `c.nodes` and skips only `status == "stub"`.
The rule was defined in one place, enforced in one place, and quietly contradicted in
twenty-five others.

**This is the argument in miniature.** A one-line rule change could not be applied in one
line, the reviewer (me) could not see the other twenty-five sites, and the full-corpus diff
that verified the change could not catch it because no corpus node exercises that shape.

The point fix — adding `"deprecated"` to ten more inline filters — would make it worse: a
29th, 30th … 38th predicate, all needing to agree forever.

## 3. What the graph layer is

A derived, in-memory model built once per run, before Pass 2:

```
markdown files ──parse──▶ nodes ──build──▶ UniverseGraph ──▶ Pass 2, 3, 4
   (source of truth)                     (typed, indexed, queryable)
```

**Markdown stays the source of truth.** Files on disk are what git versions, what review
diffs show, what hooks read, and what an author edits. The graph is rebuilt from them every
run and never persisted. That is what "serialized version" means and it is the right framing:
the graph is the runtime form of a spec whose canonical form is text.

It offers three things no check should implement again:

1. **Participation** — one predicate answering *does this node participate in semantic
   checking?* Derived from `stub_semantics` and `deprecated_semantics`, which are already
   the declared source of truth and are currently transcribed by hand into 28 places.
2. **Adjacency** — typed edges in both directions, so `predecessors_of`, `scenes_in`,
   `stories_containing`, `exercised_by` are queries rather than re-derivations.
3. **Traversal** — `reachable_from(node, edge_type)`, `has_cycle(edge_type)`,
   `transitive_closure(edge_type)` as generic operations over any edge type.

### What it is not

- **Not a database.** No persistence, no cache, no invalidation problem.
- **Not a new source of truth.** If the graph and the files disagree, the files win, and
  the graph is rebuilt.
- **Not a determinism risk.** `load_nodes` already iterates `sorted(rglob("*.md"))`, and the
  build is pure derivation. Rule #1 is untouched — no reasoning module, no API call. (The
  one non-deterministic field in the current payload is `universe_meta["generated_at"]`,
  which the validator must not carry.)
- **Not an excuse to change findings.** See §6.

## 4. What it would have prevented

Three defects from this week's work, all of the same shape:

| Defect | Cause | On a graph |
|---|---|---|
| BR-DP1 — retired object demanded a scene; retired scene silently satisfied coverage | one partition missing a status | one participation predicate |
| BR-DP1 incomplete (§2.4) | 25 checks bypass the partition | checks cannot bypass what they query through |
| Story cycles undetected — 3.1 hardcodes `c.scenes` | cycle detection written per edge type | `has_cycle(edge_type)` covers every edge type at once |

The story-cycle gap is the cleanest illustration. On a real graph you do not *forget* to
check stories for cycles, because the check is not written against scenes in the first
place.

## 5. Migration — four slices, each independently shippable

Sequenced so the highest-value, lowest-risk slice ships first and each slice is provable on
its own.

**Slice 1 — participation predicate.** Introduce one function answering *does this node
participate?*, sourced from the semantics blocks. Replace all 28 predicates. **This fixes
the live §2.4 defect** and is the smallest possible unit of the idea. No graph required
yet; it is the piece that already has a bug to justify it.

**Slice 2 — the graph object.** `UniverseGraph.build(nodes)`, reusing `_build_edges` rather
than writing a second edge builder. Adjacency and typed queries. No check changes — the
slice is verified by building the graph for all eight universes and asserting the edge set
matches what `serialize.py` already produces.

**Slice 3 — traversal.** `reachable_from`, `has_cycle`, `transitive_closure`. Port the nine
ad-hoc indexes onto it, deleting the duplicated pairs. Highest-churn slice; also where the
duplication actually disappears.

**Slice 4 — checks query the graph.** Convert Pass 3 check by check, registry row by
registry row. `c.nodes` stops being handed to checks; a check that wants nodes asks the
graph for the ones that participate. This is the slice that makes the partition
non-optional, and it can be done gradually because the registry is one row per check.

Retire `_UNTESTABLE_STATUSES` in the Continuity tools last, once the graph's predicate is
the only definition left.

## 6. How this is verified — the part that makes it safe

A refactor of this size is only responsible because the safety net already exists and has
been exercised twice this week.

1. **108 fixtures asserting exact findings** — node ID, pass, field, severity, and reason
   string. Not "it failed" but "it failed here, this loudly, saying this."
2. **Full-corpus output diff.** `python nsm/validate.py` over all eight universes, before
   and after, must be **byte-identical**. This caught nothing during the cross-story change
   (correctly — that change was a pure loosening) and caught exactly two intended lines
   during BR-DP1.
3. **94 machine-enforced BR IDs** with mandatory fixture coverage.

**The rule for every slice: byte-identical corpus output, or the diff is explained line by
line in the PR.** A refactor that changes findings is not a refactor.

Caveat, stated plainly: §2.4 is proof that byte-identical corpus output is **necessary and
not sufficient**. The corpus does not exercise every shape. Where a slice changes
participation semantics, it needs a fixture for the shape the corpus lacks — which is how
§2.4 should be fixed in slice 1.

## 7. Cost and risk

**Scale is not a concern.** 399 nodes across all eight universes; the largest is 213 nodes
and 745 edges, and `build_universe_payload` builds it in **31ms**. Building the graph once
will be cheaper than the current pattern of every check re-deriving its own indexes.

**The real cost is churn in `_pass3_graph.py`** (809 lines, the largest module) and touching
40 registry rows. Slices 3 and 4 are where that lands.

**The real risk is scope drift** — a refactor that starts fixing findings it disagrees with.
The byte-identical rule is the guard, and it is why slice 4 is per-check rather than a
rewrite.

**A smaller risk: the self-model must keep up.** `object.nsm-validator` describes passes
operating on nodes. If the runtime model changes, the self-model has to say so in the same
PR, per the standing rule.

## 8. What this does not solve

It does not make prose preconditions typed (85 of 190 are prose). It does not decide the
outcome-verifiability question. It does not touch Pass 1, which is genuinely per-node and
has no graph to consult. And it does not make the validator smarter — every finding it
produces after this work is a finding it produces today. The whole return is that the
*next* ten checks are cheap and cannot quietly disagree with each other.

## 9. Recommendation

Ship **slice 1 on its own, next**, whatever is decided about the rest. It is small, it
fixes a live correctness gap I introduced, and it is the piece that has already proven it
is needed. Slices 2–4 are worth doing but are Futures work — schedule them deliberately,
not inside a feature PR.


---

## 10. What changed in the doing

Three departures from this spec, recorded because a plan that is quietly not followed is
worse than one that is amended.

**`_p3_check_circular_follows_from` was not ported.** Slice 3 proposed moving every ad-hoc
index onto the traversal layer. This one stayed. Its output is a cycle *path* — order
sensitive, direction sensitive, and fixture-locked to an exact string — and `find_cycle`
walks the normalised edge direction, which is the reverse of the walk that produced that
string. Rewriting a working check to re-emit identical text is churn carrying real
regression risk for no behavioural gain. The generic `find_cycle` exists and is tested; its
payoff is the story-cycle check that has not been written yet, which is the actual gap.

**The graph became a read-only mapping.** Not in the spec, and it is what kept slice 4
mechanical instead of a rewrite of forty checks. `get`/`[]`/`in`/`iter`/`keys`/`values`/
`items` mean a check resolving a reference just gets its lookup, while also gaining
`participating_of_type()` and the traversals. No `__setitem__`: nothing may mutate the model
mid-pass.

**`is_unauthored` had to be kept separate from participation.** Slice 1 looked like
replacing 28 predicates with one. It was 27. Story deferral asks a genuinely different
question — a story whose `scenes[]` holds an *unwritten* scene is incomplete and defers,
but a story holding a *retired* scene is finished with a withdrawn step, and its remaining
scenes are live and must stay checked. Collapsing the two would have silenced real findings
on live content: this module's own failure mode, pointed the other way. The lesson is that
"one predicate" was the right goal and "one predicate for every status question" would have
been a bug.
