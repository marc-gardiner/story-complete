#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — Pass 3: Semantic graph.

run_pass3 partitions non-stub nodes by type and dispatches to check helpers.
Each helper is defined in a focused sub-module:

  _pass3_graph.py     — 3.1 circular, 3.2 contradictions, 3.3 typed preconditions,
                         3.4 orphaned preconditions, 3.10 cross-story coherence,
                         I13 condition satisfiability
  _pass3_node_state.py — I14 character state completeness, I15 emotional arc,
                         I16 emotional vocabulary, C3 contrasts_with shared elements,
                         C4 parallel/follows_from coexistence
  _pass3_coverage.py  — 3.5 object, 3.6 character, 3.7 rule coverage
  _pass3_invest.py    — 3.8 INVEST gate
  _pass3_spidr.py     — 3.9 SPIDR decomposition gate
  _pass3_propp.py     — B3/B3b/B3c Proppian narrative structure
  _pass3_narrative.py — B1 Greimas actant, B2 Greimas mitigation,
                         B4 signal-reaction symmetry, B5 Genette focalization,
                         B6 branching outcomes
  _pass3_telemetry.py — T1 unregistered event, T2 success-criteria unregistered,
                         T3 unobservable outcome, T4 coverage report
  _pass3_arc.py       — D1 deep.d-stub-at-top, D2 deep.e-unestimateable-arc,
                         D3 deep.p-no-ordering
"""

from typing import Optional

from ._node_io import Issue, NodeFile
from ._participation import participates, participating, is_unauthored
from ._graph import UniverseGraph
from ._common import _apply_genre_override, _get_story_scenes, gate_severity

from ._pass3_graph import (
    _p3_check_circular_follows_from,
    _p3_check_unresolved_contradictions,
    _p3_check_story_entry_conditions,
    _p3_check_typed_precondition_outcomes,
    _p3_check_orphaned_preconditions,
    _p3_check_cross_story_coherence,
    _p3_check_decision_log_missing,
    _p3_check_spec_root_cause,
    _p3_check_stale_eval,
    _p3_check_milestone_forward_coherence,
    _p3_check_milestone_boundary_report,
    _p3_check_qus_conflict_free_candidate,
    _p3_check_world_change_on_typed_source,
    _p3_check_story_has_threshold_scene,
    _p3_check_story_has_resolution_scene,
    _p3_check_interlude_at_boundaries,
    _p3_check_condition_satisfiability,
)
from ._pass3_node_state import (
    _p3_check_character_state_completeness,
    _p3_check_emotional_arc_has_character_state,
    _p3_check_emotional_vocabulary,
    _p3_check_contrasts_with_shared_elements,
    _p3_check_parallel_follows_from_coexist,
)
from ._pass3_coverage import (
    _p3_check_object_coverage,
    _p3_check_character_coverage,
    _p3_check_rule_coverage,
    _p3_check_object_adversarial_coverage,
)
from ._pass3_invest import _p3_check_invest
from ._pass3_spidr import _p3_check_spidr
from ._pass3_propp import (
    _p3_check_propp_sequence,
    _p3_check_propp_location_transition,
    _p3_check_propp_acquisition_outcome,
)
from ._pass3_narrative import (
    _p3_check_greimas_undeclared_actant_role,
    _p3_check_greimas_opponent_mitigation,
    _p3_check_signal_reaction_symmetry,
    _p3_check_genette_focalization,
    _p3_check_branching_outcomes_required,
)
from ._pass3_telemetry import _p3_check_telemetry
from ._pass3_arc import (
    _p3_check_deep_d_stub_at_top,
    _p3_check_deep_e_unestimateable_arc,
    _p3_check_deep_p_no_ordering,
)
from ._pass3_universe_role import _p3_check_universe_role_contract


def _stub_tainted_story_ids(nodes: dict[str, NodeFile]) -> set[str]:
    """Story IDs whose scenes[] directly references a stub or draft scene.

    These stories are deferred from Pass 3 semantic checks (their scene
    chain is not yet fully authored) — but the rest of the universe is
    still validated. This is per-story deferral, not a universe-wide skip.
    """
    tainted: set[str] = set()
    for node in nodes.values():
        if node.node_type != "story":
            continue
        for ref in _get_story_scenes(node.header):
            if is_unauthored(nodes.get(ref)):
                tainted.add(node.node_id)
                break
    return tainted


class _Ctx:
    """Everything a Pass 3 check may need: node partitions and resolved
    genre-override severities. Built once per run; rows in PASS3_CHECKS pull
    the slices they want."""
    __slots__ = (
        # No raw node dict. Checks receive `graph`, which answers lookups the same way
        # but also knows what participates — so a check cannot quietly operate on a
        # partition it did not ask for. That was the BR-DP1 failure: 25 of these 40
        # checks were handed the unpartitioned dict and each re-filtered on its own.
        "graph",
        "scenes", "stories", "objects", "characters", "rules", "arcs",
        "conditions", "has_active_stories", "genre", "genre_rule_ids",
        "coherence_model", "universe_role", "ov_contradicts", "ov_precond",
        "ov_adversarial", "ov_propp", "ov_propp_loc", "ov_propp_acq",
        "ov_branching", "ov_invest_i", "ov_happy_path", "ov_telemetry",
    )


# ─── The Pass 3 check registry ───────────────────────────────────────────────
#
# One row per check: (name, fixtures that exercise it, genre_gated, invoke).
# run_pass3 iterates this table in order — the table IS the pass. Adding a
# check is one function in a sub-module plus one row here plus one fixture;
# tests/test_check_registry.py fails if a row names a fixture that does not
# exist, so the wiring cannot silently outrun the regression corpus.
#
# Row order is load-bearing: fixtures and the JSON output assert issues in
# emission order. Append genre-gated rows at the end (they only run for full
# universes with a declared genre — inline fixtures without a universe node
# would otherwise false-positive on test scaffolding).

PASS3_CHECKS: tuple[tuple[str, tuple[str, ...], bool, object], ...] = (
    ("circular-follows-from", ("test.circular-follows-from",), False,
     lambda c, i: _p3_check_circular_follows_from(c.scenes, i)),
    # Every participating story, not `c.stories`: that set drops stories deferred for
    # an unauthored scene, and a follows_from loop is wrong however finished the
    # scenes inside it are (BR-I2).
    ("circular-follows-from-stories", ("test.circular-story-follows-from",), False,
     lambda c, i: _p3_check_circular_follows_from(c.graph.participating_of_type("story"), i)),
    ("unresolved-contradictions", ("test.unresolved-contradiction",), False,
     lambda c, i: _p3_check_unresolved_contradictions(c.scenes, c.ov_contradicts, i)),
    ("typed-precondition-outcomes",
     ("test.world-change-outcome-mismatch", "test.world-change-outcome-resolvable",
      "test.object-outcomes-precondition-fail", "test.object-outcomes-precondition-pass"), False,
     lambda c, i: _p3_check_typed_precondition_outcomes(c.graph, c.scenes, c.ov_precond, i)),
    ("orphaned-preconditions",
     ("test.orphaned-precondition", "test.cross-story-precondition-resolvable",
      "test.cross-story-precondition-undeclared",
      "test.cross-story-precondition-episodic",
      "test.deprecated-scene-in-active-story"), False,
     lambda c, i: _p3_check_orphaned_preconditions(c.graph, c.stories, c.ov_precond,
                                                   c.coherence_model, i)),
    ("story-entry-conditions", ("test.story-entry-condition-unresolved",), False,
     lambda c, i: _p3_check_story_entry_conditions(c.graph, c.stories, c.ov_precond, i)),
    ("object-coverage", ("test.object-without-scene",), False,
     lambda c, i: _p3_check_object_coverage(c.graph, c.objects, c.has_active_stories, i)),
    ("character-coverage", ("test.character-without-story",), False,
     lambda c, i: _p3_check_character_coverage(c.scenes, c.stories, c.characters, i)),
    ("rule-coverage", ("test.rule-without-scene",), False,
     lambda c, i: _p3_check_rule_coverage(c.scenes, c.rules, c.genre_rule_ids, i)),
    ("invest",
     ("test.invest-i-dependent", "test.invest-s-oversized", "test.invest-t-no-adversarial",
      "test.invest-v-no-happy-path", "test.invest-e-no-scenes",
      "test.invest-e-no-world-effects-absent", "test.coverage-role-invest"), False,
     lambda c, i: _p3_check_invest(c.graph, c.stories, c.ov_adversarial, i,
                                   c.ov_invest_i, c.genre,
                                   override_happy_path=c.ov_happy_path)),
    ("spidr",
     ("test.spidr-d-many-preconditions", "test.spidr-p-multiple-paths",
      "test.spidr-r-quantitative", "test.spidr-story-hard-block",
      "test.spidr-story-soft-block"), False,
     lambda c, i: _p3_check_spidr(c.graph, c.stories, i)),
    ("cross-story-coherence",
     ("test.cross-story-closed-entry", "test.cross-story-episodic-suppress",
      "test.cross-story-unreachable"), False,
     lambda c, i: _p3_check_cross_story_coherence(c.graph, c.stories, c.coherence_model, i)),
    ("propp-sequence", ("test.propp-sequence-violation",), False,
     lambda c, i: _p3_check_propp_sequence(c.stories, c.ov_propp, i)),
    ("propp-location-transition", ("test.propp-location-transition-violation",), False,
     lambda c, i: _p3_check_propp_location_transition(c.graph, c.stories, c.ov_propp_loc, i)),
    ("propp-acquisition-outcome", ("test.propp-acquisition-outcome-required",), False,
     lambda c, i: _p3_check_propp_acquisition_outcome(c.graph, c.stories, c.ov_propp_acq, i)),
    ("greimas-undeclared-actant-role", ("test.greimas-undeclared-actant-role",), False,
     lambda c, i: _p3_check_greimas_undeclared_actant_role(c.graph, c.stories, c.rules, i)),
    ("greimas-opponent-mitigation", ("test.greimas-opponent-no-mitigation",), False,
     lambda c, i: _p3_check_greimas_opponent_mitigation(c.rules, i)),
    ("signal-reaction-symmetry", ("test.signal-reaction-asymmetry",), False,
     lambda c, i: _p3_check_signal_reaction_symmetry(c.graph, c.stories, i)),
    ("genette-focalization", ("test.genette-focalization-violation",), False,
     lambda c, i: _p3_check_genette_focalization(c.graph, c.scenes, i)),
    ("branching-outcomes-required", ("test.branching-outcomes-required-fail",), False,
     lambda c, i: _p3_check_branching_outcomes_required(c.graph, c.scenes, c.ov_branching, i)),
    ("telemetry",
     ("test.telemetry-unregistered-event", "test.telemetry-unobservable-outcome",
      "test.telemetry-success-criteria-unregistered"), False,
     lambda c, i: _p3_check_telemetry(c.graph, c.scenes, c.stories, i, c.ov_telemetry)),
    ("deep-d-stub-at-top", ("test.deep-d-stub-at-top",), False,
     lambda c, i: _p3_check_deep_d_stub_at_top(c.arcs, c.graph, i)),
    ("deep-e-unestimateable-arc", ("test.deep-e-unestimateable-arc",), False,
     lambda c, i: _p3_check_deep_e_unestimateable_arc(c.arcs, c.graph, i)),
    ("deep-p-no-ordering", ("test.deep-p-no-ordering",), False,
     lambda c, i: _p3_check_deep_p_no_ordering(c.arcs, c.graph, i)),
    ("universe-role-contract", ("test.golden-story-complete",), False,
     lambda c, i: _p3_check_universe_role_contract(c.universe_role, c.graph, i)),
    ("decision-log-missing", ("test.decision-log-missing",), False,
     lambda c, i: _p3_check_decision_log_missing(c.stories, i)),
    ("spec-root-cause", ("test.spec-root-cause-chain",), False,
     lambda c, i: _p3_check_spec_root_cause(c.graph, i)),
    ("stale-eval", ("test.continuity-stale-eval",), False,
     lambda c, i: _p3_check_stale_eval(c.graph, i)),
    ("milestone-forward-coherence", ("test.milestone-forward-coherence",), False,
     lambda c, i: _p3_check_milestone_forward_coherence(c.graph, c.scenes, i)),
    ("milestone-boundary-report", ("test.as-of-milestone",), False,
     lambda c, i: _p3_check_milestone_boundary_report(c.graph, c.scenes, i)),
    ("qus-conflict-free-candidate", ("test.qus-conflict-candidate",), False,
     lambda c, i: _p3_check_qus_conflict_free_candidate(c.scenes, i)),
    ("world-change-on-typed-source", ("test.world-change-missing-on-source",), False,
     lambda c, i: _p3_check_world_change_on_typed_source(c.graph, c.scenes, i)),
    ("interlude-at-boundaries", ("test.interlude-at-middle",), False,
     lambda c, i: _p3_check_interlude_at_boundaries(c.graph, c.stories, i)),
    ("condition-satisfiability", ("test.condition-no-satisfied-by",), False,
     lambda c, i: _p3_check_condition_satisfiability(c.graph, c.conditions, i)),
    ("character-state-completeness", ("test.character-state-missing-after",), False,
     lambda c, i: _p3_check_character_state_completeness(c.scenes, i)),
    ("emotional-arc-has-character-state", ("test.emotional-arc-no-character-state",), False,
     lambda c, i: _p3_check_emotional_arc_has_character_state(c.graph, c.stories, i)),
    ("emotional-vocabulary", ("test.emotional-vocabulary-invalid-term",), False,
     lambda c, i: _p3_check_emotional_vocabulary(c.scenes, i)),
    ("contrasts-with-shared-elements", ("test.contrasts-with-insufficient-shared",), False,
     lambda c, i: _p3_check_contrasts_with_shared_elements(c.scenes, i)),
    ("parallel-follows-from-coexist", ("test.parallel-and-follows-from-coexist",), False,
     lambda c, i: _p3_check_parallel_follows_from_coexist(c.scenes, i)),
    ("story-has-threshold-scene", ("test.story-no-threshold-scene",), True,
     lambda c, i: _p3_check_story_has_threshold_scene(c.graph, c.stories, i)),
    ("story-has-resolution-scene", ("test.story-no-resolution-scene",), True,
     lambda c, i: _p3_check_story_has_resolution_scene(c.graph, c.stories, i)),
    ("object-adversarial-coverage", ("test.object-no-adversarial-scene",), True,
     lambda c, i: _p3_check_object_adversarial_coverage(c.scenes, c.objects, i)),
)


def run_pass3(
    nodes: dict[str, NodeFile],
    genre_overrides: Optional[dict] = None,
    genre_rule_ids: Optional[set] = None,
    coherence_model: str = "",
    genre: str = "",
    universe_role: str = "",
) -> list[Issue]:
    issues: list[Issue] = []
    c = _Ctx()

    # Which nodes Pass 3 has anything to say about — one predicate, in _participation.
    #
    # This used to be a lambda here, and the lambda was the bug: 25 of the 40 checks
    # below are handed the unpartitioned `nodes` and re-filtered on their own, so a
    # partition stated here governed 15 of them. See nsm/_participation.py.
    _deferred_stories = _stub_tainted_story_ids(nodes)
    c.graph      = UniverseGraph.build(nodes)
    c.scenes     = {nid: n for nid, n in nodes.items() if n.node_type == "scene"     and participates(n)}
    c.stories    = {nid: n for nid, n in nodes.items() if n.node_type == "story"
                    and participates(n) and nid not in _deferred_stories}
    c.objects    = {nid: n for nid, n in nodes.items() if n.node_type == "object"    and participates(n)}
    c.characters = {nid: n for nid, n in nodes.items() if n.node_type == "character" and participates(n)}
    c.rules      = {nid: n for nid, n in nodes.items() if n.node_type == "rule"      and participates(n)}
    c.arcs       = {nid: n for nid, n in nodes.items() if n.node_type == "arc"       and participates(n)}
    c.conditions = {nid: n for nid, n in nodes.items() if n.node_type == "condition" and participates(n)}

    c.has_active_stories = bool(c.stories)
    c.genre           = genre
    c.genre_rule_ids  = genre_rule_ids
    c.coherence_model = coherence_model
    c.universe_role   = universe_role

    # Resolve all genre overrides up front
    _go = genre_overrides or {}
    c.ov_contradicts = _apply_genre_override("block", _go.get("contradicts_unresolved"))
    c.ov_precond     = _apply_genre_override("block", _go.get("precondition_satisfiability"))
    # The three INVEST rules a genre profile may override take their *base* severity
    # from the gate spec, not from a literal here — a literal is a second statement
    # of the rule, and second statements drift (BR-G11).
    c.ov_adversarial = _apply_genre_override(
        gate_severity("invest.t-no-adversarial", "warn"),
        _go.get("adversarial_scene_required"),
    )
    c.ov_propp       = _apply_genre_override("block", _go.get("propp_sequence_check"))
    # Observability is opt-in per genre (ADR 0008) — default suppressed.
    c.ov_telemetry   = _apply_genre_override(
        "warn", _go.get("telemetry_binding_required", "suppressed"))
    _has_genre       = bool(genre)
    c.ov_propp_loc   = _apply_genre_override(
        "warn", _go.get("propp_location_check", "suppressed")) if _has_genre else None
    c.ov_propp_acq   = _apply_genre_override(
        "warn", _go.get("propp_acquisition_check", "suppressed")) if _has_genre else None
    c.ov_branching   = _apply_genre_override(
        "block", _go.get("branching_outcomes_required", "suppressed")) if _has_genre else None
    c.ov_invest_i    = _apply_genre_override(
        gate_severity("invest.i-dependent-story", "warn"), _go.get("invest_i_check"),
    )
    c.ov_happy_path  = _apply_genre_override(
        gate_severity("invest.v-no-happy-path", "warn"), _go.get("happy_path_required"),
    )

    for _name, _fixtures, genre_gated, invoke in PASS3_CHECKS:
        if genre_gated and not genre:
            continue
        invoke(c, issues)

    return issues
