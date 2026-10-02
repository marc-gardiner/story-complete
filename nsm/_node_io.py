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

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


# ─── The naming convention ───────────────────────────────────────────────────
#
# The filename is what declares a file to be a node (see CLAUDE.md § File Naming
# Convention). This table lives here rather than in _common.py because the parser is
# the first thing that needs it and _common imports from this module, not the reverse.
# _common re-exports both names, so every existing importer is unaffected.

TYPE_PREFIXES = {
    "character":     "character.",
    "location":      "location.",
    "object":        "object.",
    "scene":         "scene.",
    "story":         "story.",
    "arc":           "arc.",
    "rule":          "rule.",
    "condition":     "condition.",
    "eval_result":   "eval_result.",
    "universe":      "universe.",
}


def _infer_type_from_filename(filename: str) -> Optional[str]:
    for t, prefix in TYPE_PREFIXES.items():
        if filename.startswith(prefix):
            return t
    return None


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
    # Set when the filename declares this a node but the header could not be read
    # (BR-S18). Such a node carries no id and no usable header — it exists only to be
    # reported by Pass 1, which blocks, so it never reaches a later pass.
    parse_error: Optional[str] = None
    # Set when an earlier file in the same load already declared this node's id
    # (BR-S22): (the file that claimed it first, this file), both relative to the loaded
    # directory. Such a node is kept under its path rather than its id, so neither file
    # vanishes — it exists to be reported by Pass 1, which blocks.
    duplicate_of: Optional[tuple[str, str]] = None


# ─── Node parsing ────────────────────────────────────────────────────────────

_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def parse_node(path: Path) -> Optional[NodeFile]:
    """Extract the first ```json ... ``` header from a markdown node file.

    Two outcomes for a file that does not yield a node, and the difference between them
    is BR-S18:

      None                      the file is not a node. Its name carries no node prefix,
                                so the naming convention never claimed it. READMEs and
                                planning docs live beside node files throughout the
                                corpus and must stay invisible whatever they contain —
                                including a fenced JSON example that does not parse.

      NodeFile(parse_error=...)  the file IS a node — the naming convention says so — and
                                its header cannot be read. That is a broken node, not an
                                absent one. Pass 1 blocks on it.

    The discriminator is the filename rather than the content, in both directions —
    why that choice is load-bearing, and the failure modes it closed, are recorded
    in docs/decisions/0002-absence-is-not-approval.md.
    """
    is_node = _infer_type_from_filename(path.name) is not None

    def broken(reason: str) -> Optional[NodeFile]:
        # A file the convention never claimed stays invisible; only a node-named file
        # can be a broken node.
        if not is_node:
            return None
        return NodeFile(path=path, node_id="", node_type="", header={},
                        filename=path.name, prose="", parse_error=reason)

    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        # Nothing is there. An absent file is absent, not broken.
        return None
    except (OSError, UnicodeDecodeError) as exc:
        return broken(f"cannot be read: {exc}")

    m = _JSON_BLOCK_RE.search(text)
    if not m:
        return broken("no ```json header block found")
    try:
        header = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        return broken(f"JSON header does not parse: {exc}")
    if not isinstance(header, dict):
        return broken(
            f"JSON header is a {type(header).__name__}, expected an object"
        )

    node_id, node_type = header.get("id", ""), header.get("type", "")
    if not node_id or not node_type:
        # Without both, load_nodes has nothing to key the node by — so before BR-S18
        # this file was dropped too, and every field rule in the catalogue (starting
        # with BR-S1, which exists to catch exactly this) never ran against it.
        missing = " and ".join(
            f for f, v in (("id", node_id), ("type", node_type)) if not v
        )
        return broken(f"header declares no {missing}")

    return NodeFile(
        path=path,
        node_id=node_id,
        node_type=node_type,
        header=header,
        filename=path.name,
        prose=text[m.end():].strip(),
    )


def load_nodes(directory: Path, tag_filter: Optional[str] = None) -> dict[str, NodeFile]:
    """Load all .md node files from a directory tree, keyed by node ID.

    Broken nodes (BR-S18) are keyed by filename instead, because they have no id — which
    is precisely what is wrong with them. They are included unconditionally: Pass 1
    blocks on them, and because it blocks, Passes 2-4 are skipped and never meet a node
    with an empty header.

    A node whose id an earlier file already claimed (BR-S22) is keyed by its relative
    path, for the same reason. This was `nodes[node.node_id] = node` with no collision
    guard, so of two files declaring one id the later silently replaced the earlier —
    its world changes, preconditions and connections gone with no diagnostic (BUG-A05).
    Collisions are detected before the tag filter: a duplicate is a fact about the
    universe on disk, not about the slice being loaded.
    """
    nodes: dict[str, NodeFile] = {}
    claimed: dict[str, Path] = {}
    for md in sorted(directory.rglob("*.md")):
        node = parse_node(md)
        if node is None:
            continue  # not a node — the naming convention never claimed this file
        if node.parse_error:
            # Not filtered by tag: a header that does not parse cannot be asked whether
            # it carries the tag, and answering "no" on its behalf is how a broken file
            # becomes an absent one.
            nodes[node.filename] = node
            continue
        first = claimed.setdefault(node.node_id, md)
        if first != md:
            node.duplicate_of = (first.relative_to(directory).as_posix(),
                                 md.relative_to(directory).as_posix())
        if tag_filter and tag_filter not in (node.header.get("tags") or []):
            if node.duplicate_of:
                # This file (the later, colliding one) carries the computed
                # collision, but the tag filter excludes it entirely — it is
                # never stored anywhere below, and the fact it carried would be
                # discarded with it (BUG-C04). Record it on the surviving node
                # instead, if already loaded, so a duplicate can never be
                # silently dropped by a tag_filter slice.
                survivor = nodes.get(node.node_id)
                if survivor is not None and not survivor.duplicate_of:
                    survivor.duplicate_of = node.duplicate_of
            continue
        if node.duplicate_of:
            nodes[node.duplicate_of[1]] = node
            continue
        nodes[node.node_id] = node
    return nodes
