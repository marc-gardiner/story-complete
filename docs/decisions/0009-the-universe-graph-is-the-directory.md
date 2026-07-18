# ADR 0009 — The universe graph is the directory, not an in-memory object

**Status:** permanent · **Cancels:** the `UniverseGraph` read model proposed in
`docs/plans/continuity-slice-3-implementation-plan.md` § 0.3 · **Corrects:**
`canonical-glossary.yaml` § "universe graph" · **Governs:** `object.universe-graph`

## Decision

**`object.universe-graph` names the author's directory of markdown node files.** It does
not name a Python class, and no `nsm/_graph.py` will be built to satisfy it. The
`UniverseGraph` read model listed as slice 3's third prerequisite is **cancelled**, under
the abandonment criterion that plan itself set.

The one-line `canonical-glossary.yaml` note — *"the in-memory representation of a
universe as a directed graph of typed edges"* — is corrected to match the node it points
at.

## Why

The plan proposed the refactor on the strength of three claims. Checked against the code,
all three are false or already resolved.

**1. "There is no graph object — and the self-model says there is."** The self-model says
the opposite. `object.universe-graph` is explicit, twice over:

> The universe graph is the collection of markdown node files that constitute a Story
> Complete specification. It is the work product — the thing the spec-author builds, the
> validator evaluates, and the serializer exports.

> The universe graph is not a database. It is a directory of markdown files in a git
> repository. The graph structure is derived by the validator at evaluation time — there
> is no persistent graph state.

Its outcomes are `node-authored`, `graph-valid`, `graph-invalid`,
`contradiction-detected` — lifecycle states of the *author's* work product, exercised by
`scene.node-authored`, `scene.pass1-passed`, `scene.contradiction-flagged`. Every one of
them is about a directory of files moving through the validator. None is about a data
structure.

So the drift is real, but it is **between the glossary note and the node**, and the note
is the wrong one: a full node with outcomes, exposes, scenes and rules outranks a
one-line gloss. Building `UniverseGraph` to satisfy the gloss would have *created* the
drift it was meant to close — a code object named `UniverseGraph` sitting beside a spec
node `object.universe-graph` that describes a directory of markdown files. Two things,
one name, which is the failure ADR 0007 spent a rename to avoid.

**2. "The partitions every pass opens with."** Already consolidated. `_pass3.py` builds
them once into `_Ctx` — `c.scenes`, `c.stories`, `c.objects`, `c.characters`, `c.rules`,
`c.arcs`, `c.conditions` — with the draft/stub filter applied at partition time, and
hands them to each check. That is precisely the `.scenes / .stories / .active` surface
the plan proposed, and it exists.

**3. "Every Pass 3 check rebuilds its own adjacency inline."** Adjacency construction is
confined to one module, `_pass3_graph.py`, in exactly three places — and the three do not
share a traversal:

| Traversal | Scope | Shape |
|---|---|---|
| `_get_story_predecessors` | stories | merges `follows_from` with **inverted** `leads_to` |
| `_p3_check_circular_follows_from` | scenes | cycle-detecting DFS with its own path bookkeeping |
| `_trace_backwards` | scenes | depth-capped at 5, follows **only the first** predecessor |

What they share is the one-line accessor `_get_connections(h).get("follows_from", [])` —
which is already a helper. The 43 `follows_from` occurrences are mostly field names in
`Issue` records and prose in messages, not traversals. Counting the string overstated the
duplication by an order of magnitude.

## The criterion that decided it

Plan § 0.3 set its own test, and it is a good one:

> **Scope discipline:** this is a deletion exercise, not a new layer. If the diff adds
> lines to Pass 3 rather than removing them, the abstraction is wrong and should be
> abandoned rather than argued for.

A `UniverseGraph` would remove perhaps 10–15 lines from `_pass3_graph.py` — the three
adjacency constructions, minus the traversal logic each check still needs — and add a
module plus its own tests. It adds lines. The criterion is met, so the plan's instruction
is to abandon, not to argue, and this ADR is the record rather than the argument.

**It does not pay for itself downstream either.** The plan's forward-looking case was
that "slice 3 is almost entirely graph work". It is not: `continuity_check.py` takes a
plan and a manifest — two plain dicts — and never touches a `NodeFile`. The setup chains
are resolved into the plan by `continuity_plan.py` before the checker ever runs. There is
no node-graph traversal anywhere in Layers 0–3.

## Known limit

A future capability may genuinely want typed edge traversal — a spec-level query surface,
or an Architecture Continuity arm walking `depends_on` chains. This ADR does not forbid
that. It says the case has not been made yet, that the current three traversals are not
it, and that whatever gets built must not be called the universe graph, because that name
is taken by the thing the author writes.

`serialize._build_edges` stays where it is. It builds export edges for the serialized
artifact, which is a different shape from anything Pass 3 walks, and consolidating two
things that merely rhyme is how a read model becomes a second statement of the schema —
the failure BR-G11 and BR-G13 exist to catch, and the one the plan was right to warn
about even as it proposed the refactor.
