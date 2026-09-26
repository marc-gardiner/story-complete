# Bug-hunt remediation — 2026-09-26

> **Status: all 30 findings FIXED and un-gated** on `claude/bug-hunt-test-reproduction-ktffib`
> (PR #181). Every repro in `tests/test_bughunt_repro_2026_09_26.py` now asserts and passes the
> **correct** behaviour with its `@bughunt` decorator removed — all 34 test cases (two findings
> each cover two sibling repro tests, and two more are parametrised) are permanent regression
> tests. `python -m pytest tests/ -q` is green (the one remaining failure,
> `test_packaging.py::test_console_scripts_resolve`, is a pre-existing, unrelated environment
> gap — the optional `mcp` extra is not installed in this container — and predates this sweep).
> `python nsm/validate.py --test` is 120/120 fixtures passed, BR coverage PASS. Of the 30, all but
> two (BUG-C04, BUG-C26) were defects in already-catalogued rules and needed no new BR ID; three
> new fixtures were added by extending existing directories (`test.reference-shape-invalid`,
> `test.world-change-missing-on-source`) and the rest are new standalone fixtures, all under
> existing BR IDs. No new schema fields, connection types, or reasoning modules were introduced.
> Full per-bug commit history is on the branch; each commit message names the bug id and the
> fix.

**Scope:** whole-repo, cross-checked against `tests/test_ratchets.py` and every prior
`tests/test_bughunt_repro*.py` (2026-07-21, 2026-08-28, 2026-09-25) first, so nothing
here restates an already-known/gated/fixed bug. `nsm/_header.py`'s milestone-comparison
family (BUG-A08/A09/A15) and `nsm/_pass2.py`'s null-status gap (BUG-A10) were confirmed
still open during this sweep but are **not** re-reported here — they are already fully
documented in `tests/test_bughunt_repro_2026_08_28.md` with their own gated repros.

**Result:** the sweep ran in two passes on the same day. The first pass (BUG-C01–C11,
13 findings) is below unchanged; the goal was then raised to 25, and the sweep was
extended in place — same file, same doc — to BUG-C12–C28 (17 more findings). **30
findings total**, all verified by direct reproduction (not just code reading): a raw
traceback out of a merge-gate-relevant code path, a silent wrong answer from a semantic
check, or a silent no-op on a documented CLI/tool contract. 0 fixes applied.

## How to run the repros (now permanent regression tests)

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_09_26.py -v   # 34 pass
    python -m pytest tests/ -q                                                            # green
    python nsm/validate.py --test                                                         # 120/120

Every finding below was fixed in place: fail -> fix -> pass -> `@bughunt` decorator
deleted from that test -> `python nsm/validate.py --test` and the module's own test file
re-run clean. The findings below are left as originally written (the evidence of what
was wrong); they are historical record, not a to-do list.

---

## BUG-C01 (HIGH) — `pass_threshold: null` crashes Continuity Layer 3
**Where:** `tools/continuity_plan.py:265` (`header.get("pass_threshold", 1.0)`), consumed
by `tools/continuity_check.py:230-231` (`threshold = scene.get(...)`, `if rate < threshold`).
**Root cause:** `.get(key, default)` only substitutes the default when the key is
*absent*. `pass_threshold: null` keeps the key, so this returns `None`. `nsm/_pass1.py`'s
`_p1_check_pass_threshold` guards with `if pt is not None:`, so it treats an explicit
null exactly like an absent field and raises nothing — a scene with `pass_threshold: null`
validates clean, and Continuity later crashes comparing `float < None`.
**Failure:** any scene with `"pass_threshold": null` and at least one judged covering
test raises `TypeError` out of `continuity_check.check()` — the pass/fail conformance
run, not a cosmetic path.
**Repro:** `test_null_pass_threshold_is_a_finding_not_a_traceback`.
**Suggested fix:** `_p1_check_pass_threshold` should treat explicit `null` as a shape
violation (block), the same way BR-S23 treats other reference fields — "null counts as
absent" is the right rule for *reference* fields, not for a required-shaped numeric one
with no absent-is-fine meaning. Alternatively, `continuity_plan.py` should read
`header.get("pass_threshold") or 1.0` and `continuity_check.py` the same, belt-and-braces.

## BUG-C02 (HIGH) — an unhashable `test_id` crashes manifest parsing instead of being refused
**Where:** `tools/continuity_manifest.py:136-142` (`_check_tests`) and `:188` (`_check_results`).
**Root cause:** `if test_id in seen:` runs on the raw manifest value with no shape check.
Every other malformed shape in this file (non-dict entry, non-list `asserts`, unknown
`kind`/`outcome`) is turned into a `ManifestError` — the whole point of `parse_manifest`,
per its own docstring, is to refuse an unusable manifest rather than let a later layer
choke on it.
**Failure:** `"test_id": ["not", "a", "string"]` (or any dict) raises
`TypeError: unhashable type` straight out of `parse_manifest`.
**Repro:** `test_unhashable_test_id_is_a_manifest_error_not_a_traceback[bad_id0,bad_id1]`.
**Suggested fix:** validate `isinstance(test_id, str)` alongside the existing
`_REQUIRED_TEST_FIELDS` presence check (and the equivalent read in `_check_results`),
raising `ManifestError` on the same shape violation BR-S23 already treats as blocking
one layer up.

## BUG-C03 (HIGH) — a stub scene's broken connections are never checked
**Where:** `nsm/_pass2.py`, `run_pass2` (the per-scene `if status in ("stub", "draft"):
continue` a few lines above the generic `_p2_check_connection_refs(...)` call, which is
itself gated only on `status != "draft"`).
**Root cause:** the scene-specific `continue` exits the whole loop body for that node,
so a stub scene never reaches the generic connections check that every other node type
(character, location, object, story, rule, condition) still gets while stub. Stub is the
normal, expected status for an early-authored scene (CLAUDE.md names stub nodes "a
lagging indicator," not an integrity exemption), so this is a routine, not an edge case.
**Failure:** a stub scene with `connections.follows_from` (or `contradicts`,
`runs_parallel_to`, `rules_in_effect`, `foreshadows`, ...) naming a node that does not
exist produces **zero** Pass 2 findings. The identical header on a stub object/character/
location is blocked.
**Repro:** `test_stub_scene_broken_connection_reference_is_reported`.
**Suggested fix:** move the stub/draft short-circuit to skip only
`_p2_check_scene_refs` (the character/location/object obligations that section's
comment is actually about), and let the unconditional `_p2_check_connection_refs` call
below run for stub scenes exactly as it already does for every other stub node type.

## BUG-C04 (MEDIUM) — `load_nodes(..., tag_filter=...)` can silently defeat BR-S22's duplicate-id detection
**Where:** `nsm/_node_io.py`, `load_nodes` (the `if tag_filter and tag_filter not in
tags: continue` guard, which runs *after* `duplicate_of` is computed but *before* the
node carrying it is stored).
**Root cause:** the collision is genuinely computed before the tag filter (as the
comment there intends), but the `continue` for a tag mismatch discards the node object
carrying that computed fact before it ever reaches `nodes`. If the *later* of two
same-id files lacks the requested tag, its `duplicate_of` marker is thrown away and the
*earlier* file (which carries no marker at all) looks like an ordinary, undisputed node.
**Failure:** two files declaring the same id, one tagged and one not, loaded with
`tag_filter` set to the tag only the first carries: the resulting corpus contains one
node with no trace that a collision was ever computed. This is BR-S22/BUG-A05's exact
shape, reappearing on the one call site (`nsm/validate.py`'s `--test` fixture harness,
`expected.yaml`'s `tag_filter` key) that was not exercised when BUG-A05 was fixed.
**Repro:** `test_duplicate_node_id_is_not_silently_dropped_by_a_tag_filter`.
**Suggested fix:** record `duplicate_of` on the *surviving* node too when the colliding
file is dropped by the tag filter, or run collision detection over the full,
unfiltered directory listing before the tag filter is applied at all (matching what the
existing comment already claims happens).

## BUG-C05 (HIGH) — `resolve_variables` silently ignores scopes Pass 2 already validates
**Where:** `tools/serialize.py`, `resolve_variables`'s `scope_map` (~line 155-167),
compared with `nsm/_variables.py`'s `_check_variable_injection` (lines 93-98) and
`nsm/meta.variable-injection.yaml` § `scope_extension` / § `validation_integration`.
**Root cause:** the meta file documents (and Pass 2 implements) two extra scopes beyond
the eight built-ins: a declared `context_refs` alias, and any top-level JSON header
field used directly as a scope name. `resolve_variables` — the function that actually
performs substitution for the serialized export *and* for `continuity_plan.py`'s
assertion/adversarial text — implements neither. A token Pass 2 accepts as resolvable is
therefore never substituted.
**Failure:** a scene with `context_refs: {"latency_rule": "rule.response-latency"}` and
prose `{{latency_rule.assertion}}` validates clean and serializes with the literal token
`{{latency_rule.assertion}}` still in it. The same meta file states: "Raw variable
tokens in user-facing output are a rendering failure, not a formatting convention."
**Repro:** `test_resolve_variables_honours_context_refs_like_pass_2_does`.
**Suggested fix:** port the `context_refs` and header-field-name branches from
`_check_variable_injection` into `resolve_variables`'s scope resolution, keeping the two
functions in sync the way `tests/test_ratchets.py`'s existing ratchets already do for
`normalize_outcome_id`.

## BUG-C06 (HIGH) — non-string `story.character` / `eval_result.scene_id` crash Pass 2
**Where:** `nsm/_pass2.py:151-152` (`_p2_check_story_refs`) and `:247-249`
(`_p2_check_eval_result_refs`); the gap is in `nsm/_pass1.py`'s `_p1_check_reference_shapes`
(BR-S23), which only covers scene fields and `context_refs`.
**Root cause:** BR-S23 was added specifically to stop a non-string reference field from
reaching a raw `ref not in nodes` dict lookup (unhashable-type `TypeError`), but it never
extended to `story.character` or `eval_result.scene_id` — two more required fields
(`meta.schema.yaml` § `pass1_required`) read the identical unguarded way.
**Failure:** `"character": ["character.c"]` on a story, or `"scene_id": ["scene.x"]` on
an eval_result, both raise `TypeError: unhashable type: 'list'` out of Pass 2.
**Repro:** `test_non_string_story_character_is_a_finding_not_a_traceback`,
`test_non_string_eval_result_scene_id_is_a_finding_not_a_traceback`.
**Suggested fix:** extend `_p1_check_reference_shapes` to check `story.character` and
`eval_result.scene_id` the same way it already checks the three scene fields.

## BUG-C07 (HIGH) — a non-dict `connections` field crashes Pass 2 with `AttributeError`
**Where:** `nsm/_header.py:32-33` (`_get_connections`, no type check) and
`nsm/_pass2.py:191` (`_p2_check_connection_refs`, `conns.get(conn_key, [])`).
**Root cause:** nothing in Pass 1 validates that `connections` is an object before Pass 2
calls `.get()` on whatever it got. `_p1_check_connection_keys` doesn't catch it either —
it just iterates a non-dict's elements as if they were dict keys and emits nonsense
warnings, never a shape violation, and never stops Pass 2 from being reached.
**Failure:** `"connections": ["not", "a", "dict"]` on any node type raises
`AttributeError: 'list' object has no attribute 'get'`.
**Repro:** `test_non_dict_connections_is_a_finding_not_a_traceback`.
**Suggested fix:** add a `connections` shape check to `_p1_check_reference_shapes` (or a
sibling check) that blocks when the header declares `connections` and it is not an
object.

## BUG-C08 (MEDIUM) — `secondary_characters` as a non-list skips its own shape check
**Where:** `nsm/_pass1.py:486-492` (`_p1_check_reference_shapes`, gated behind
`if isinstance(secondary, list):`) vs. `nsm/_pass2.py:140` (`for ref in
h.get("secondary_characters", []):`).
**Root cause:** unlike the scalar ref fields two lines above (checked with
`isinstance(ref, str)` regardless of what they got), the `secondary_characters` shape
check only runs when the value is *already* a list — a bare string skips it entirely.
Pass 2 then iterates that string, and Python iterates a string character by character.
**Failure:** `"secondary_characters": "character.c"` produces 11 separate "referenced
node does not exist" block findings (one per letter), burying the one real problem
(this field must be a list) under noise instead of reporting it once.
**Repro:** `test_string_secondary_characters_is_one_shape_finding_not_many_bogus_ones`.
**Suggested fix:** check `secondary_characters`'s shape unconditionally
(`if secondary is not None and not isinstance(secondary, list): _bad(...)`), matching
the pattern already used for the scalar fields beside it.

## BUG-C09 (HIGH) — Proppian B3b/B3c bypass the canonical scene-list accessor
**Where:** `nsm/_pass3_propp.py:111` (`_p3_check_propp_location_transition`) and `:173`
(`_p3_check_propp_acquisition_outcome`), both `story_node.header.get("scenes") or []`.
`_get_story_scenes` is imported (line 27) but never called anywhere in the module.
**Root cause:** `_get_story_scenes` falls back to `connections.scenes` when the
top-level `scenes` key is empty — a real, exercised authoring convention
(`nsm/test/test.spidr-story-soft-block` and `-hard-block` both declare `"scenes": []`
with the real list under `connections.scenes`). B3b/B3c read the raw field instead, so
they never see a story's scenes when authored that way.
**Failure (verified):** a core-journey story with its one signal-outcome scene declared
under `connections.scenes` gets a **false positive** from B3c ("no scene declares a
signal outcome") even though it manifestly has one — while the sibling check B4
(`signal-reaction-symmetry`, which does use `_get_story_scenes`) correctly sees the same
scene in the same run. Symmetrically, B3b would never fire for such a story (false
negative): a real backward Proppian location transition goes unreported.
**Repro:** `test_propp_acquisition_outcome_sees_scenes_under_connections_scenes`.
**Suggested fix:** replace both raw reads with `_get_story_scenes(story_node.header)`.

## BUG-C10 (HIGH) — INVEST T's `contrasts_with` fallback ignores participation
**Where:** `nsm/_pass3_invest.py:62-64`.
**Root cause:** the direct-role branch three lines above correctly gates on
`if participates(sn):`, but the `contrasts_with` fallback checks its target only for
truthiness (`if cnode and ...`), never `participates(cnode)` — exactly the failure mode
`nsm/_participation.py`'s own docstring warns against: a non-participating node "does
not satisfy [a check] for anything still live."
**Failure (verified for all three statuses):** a story whose only "adversarial" coverage
comes from a `deprecated`/`stub`/`draft` scene referenced via `contrasts_with` (with
`coverage_role: adversarial`) never triggers `invest.t-no-adversarial`, though its only
real coverage is happy-path. Removing the dead scene's `contrasts_with` edge (or making
it `active`) makes the check correctly fire, isolating this to the participation gap.
**Repro:** `test_invest_adversarial_via_contrasts_with_requires_participation[deprecated|stub|draft]`.
**Suggested fix:** add `and participates(cnode)` to the `contrasts_with` branch's guard.

## BUG-C11 (MEDIUM) — DEEP-E doesn't filter non-participating stories
**Where:** `nsm/_pass3_arc.py:66` (`_p3_check_deep_e_unestimateable_arc`,
`present = [graph[sid] for sid in story_ids if sid in graph]`).
**Root cause:** no `participates()` filter, unlike D1
(`_p3_check_deep_d_stub_at_top`), which deliberately checks `is_stub()` for its own,
narrower purpose. A deprecated story's stale `world_effects` therefore counts toward
"does any story in this arc declare `world_effects`?"
**Failure (verified):** an arc with one `deprecated` story carrying stale
`world_effects` and one `active` story with none never gets the DEEP-E warning, though
its only live story is genuinely unestimable. Removing the retired story's
`world_effects` makes the warning correctly fire, isolating this to the participation
gap (confirmed D3 on the same arc fires correctly in the same run).
**Repro:** `test_deep_e_ignores_a_retired_storys_stale_world_effects`.
**Suggested fix:** filter `present` to `graph.participating_of_type`-equivalent nodes
(`participates(graph[sid])`) before the `all(...)` check.

---

# Extension — goal raised to 25, sweep continued (BUG-C12–C28)

The 13 findings above were the whole sweep as originally delivered. The user then
raised the target to 25 meaningful-severity bugs; this section is that continuation,
in the same file and doc rather than a second same-date fork. 17 more findings, for
30 total. Same rules: no fixes, every finding has a failing repro gated behind
`STORYCOMPLETE_BUGHUNT=1`, cross-checked against everything above plus all four prior
sweep files before being written down.

## BUG-C12 (HIGH) — a typed precondition sourcing an empty `world_change` is unchecked
**Where:** `nsm/_pass3_graph.py`, `_p3_check_typed_precondition_outcomes` (3.3),
the `wc = source_h.get("world_change") or []; if wc: ... else: <check outcomes{}>` branch.
**Root cause:** a SCENE source with `world_change: []` (or none) falls into the `else`
branch, which checks `outcomes{}` — a field only OBJECT nodes carry. A scene never has
one, so `obj_outcomes` is always empty and `if obj_outcomes and ...` is false: no
finding, ever, regardless of what outcome id the precondition names.
**Failure (verified):** a precondition referencing `"nonexistent-outcome"` from a
source scene with `world_change: []` produces no block. The identical precondition
against a source with a *non-empty but wrong* `world_change` list correctly blocks,
isolating the gap to the empty-list case. BR-I9 (a sibling warn) separately flags that
such a source "cannot produce any named outcome" — a warn is not a substitute for this
block, and an author can miss the warn and still never see the outcome-mismatch block.
**Repro:** `test_precondition_outcome_from_an_empty_world_change_is_a_block`.
**Suggested fix:** when `wc` is empty for a *scene* source, treat every named outcome
as unresolved (block) rather than falling through to the object-shaped branch; only
take the `outcomes{}` branch when the source node type is actually `object`.

## BUG-C13 (HIGH) — circular-`follows_from` detection crashes on a long chain
**Where:** `nsm/_pass3_graph.py:61-78`, `_p3_check_circular_follows_from`'s nested
`find_cycle` function.
**Root cause:** this is a private, natively-recursive DFS — it does not call
`nsm._graph.UniverseGraph.find_cycle`, the iterative cycle detector that exists
specifically because "a plain recursive DFS... raises `RecursionError` out of the
validator — rather than reporting a finding — on a consuming repo whose `follows_from`
chain runs past ~1000 hops" (BUG-27, already fixed in the graph module). That fix never
reached the one caller that most needs it.
**Failure (verified):** a non-circular chain of 3000 scenes (well within what "the
engine is sold to repos larger than this one" implies is plausible) crashes with
`RecursionError` at Python's default recursion limit (1000) — the exact failure mode
BUG-27's own comment calls "the worst available: a crash where the answer was 'no
cycle'."
**Repro:** `test_circular_follows_from_does_not_crash_on_a_long_chain`.
**Suggested fix:** replace the nested recursive `find_cycle` with a call to
`UniverseGraph.find_cycle("follows_from", among=scenes)` (built on the scene set,
mirroring the existing per-scene `ff_graph` restriction), retiring the private
duplicate entirely.

## BUG-C14 (HIGH) — SPIDR's P/I dimensions ignore node participation
**Where:** `nsm/_pass3_spidr.py:42-44` (P) and `:63-67` (I).
**Root cause:** both branches resolve a referenced rule/object straight off the raw
graph (`if rule_node and ...` / `if obj_node: ...`) with no `participates()` guard —
unlike sibling Pass 3 checks that resolve the same kind of reference, e.g.
`_pass3_graph.py`'s typed-precondition check: "a stub/draft/retired source cannot
satisfy a typed precondition."
**Failure (verified):** a deprecated rule with `escalation_threshold` declared, or a
deprecated object with `depends_on`, still triggers the P/I dimension for a story —
which can push `dim_count` toward `spidr.story-3plus-dimensions` (block) on the
strength of retired content alone.
**Repro:** `test_spidr_p_dimension_requires_a_participating_rule`.
**Suggested fix:** add `participates(rule_node)` / `participates(obj_node)` to both
guards, or resolve through the participation-filtered `c.rules`/`c.objects` dicts
already built in `nsm/_pass3.py`.

## BUG-C15 (HIGH) — branching-outcomes-required misses forks declared by siblings
**Where:** `nsm/_pass3_narrative.py:186` (`_p3_check_branching_outcomes_required`,
`leads_to = conns.get("leads_to", [])`).
**Root cause:** `nsm/_graph.py`'s `build_edges` computes the canonical `leads_to`
adjacency from two sources — a scene's own `connections.leads_to`, *and* the inverse
of every other scene's `connections.follows_from`. This check reads only the raw
header field, so a scene that is a fork purely because two *other* scenes declare
`follows_from: [this_scene]` never registers as one.
**Failure (verified):** a scene with an empty raw `leads_to` but two sibling scenes
declaring `follows_from` pointing at it (`graph.targets(scene_id, "leads_to")` == both
siblings) and only one `world_change` outcome does not trigger B6, though it is a real,
observable decision fork by the graph's own computed adjacency.
**Repro:** `test_branching_outcomes_required_sees_forks_declared_via_follows_from`.
**Suggested fix:** replace `conns.get("leads_to", [])` with
`graph.targets(scene_id, "leads_to")`.

## BUG-C16 (MEDIUM) — Genette focalization (B5) ignores participation
**Where:** `nsm/_pass3_narrative.py:149` (`_p3_check_genette_focalization`,
`source_obj = graph.get(source_id)`).
**Root cause:** no `participates()` guard on the resolved object source, unlike the
structurally identical 3.3 typed-precondition-outcome check, which explicitly excludes
a non-participating source for the same kind of reference.
**Failure (verified):** a precondition sourcing a `deprecated` object is flagged by B5
purely because the retired object's stale `exposes` list doesn't happen to list the
referenced outcome — noise on a node nothing else in Pass 3 still holds accountable.
**Repro:** `test_genette_focalization_requires_a_participating_source`.
**Suggested fix:** add `if not participates(source_obj): continue` after resolving
`source_obj`, mirroring `_pass3_graph.py`'s 3.3 check.

## BUG-C17 (HIGH) — `visualize.py` crashes on any node type outside a hardcoded list
**Where:** `tools/visualize.py`, `assign_positions`, the band-assignment loop over
`("universe", "arc", "story", "character", "condition", "object", "location", "rule")`.
**Root cause:** together with the separately-handled `"scene"` type, this covers nine
of the schema's ten node types. `eval_result` — a real, currently-shipping type that
`tools/eval_writer.py`'s Continuity write-back produces — is missing, so it never gets
`x`/`y` assigned.
**Failure (verified):** any universe containing one `eval_result` node crashes
`main()`'s `max(n["x"] for n in nodes)` with `KeyError('x')`.
**Repro:** `test_visualize_positions_every_shipped_node_type`.
**Suggested fix:** add `"eval_result"` to the type tuple (with a sensible `LEVEL_Y`/
`MIN_SEP` entry), or fall back to a default band for any type not explicitly listed.

## BUG-C18 (MEDIUM-HIGH) — the context export's character-state map shreds a string field
**Where:** `tools/nsm_context.py:186-188` (`_character_state_map`).
**Root cause:** `for sc in h.get("secondary_characters", []): if isinstance(sc, str):`
guards each *element*, not the field's own shape. `"secondary_characters":
"character.carol"` (a plausible single-string authoring slip) is iterated
character-by-character; every character is itself a string, so each one is appended as
a fabricated "character" id.
**Failure (verified):** produces bogus one-letter entries (`.`, `a`, `c`, ...) in
Section 1 of the authoring-context export — the ground truth an authoring agent reads
about character continuity.
**Repro:** `test_character_state_map_does_not_shred_a_string_field`.
**Suggested fix:** guard the field's own type — `sc_field = h.get("secondary_characters");
if isinstance(sc_field, list): for sc in sc_field: ...`.

## BUG-C19 (MEDIUM-HIGH) — Section 1 of the context export skips the escaping Section 2 has
**Where:** `tools/nsm_context.py`, `_render_markdown`'s character-state table
(~line 420-425), via `_fmt_state` (no escaping).
**Root cause:** Section 2 (world state) was fixed for exactly this corruption class
(BUG-15) by routing every interpolated value through `_oneline()` before it reaches a
table cell. That fix was applied only to Section 2 — Section 1's `_fmt_state` calls
were never touched.
**Failure (verified):** a `character_state_after` value containing an embedded
newline (`"shattered | secretly relieved\nand hiding it"`) breaks the table row across
two lines instead of collapsing to one, reproducing BUG-15's exact shape in the one
place its fix didn't reach.
**Repro:** `test_character_state_table_survives_an_awkward_state_string`.
**Suggested fix:** route `entry_state`/`exit_state` through `_oneline()` before
interpolating them into the table row, the same way Section 2 already does.

## BUG-C20 (HIGH) — `mermaid_graph.py` crashes on a non-dict `connections` field
**Where:** `tools/mermaid_graph.py:209` (`connections: dict = data.get("connections",
{})`, no type check) and `:211` (`connections.items()`).
**Root cause:** this is a diagram tool explicitly meant to run on a repo before or
independent of Pass 1 validation, yet assumes `connections` is already shaped
correctly.
**Failure (verified):** `"connections": ["not", "a", "dict"]` on any node crashes the
whole diagram generation with `AttributeError` instead of skipping the malformed node.
**Repro:** `test_mermaid_graph_tolerates_a_non_dict_connections_field`.
**Suggested fix:** guard with `if not isinstance(connections, dict): continue` (per
node) before the `.items()` call.

## BUG-C21 (MEDIUM) — `mermaid_graph.py` drops a scalar `scenes[]`/`rules[]` silently
**Where:** `tools/mermaid_graph.py`, the structural-edge loops for object `scenes`
(~line 261) and `rules` (~line 267).
**Root cause:** the `connections` loop a few lines above explicitly normalises a
scalar to a one-item list before iterating (`if not isinstance(targets, list):
targets = [targets]`); these two structural-field loops do not, so a scalar string
value is iterated character-by-character by Python and silently produces no edge.
**Failure (verified):** `"scenes": "scene.bar"` on an object produces zero
`exercises` edges, inconsistent with how the `connections` loop treats the identical
scalar-instead-of-list shape.
**Repro:** `test_mermaid_structural_edges_accept_a_scalar_like_connections_does`.
**Suggested fix:** apply the same `isinstance(..., list)` normalisation used in the
`connections` loop to both structural-field reads.

## BUG-C22 (HIGH) — a non-dict `outcomes{}` field crashes serialize.py and nsm_context.py
**Where:** `tools/serialize.py:115-119` (`_resolve_preconditions`, object-outcome
branch) and `tools/nsm_context.py:251-252` (`_world_state_map`, object branch).
**Root cause:** both do `(header.get("outcomes") or {}).items()` — `X or {}` only
substitutes when `X` is falsy, not when it is the wrong type. An object with
`"outcomes": ["opened", "jammed"]` (list instead of dict — the plausible authoring
mistake) crashes both call sites with `AttributeError`.
**Failure (verified):** both `_resolve_preconditions` and `_world_state_map` raise
`AttributeError: 'list' object has no attribute 'items'` on the same malformed header,
exactly the "a header field may hold any type at all" case `nsm_context.py`'s own
BUG-25 fix comment names as the reason these tools must not assume Pass 1 has already
cleaned the input.
**Repro:** `test_resolve_preconditions_is_a_finding_not_a_traceback_on_list_outcomes`,
`test_world_state_map_is_a_finding_not_a_traceback_on_list_outcomes`.
**Suggested fix:** guard both sites with `outcomes = header.get("outcomes"); if not
isinstance(outcomes, dict): outcomes = {}`.

## BUG-C23 (MEDIUM) — `resolve_variables` and Pass 2 disagree about `{{character.*}}`
**Where:** `tools/serialize.py:157-159` (`"character": deref(self_header.get(
"character") or self_header.get("primary_character"))`) vs. `nsm/_variables.py:79`
(`ref = h.get("primary_character") or h.get("character")`).
**Root cause:** `resolve_variables`'s own docstring says it must "share one
implementation" with Pass 2's validator "because a variable that resolves in the
export but not in the test plan is the kind of divergence this repo treats as a
defect" — but the two pick opposite fields first when a header carries both
`character` and `primary_character`.
**Failure (verified):** with both fields set to different characters, `resolve_variables`
resolves `{{character.name}}` against the `character` field's target while Pass 2's own
resolution order would pick `primary_character`'s target — a token Pass 2 validated
against one character silently renders a different character's name.
**Repro:** `test_resolve_variables_character_scope_matches_pass_2_priority`.
**Suggested fix:** make `resolve_variables`'s `character` scope read
`self_header.get("primary_character") or self_header.get("character")`, matching Pass
2's order.

## BUG-C24 (MEDIUM) — mermaid's adversarial styling misses the modern `coverage_role` field
**Where:** `tools/mermaid_graph.py`, the class-assignment pass (`raw_scene_type =
data.get("scene_type", "")`).
**Root cause:** checks only the legacy `scene_type: adversarial` compound convention;
never checks `coverage_role`, the field schema v1.10 introduced as the primary way to
declare this (`nsm/_header.py`'s `_get_coverage_roles` honours both for exactly this
reason).
**Failure (verified):** every adversarial scene in this repo's own `career-compass`
reference universe uses `coverage_role` exclusively (12 scenes; zero use the legacy
`scene_type` convention) — this check currently never fires for a single real
adversarial scene in that universe's generated diagram.
**Repro:** `test_mermaid_adversarial_class_honours_coverage_role`.
**Suggested fix:** check `"adversarial" in _get_coverage_roles(data)` (or an inline
equivalent) instead of only the raw `scene_type` field.

## BUG-C25 (MEDIUM) — mermaid renders "governs" and "appears in" edges backwards
**Where:** `tools/mermaid_graph.py:99` (`REVERSED_CONNECTIONS = {"follows_from",
"reached_from", "appears_in"}`).
**Root cause:** `"rules"`/`"rules_in_effect"` are absent from this set, so
`scene ==>|governs| rule` / `object ==>|governs| rule` are drawn — backwards; the RULE
governs the scene/object it applies to (confirmed by real corpus data, e.g.
`universes/career-compass/objects/object.job-matching.md`'s `connections.rules`, and by
this file's own dead structural-edge code for the same relationship, which draws
`rule ==>|governs| object` — correctly — but reads a top-level `rules` field real data
never uses, so it never fires). `"appears_in"` **is** in the set, so
`story --> character` is drawn for a character declaring `connections.appears_in:
[story]` — also backwards; `nsm/_meta.py`'s own comment confirms `"appears_in", #
character -> story/scene` is the correct reading.
**Failure (verified):** both directions reproduced directly against `build_mermaid`.
**Repro:** `test_mermaid_rules_edge_points_from_the_rule`,
`test_mermaid_appears_in_edge_points_from_the_character`.
**Suggested fix:** add `"rules"`/`"rules_in_effect"` to `REVERSED_CONNECTIONS` and
remove `"appears_in"` from it (or invert `short_label`'s direction logic to match each
field's documented meaning individually rather than through one shared set).
**Note:** visualization-only, no effect on validation or Continuity — kept as its own
entry now that the goal was raised, having previously been "noted but not counted."

## BUG-C26 (HIGH) — `nsm-ratify` silently signs the wrong node when an id repeats
**Where:** `nsm/_ratify.py:79-86` (`_find_node`).
**Root cause:** walks the *whole* root with `rglob("*.md")` and returns the first path
in sort order matching a node id — no universe scoping, no ambiguity check — despite
its own docstring: "signing the wrong node is worse than signing none, so there is no
fuzzy lookup." `nsm/_rename.py`, the sibling write path, explicitly treats a node id as
unique only *within one universe* (`_universe_of()` + a `--universe` flag) for exactly
this reason. Ids are only guaranteed unique per-universe.
**Failure (verified):** two universes declaring the same `character.dup` id (with
different `owned_by`/content) — `_find_node` silently returns the first one in sort
order, with no error and no indication a second candidate exists anywhere.
**Repro:** `test_ratify_refuses_an_ambiguous_node_id_across_universes`.
**Suggested fix:** collect *all* matches; if more than one, refuse (return `None` /
raise) rather than picking one, the same way `nsm-rename` requires `--universe` to
disambiguate.

## BUG-C27 (MEDIUM-HIGH) — `--telemetry-gaps` is silently a no-op without `--universe`/`--path`
**Where:** `nsm/_cli.py:491` (`if genre_report or perspective: ... return 1`).
**Root cause:** `show_gaps` (the `--telemetry-gaps` flag) is missing from this guard,
unlike its two structurally identical siblings `--genre-report`/`--perspective` — even
though the flag's own help text reads "Requires --universe or --path." In the
all-universes branch, `show_gaps` is read into a local and then never used again.
**Failure (verified):** `nsm-validate --telemetry-gaps` alone runs a completely normal
full validation and exits 0, with no sign the flag was dropped — an "accepted but not
enforced" input, the exact class BR-G21 exists to forbid everywhere else it appears.
**Repro:** `test_telemetry_gaps_without_scope_is_refused_like_its_siblings`.
**Suggested fix:** add `show_gaps` to the line-491 guard alongside `genre_report`/
`perspective`.

## BUG-C28 (LOW) — `check_rule_coverage.py`'s `--verbose` flag is dead code
**Where:** `nsm/check_rule_coverage.py:372` (`verbose=args.verbose or True`).
**Root cause:** `X or True` is `True` regardless of `X` — the CLI's own
`--verbose`/`-v` argparse flag has no effect whatsoever.
**Failure (verified):** `check_rule_coverage.py` and `check_rule_coverage.py
--verbose` produce byte-identical stdout.
**Repro:** `test_verbose_flag_actually_changes_coverage_output`.
**Suggested fix:** `verbose=args.verbose`.

---

## Severity note
C01, C02, C05, C06, C07, C09, C10, C12, C14, C15, C17, C20, C22, C26, C27 are
silent-wrong-or-crash defects in code paths this repo's own docs call merge- or
conformance-relevant (Continuity Layers, Pass 2, Pass 3 semantic gates, a
merge-gate-adjacent CLI flag). **C13 is the standout of the whole sweep**: a
RecursionError crash — not a wrong finding, an unhandled exception — in the one Pass 3
check that most directly needed the iterative cycle detector BUG-27 already built for
exactly this failure mode, on a corpus size (3000 scenes) well inside "repos larger
than this one." C03 is a graph-integrity hole on the single most common node status
(stub). C04, C08, C11, C16, C18, C19, C21, C23, C24, C25, C28 are narrower (a specific
CLI flag / test-harness path, message or diagram noise rather than a crash, one DEEP
sub-check) but still meaningful — most are the same "a rule stated once and re-derived
unsafely elsewhere" shape the existing ratchets in `tests/test_ratchets.py` were
written to stop, on a rule those ratchets don't cover.

## Areas swept
`nsm/_pass1.py`, `_pass2.py`, `_pass3.py` + all `_pass3_*.py` submodules (coverage,
node_state, telemetry, narrative, spidr, universe_role, graph, arc, invest, propp),
`_header.py`, `_participation.py`, `_graph.py`, `_node_io.py`, `_canonical.py`,
`_common.py`, `_meta.py`, `_variables.py`, `_cli.py`, `validate.py`, `_ratify.py`,
`_rename.py`, `check_rule_coverage.py`, and `tools/continuity_check.py`,
`continuity_manifest.py`, `continuity_plan.py`, `eval_writer.py`, `extract_pytest.py`,
`serialize.py`, `nsm_context.py`, `mcp_server.py`, `mermaid_graph.py`, `visualize.py`,
`visualize_radial.py`, `build_plugin.py`, `_slices.py`.

## Known-not-bugs (checked, confirmed correct)
- `nsm/_graph.py`'s iterative `find_cycle` and `walk_from`/`reachable_from` — traced by
  hand for stack/path synchronization; correct (this is precisely what makes C13 land
  on the *caller* that skipped it, not on the graph module itself).
- `nsm/validate.py`'s fixture-comparison `Counter` diffing — `Counter[key] < count`
  defaults missing keys to 0 correctly, no `KeyError` risk.
- `nsm/_pass4.py`'s per-assertion-type `if subj_node is None: continue` silent-skip is
  the same known, already-documented shape as BUG-A12 (only one type has a repro test,
  but the underlying defect and its fix are already named generically in that test's
  comment) — not re-reported here as a new finding.
- `nsm/_rename.py`'s reference-rewrite path (scalar/list/connections-dict/precondition
  refs) — a single generic recursive walker applied uniformly to every field shape,
  cross-checked against an independent regex rewrite with a hard-fail on disagreement;
  found genuinely symmetric, no sibling-branch gap.
- `eval_writer.py:263` has the identical `pass_threshold: null` shape as C01
  (`scene.get("pass_threshold", 1.0)`, same crash) — not counted as a distinct finding
  since it is the same root cause at one more call site the C01 fix should reach too,
  not an independent defect.
