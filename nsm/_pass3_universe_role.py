#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — Pass 3: Universe role contract checks.

One check: _p3_check_universe_role_contract
  Emits role-appropriate INFORMs for self-model and test-fixture universes.
  standard universes produce no output from this check.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile


def _p3_check_universe_role_contract(
    universe_role: str,
    nodes: dict[str, NodeFile],
    issues: list[Issue],
) -> None:
    """Emit role-appropriate INFORMs for self-model and test-fixture universes."""
    if not universe_role:
        return

    universe_node_id = next(
        (nid for nid, n in nodes.items() if n.node_type == "universe"),
        None,
    )
    if universe_node_id is None:
        return

    if universe_role == "self-model":
        issues.append(Issue(
            node_id=universe_node_id,
            pass_num=3,
            field="universe_role",
            severity="inform",
            reason=(
                "self-model universe — this universe is the product's own "
                "self-representation; run `python nsm/validate.py --universe "
                f"{universe_node_id.removeprefix('universe.')}` before and after "
                "every capability change to verify the self-model remains current"
            ),
        ))

    elif universe_role == "test-fixture":
        issues.append(Issue(
            node_id=universe_node_id,
            pass_num=3,
            field="universe_role",
            severity="inform",
            reason=(
                "test-fixture universe — purpose-built to exercise specific validator "
                "behaviour; intentional violations or genre-specific checks are expected "
                "and do not represent authoring errors"
            ),
        ))
