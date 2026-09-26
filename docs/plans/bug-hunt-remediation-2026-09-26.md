# Bug-hunt remediation — 2026-09-26

> **Status: all findings UNFIXED.** Per instruction, this sweep only finds and proves —
> it does not fix. Every finding below is a failing repro gated behind
> `STORYCOMPLETE_BUGHUNT=1` in `tests/test_bughunt_repro_2026_09_26.py`. The next PR that
> fixes one un-gates its test (delete the `@bughunt` decorator) per the process in
> `tests/bughunt_gate.py`.

**Scope:** whole-repo, cross-checked against `tests/test_ratchets.py` and every prior
`tests/test_bughunt_repro*.py` (2026-07-21, 2026-08-28, 2026-09-25) first, so nothing
here restates an already-known/gated/fixed bug. `nsm/_header.py`'s milestone-comparison
family (BUG-A08/A09/A15) and `nsm/_pass2.py`'s null-status gap (BUG-A10) were confirmed
still open during this sweep but are **not** re-reported here — they are already fully
documented in `tests/test_bughunt_repro_2026_08_28.md` with their own gated repros.

**Result:** 13 findings, all verified by direct reproduction (not just code reading) —
either a raw traceback out of a merge-gate-relevant code path, or a silent wrong
answer from a semantic check. 0 fixes applied.

## How to run the repros

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_09_26.py -v   # 15 fail
    python -m pytest tests/ -q                                                            # green, 15 skipped
    python nsm/validate.py --test                                                         # 111/111, unaffected

Per fix: fail -> fix -> pass -> delete `@bughunt` from that test -> re-run
`python nsm/validate.py --test` and the module's own test file.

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

## Severity note
C01, C02, C05, C06, C07, C09, C10 are silent-wrong-or-crash defects in code paths this
repo's own docs call merge- or conformance-relevant (Continuity Layers, Pass 2, Pass 3
semantic gates). C03 is a graph-integrity hole on the single most common node status
(stub). C04, C08, C11 are narrower (a specific CLI flag / test-harness path, message
noise rather than a crash, one DEEP sub-check) but still meaningful — each is the same
"a rule stated once and re-derived unsafely elsewhere" shape the existing ratchets in
`tests/test_ratchets.py` were written to stop, on a rule those ratchets don't cover.

## Areas swept
`nsm/_pass1.py`, `_pass2.py`, `_pass3.py` + all `_pass3_*.py` submodules, `_header.py`,
`_participation.py`, `_graph.py`, `_node_io.py`, `_canonical.py`, `_common.py`,
`_meta.py`, `_variables.py`, `_cli.py`, `validate.py`, `_ratify.py`, `_rename.py`,
`check_rule_coverage.py`, and `tools/continuity_check.py`, `continuity_manifest.py`,
`continuity_plan.py`, `eval_writer.py`, `extract_pytest.py`, `serialize.py`,
`nsm_context.py`, `mcp_server.py`, `mermaid_graph.py`, `visualize.py`,
`visualize_radial.py`, `build_plugin.py`, `_slices.py`.

## Noted but not included above (lower priority / narrower blast radius)
- `tools/mermaid_graph.py` renders `rules`/`rules_in_effect` and `appears_in` connection
  edges in the reverse direction from their documented meaning ("governs" and "appears
  in" read backwards in the generated diagram) — a visualization-only defect, no effect
  on validation or Continuity. `REVERSED_CONNECTIONS` at line 99 needs `rules`/
  `rules_in_effect` removed from being drawn forward (or added to the reversed set) and
  `appears_in` removed from it.

## Known-not-bugs (checked, confirmed correct)
- `nsm/_graph.py`'s iterative `find_cycle` and `walk_from`/`reachable_from` — traced by
  hand for stack/path synchronization; correct.
- `nsm/validate.py`'s fixture-comparison `Counter` diffing — `Counter[key] < count`
  defaults missing keys to 0 correctly, no `KeyError` risk.
- `nsm/_pass4.py`'s per-assertion-type `if subj_node is None: continue` silent-skip is
  the same known, already-documented shape as BUG-A12 (only one type has a repro test,
  but the underlying defect and its fix are already named generically in that test's
  comment) — not re-reported here as a new finding.
