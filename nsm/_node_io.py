#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — shared data classes and node parser.

Internal module (leading underscore). Imported by validate.py and the pass
modules. Holds the NodeFile/Issue dataclasses and the markdown node parser.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


# ─── Data classes ────────────────────────────────────────────────────────────

@dataclass
class Issue:
    node_id:  str
    pass_num: int    # 1, 2, or 3
    field:    str
    severity: str    # "block" | "warn" | "inform"
    reason:   str
    # The rule this issue instantiates, as declared in the meta files (e.g.
    # "invest.v-no-happy-path"). It is what joins an emitted issue back to the spec
    # that defines it, which is what makes gate drift catchable (BR-G11). Empty for
    # checks that do not yet carry an id.
    rule_id:  str = ""


@dataclass
class NodeFile:
    path:      Path
    node_id:   str
    node_type: str
    header:    dict
    filename:  str    # basename only, e.g. "scene.foo.md"
    prose:     str = ""  # text after the closing ``` fence


# ─── Node parsing ────────────────────────────────────────────────────────────

_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def parse_node(path: Path) -> Optional[NodeFile]:
    """Extract the first ```json ... ``` header from a markdown node file."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = _JSON_BLOCK_RE.search(text)
    if not m:
        return None
    try:
        header = json.loads(m.group(1))
    except json.JSONDecodeError:
        return None
    if not isinstance(header, dict):
        return None
    prose = text[m.end():].strip()
    return NodeFile(
        path=path,
        node_id=header.get("id", ""),
        node_type=header.get("type", ""),
        header=header,
        filename=path.name,
        prose=prose,
    )


def load_nodes(directory: Path, tag_filter: Optional[str] = None) -> dict[str, NodeFile]:
    """Load all .md node files from a directory tree, keyed by node ID."""
    nodes: dict[str, NodeFile] = {}
    for md in sorted(directory.rglob("*.md")):
        node = parse_node(md)
        if node is None or not node.node_id or not node.node_type:
            continue
        if tag_filter:
            tags = node.header.get("tags", [])
            if tag_filter not in tags:
                continue
        nodes[node.node_id] = node
    return nodes
