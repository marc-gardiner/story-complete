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

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from typing import Optional

from _node_io import Issue, NodeFile
from _common import _apply_genre_override, _get_story_scenes, gate_severity

from _pass3_graph import (
    _p3_check_circular_follows_from,
    _p3_check_unresolved_contradictions,
    _p3_check_typed_precondition_outcomes,
    _p3_check_orphaned_preconditions,
    _p3_check_cross_story_coherence,
    _p3_check_decision_log_missing,
    _p3_check_spec_root_cause,
    _p3_check_milestone_forward_coherence,
    _p3_check_milestone_boundary_report,
    _p3_check_qus_conflict_free_candidate,
    _p3_check_world_change_on_typed_source,
    _p3_check_story_has_threshold_scene,
    _p3_check_story_has_resolution_scene,
    _p3_check_interlude_at_boundaries,
    _p3_check_condition_satisfiability,
)
from _pass3_node_state import (
    _p3_check_character_state_completeness,
    _p3_check_emotional_arc_has_character_state,
    _p3_check_emotional_vocabulary,
    _p3_check_contrasts_with_shared_elements,
    _p3_check_parallel_follows_from_coexist,
)
from _pass3_coverage import (
    _p3_check_object_coverage,
    _p3_check_character_coverage,
    _p3_check_rule_coverage,
    _p3_check_object_adversarial_coverage,
)
from _pass3_invest import _p3_check_invest
from _pass3_spidr import _p3_check_spidr
from _pass3_propp import (
    _p3_check_propp_sequence,
    _p3_check_propp_location_transition,
    _p3_check_propp_acquisition_outcome,
)
from _pass3_narrative import (
    _p3_check_greimas_undeclared_actant_role,
    _p3_check_greimas_opponent_mitigation,
    _p3_check_signal_reaction_symmetry,
    _p3_check_genette_focalization,
    _p3_check_branching_outcomes_required,
)
from _pass3_telemetry import _p3_check_telemetry
from _pass3_arc import (
    _p3_check_deep_d_stub_at_top,
    _p3_check_deep_e_unestimateable_arc,
    _p3_check_deep_p_no_ordering,
)
from _pass3_universe_role import _p3_check_universe_role_contract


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
            target = nodes.get(ref)
            if target and target.header.get("status") in ("stub", "draft"):
                tainted.add(node.node_id)
                break
    return tainted


def run_pass3(
    nodes: dict[str, NodeFile],
    genre_overrides: Optional[dict] = None,
    genre_rule_ids: Optional[set] = None,
    coherence_model: str = "",
    genre: str = "",
    universe_role: str = "",
) -> list[Issue]:
    issues: list[Issue] = []

    # Partition non-stub, non-draft nodes by type
    active = lambda n: n.header.get("status") not in ("stub", "draft")
    _deferred_stories = _stub_tainted_story_ids(nodes)
    scenes     = {nid: n for nid, n in nodes.items() if n.node_type == "scene"     and active(n)}
    stories    = {nid: n for nid, n in nodes.items() if n.node_type == "story"
                  and active(n) and nid not in _deferred_stories}
    objects    = {nid: n for nid, n in nodes.items() if n.node_type == "object"    and active(n)}
    characters = {nid: n for nid, n in nodes.items() if n.node_type == "character" and active(n)}
    rules      = {nid: n for nid, n in nodes.items() if n.node_type == "rule"      and active(n)}
    arcs       = {nid: n for nid, n in nodes.items() if n.node_type == "arc"       and active(n)}
    conditions = {nid: n for nid, n in nodes.items() if n.node_type == "condition" and active(n)}

    has_active_stories = bool(stories)

    # Resolve all genre overrides up front
    _go = genre_overrides or {}
    _override_contradicts  = _apply_genre_override("block", _go.get("contradicts_unresolved"))
    _override_precond      = _apply_genre_override("block", _go.get("precondition_satisfiability"))
    # The three INVEST rules a genre profile may override take their *base* severity
    # from the gate spec, not from a literal here — a literal is a second statement
    # of the rule, and second statements drift (BR-G11).
    _override_adversarial  = _apply_genre_override(
        gate_severity("invest.t-no-adversarial", "warn"),
        _go.get("adversarial_scene_required"),
    )
    _override_propp        = _apply_genre_override("block", _go.get("propp_sequence_check"))
    _has_genre             = bool(genre)
    _propp_loc_raw         = _go.get("propp_location_check", "suppressed")
    _override_propp_loc    = _apply_genre_override("warn", _propp_loc_raw) if _has_genre else None
    _propp_acq_raw         = _go.get("propp_acquisition_check", "suppressed")
    _override_propp_acq    = _apply_genre_override("warn", _propp_acq_raw) if _has_genre else None
    _branching_raw         = _go.get("branching_outcomes_required", "suppressed")
    _override_branching    = _apply_genre_override("block", _branching_raw) if _has_genre else None
    _override_invest_i     = _apply_genre_override(
        gate_severity("invest.i-dependent-story", "warn"), _go.get("invest_i_check"),
    )
    _override_happy_path   = _apply_genre_override(
        gate_severity("invest.v-no-happy-path", "warn"), _go.get("happy_path_required"),
    )

    _p3_check_circular_follows_from(scenes, issues)
    _p3_check_unresolved_contradictions(scenes, _override_contradicts, issues)
    _p3_check_typed_precondition_outcomes(nodes, scenes, _override_precond, issues)
    _p3_check_orphaned_preconditions(nodes, stories, _override_precond, issues)
    _p3_check_object_coverage(scenes, objects, has_active_stories, issues)
    _p3_check_character_coverage(scenes, stories, characters, issues)
    _p3_check_rule_coverage(scenes, rules, genre_rule_ids, issues)
    _p3_check_invest(nodes, stories, _override_adversarial, issues, _override_invest_i, genre,
                     override_happy_path=_override_happy_path)
    _p3_check_spidr(nodes, stories, issues)
    _p3_check_cross_story_coherence(nodes, stories, coherence_model, issues)
    _p3_check_propp_sequence(stories, _override_propp, issues)
    _p3_check_propp_location_transition(nodes, stories, _override_propp_loc, issues)
    _p3_check_propp_acquisition_outcome(nodes, stories, _override_propp_acq, issues)
    _p3_check_greimas_undeclared_actant_role(nodes, stories, rules, issues)
    _p3_check_greimas_opponent_mitigation(rules, issues)
    _p3_check_signal_reaction_symmetry(nodes, stories, issues)
    _p3_check_genette_focalization(nodes, scenes, issues)
    _p3_check_branching_outcomes_required(nodes, scenes, _override_branching, issues)
    _p3_check_telemetry(nodes, scenes, stories, issues)
    _p3_check_deep_d_stub_at_top(arcs, nodes, issues)
    _p3_check_deep_e_unestimateable_arc(arcs, nodes, issues)
    _p3_check_deep_p_no_ordering(arcs, nodes, issues)
    _p3_check_universe_role_contract(universe_role, nodes, issues)
    _p3_check_decision_log_missing(stories, issues)
    _p3_check_spec_root_cause(nodes, issues)
    _p3_check_milestone_forward_coherence(nodes, scenes, issues)
    _p3_check_milestone_boundary_report(nodes, scenes, issues)
    _p3_check_qus_conflict_free_candidate(scenes, issues)
    _p3_check_world_change_on_typed_source(nodes, scenes, issues)
    _p3_check_interlude_at_boundaries(nodes, stories, issues)
    _p3_check_condition_satisfiability(conditions, issues)
    _p3_check_character_state_completeness(scenes, issues)
    _p3_check_emotional_arc_has_character_state(nodes, stories, issues)
    _p3_check_emotional_vocabulary(scenes, issues)
    _p3_check_contrasts_with_shared_elements(scenes, issues)
    _p3_check_parallel_follows_from_coexist(scenes, issues)
    # Genre-gated checks: only meaningful in full universes with a declared genre.
    # Inline test fixtures (no universe node → genre="") are excluded to avoid
    # false positives on test-harness scaffolding that lacks threshold/resolution/
    # adversarial scenes as a structural concern.
    if genre:
        _p3_check_story_has_threshold_scene(nodes, stories, issues)
        _p3_check_story_has_resolution_scene(nodes, stories, issues)
        _p3_check_object_adversarial_coverage(scenes, objects, issues)

    return issues
