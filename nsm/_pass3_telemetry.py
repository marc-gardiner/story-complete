#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Instrumentation registry validation.

T1  telemetry.unregistered-event          warn  — expected_outcomes[i].telemetry.event
                                                   not in nsm/meta.instrumentation-registry.yaml
T2  telemetry.success-criteria-unregistered  warn  — success_criteria[i].event (where
                                                   measurement==telemetry) not in registry
T3  telemetry.unobservable-outcome        warn  — blocking expected_outcome has no
                                                   telemetry binding; cannot be observed
                                                   in production
T4  telemetry.coverage-report             inform — proportion of blocking outcomes with
                                                   telemetry bindings (universe-level summary)

All checks are suppressed when the registry file does not exist.
Checks apply only to scenes/stories that declare structured expected_outcomes or
success_criteria in their JSON headers. Prose-only expected outcomes are not examined.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import _load_instrumentation_registry


def _p3_check_telemetry(
    nodes: dict[str, NodeFile],
    scenes: dict[str, NodeFile],
    stories: dict[str, NodeFile],
    issues: list[Issue],
) -> None:
    registry = _load_instrumentation_registry()
    if not registry:
        return

    # Resolve universe node ID for the T4 coverage summary label
    universe_id = "universe"
    for node in nodes.values():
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

    # T3 + T4: blocking expected_outcomes without a telemetry binding are unobservable
    total_blocking = 0
    unbound_blocking = 0
    for scene_id, scene_node in scenes.items():
        for i, outcome in enumerate(scene_node.header.get("expected_outcomes") or []):
            if not isinstance(outcome, dict):
                continue
            if outcome.get("severity") != "blocking":
                continue
            total_blocking += 1
            if not outcome.get("telemetry"):
                unbound_blocking += 1
                label = outcome.get("id") or str(outcome.get("outcome", ""))[:50]
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field=f"expected_outcomes[{i}].telemetry",
                    severity="warn",
                    reason=(
                        f"blocking outcome '{label}' has no telemetry binding — "
                        f"outcome cannot be observed in production"
                    ),
                ))

    # T4: universe-level coverage summary (only when structured outcomes are present)
    if total_blocking > 0:
        bound = total_blocking - unbound_blocking
        pct = int(100 * bound / total_blocking)
        issues.append(Issue(
            node_id=universe_id, pass_num=3,
            field="instrumentation",
            severity="inform",
            reason=(
                f"telemetry coverage: {bound}/{total_blocking} blocking outcomes "
                f"instrumented ({pct}%)"
            ),
        ))
