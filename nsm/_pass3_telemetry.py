#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Instrumentation registry validation.

BR-T2  telemetry.unregistered-event            warn   — a scene's
       expected_outcomes[i].telemetry.event is not in meta.instrumentation-registry.yaml
BR-T3  telemetry.success-criteria-unregistered warn   — a story's success_criteria[i].event
       (where measurement == telemetry) is not in the registry
BR-T4  telemetry.coverage-report               inform — proportion of outcomes carrying a
       telemetry binding (universe-level summary)

BR-T1 (unobservable-outcome) was retired by ADR 0008. It emitted one warning per
outcome with no telemetry binding. Every outcome is load-bearing, so removing
expected_outcomes[].severity made it fire on all 483 corpus outcomes instead of the 8
that had opted in — 97 of them on the self-model alone, none individually clearable.
That is the erosion BR-G14 names. An uninstrumented outcome is a coverage fact, not a
graph defect, which is exactly the call BR-S19 makes for unsigned nodes. BR-T4 reports
the number; `nsm-validate --telemetry-gaps` lists the specifics on request.

All checks are suppressed when the registry file does not exist.

BR-T4 is additionally gated on the genre's telemetry_binding_required override, which
defaults to *suppressed*. Production instrumentation is a product concern: demanding it
of a game campaign or a serialized drama is a category error. Only product-spec opts in.

Checks apply only to scenes/stories that declare structured expected_outcomes or
success_criteria in their JSON headers. Prose-only expected outcomes are not examined.
"""

from ._node_io import Issue, NodeFile
from ._graph import UniverseGraph
from ._common import _load_instrumentation_registry


def _p3_check_telemetry(
graph: "UniverseGraph",
    scenes: dict[str, NodeFile],
    stories: dict[str, NodeFile],
    issues: list[Issue],
    observability_severity: str | None = "warn",
) -> None:
    registry = _load_instrumentation_registry()
    if not registry:
        return

    # Resolve universe node ID for the T4 coverage summary label
    universe_id = "universe"
    for node in graph.values():
        if node.node_type == "universe":
            universe_id = node.node_id
            break

    # T1: expected_outcomes[i].telemetry.event must be in the registry
    for scene_id, scene_node in scenes.items():
        for i, outcome in enumerate(scene_node.header.get("expected_outcomes") or []):
            if not isinstance(outcome, dict):
                continue
            tel = outcome.get("telemetry")
            if not isinstance(tel, dict):
                continue
            event = tel.get("event", "")
            if event and event not in registry:
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field=f"expected_outcomes[{i}].telemetry.event",
                    severity="warn",
                    reason=(
                        f"telemetry event '{event}' is not registered in "
                        f"nsm/meta.instrumentation-registry.yaml"
                    ),
                ))

    # T2: success_criteria telemetry events must be in the registry
    for story_id, story_node in stories.items():
        for i, criterion in enumerate(story_node.header.get("success_criteria") or []):
            if not isinstance(criterion, dict):
                continue
            if criterion.get("measurement") != "telemetry":
                continue
            event = criterion.get("event", "")
            if event and event not in registry:
                issues.append(Issue(
                    node_id=story_id, pass_num=3,
                    field=f"success_criteria[{i}].event",
                    severity="warn",
                    reason=(
                        f"telemetry event '{event}' is not registered in "
                        f"nsm/meta.instrumentation-registry.yaml"
                    ),
                ))

    # Observability is reported as a coverage number, never as one finding per
    # outcome (ADR 0008). An outcome with no telemetry binding is a fact about how
    # far instrumentation has got, not a defect in the graph — the same call BR-S19
    # makes for unsigned nodes, and for the same reason: 97 individually unclearable
    # warnings is the erosion BR-G14 exists to prevent. The gaps stay actionable via
    # `--telemetry-gaps`, which lists them.
    #
    # Gated by genre: production instrumentation is a product concern, and demanding
    # it of a game campaign is a category error. Only product-spec opts in.
    if observability_severity is None:
        return

    total_outcomes = 0
    unbound = 0
    for scene_id, scene_node in scenes.items():
        for outcome in scene_node.header.get("expected_outcomes") or []:
            if not isinstance(outcome, dict):
                continue
            total_outcomes += 1
            if not outcome.get("telemetry"):
                unbound += 1

    # T4: universe-level coverage summary (only when structured outcomes are present)
    if total_outcomes > 0:
        bound = total_outcomes - unbound
        pct = int(100 * bound / total_outcomes)
        issues.append(Issue(
            node_id=universe_id, pass_num=3,
            field="instrumentation",
            severity="inform",
            reason=(
                f"telemetry coverage: {bound}/{total_outcomes} outcomes instrumented "
                f"({pct}%)"
                + (
                    f" — {unbound} unbound; list them with --telemetry-gaps"
                    if unbound else ""
                )
            ),
        ))


def telemetry_gaps(scenes: dict[str, NodeFile]) -> list[tuple[str, str]]:
    """(scene_id, outcome_id) for every structured outcome with no telemetry binding.

    The actionable detail behind the BR-T4 coverage number. Kept out of the issue
    list on purpose (ADR 0008) — one number in the run, the specifics on request via
    `--telemetry-gaps`, so the gap is discoverable without 97 findings burying the
    two that need attention today.
    """
    gaps: list[tuple[str, str]] = []
    for scene_id in sorted(scenes):
        for i, outcome in enumerate(scenes[scene_id].header.get("expected_outcomes") or []):
            if not isinstance(outcome, dict) or outcome.get("telemetry"):
                continue
            gaps.append((scene_id, outcome.get("id") or f"expected_outcomes[{i}]"))
    return gaps
