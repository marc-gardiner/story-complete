#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — the universe graph.

The runtime model of a universe. Markdown files are the source of truth and the
serialized form; this is what they deserialize *into*, and it is rebuilt from them on
every run and never persisted. If the graph and the files disagree, the files win.

Why this exists: before it, every check re-derived whatever relationships it needed
from raw headers. Nine distinct index constructions lived inside checks — `rev_map`,
`objects_exercised`, `dependency_objects`, `predecessors`, `ff_graph`, `closure`,
`scene_homes`, `closes_map`, `upstream_scenes` — two of them built twice in the same
module. Each new check needed a traversal, no traversal layer existed, so the check
built one and left it behind.

`tools/serialize.py` already produced a typed edge list and Continuity's generation
mode already read it *never raw markdown*; the validator simply never followed. Edge
construction now lives here, in the engine, and the serializer imports it — the
dependency runs `tools → nsm`, never the reverse.

**Determinism.** `load_nodes` iterates `sorted(rglob("*.md"))`, and every structure
here preserves that order: adjacency lists append in node order, and the traversals
below sort where a set would otherwise leak iteration order into output. Nothing here
reads a clock or calls out. Rule #1 is untouched.
"""

from typing import TYPE_CHECKING, Iterable, Optional

if TYPE_CHECKING:  # pragma: no cover - typing only
    from ._node_io import NodeFile

from ._participation import participates


def build_edges(meta: dict, node_ids: set) -> list[dict]:
    """Every directed edge a node declares, filtered to IDs that exist.

    Moved from tools/serialize.py unchanged — the serializer now imports it from here.
    Edge direction is normalised so an edge always points the way causality runs:
    `follows_from` is stored as its inverse `leads_to`, and `preconditions[].source`
    as `precondition_for`, so a traversal never has to know which field declared it.
    """
    nid = meta["id"]
    raw: list[tuple[str, str, str]] = []

    def add(src: str, tgt: str, typ: str) -> None:
        if isinstance(src, str) and isinstance(tgt, str) and src and tgt:
            raw.append((src, tgt, typ))

    for field, etype in (
        ("primary_character", "primary_character"),
        ("location",          "set_in"),
        ("object",            "exercises"),
        ("character",         "involves"),
    ):
        val = meta.get(field)
        if val and isinstance(val, str):
            add(nid, val, etype)

    for sc in meta.get("secondary_characters", []):
        if isinstance(sc, str):
            add(nid, sc, "involves")

    for s in meta.get("scenes", []):
        if isinstance(s, str):
            add(nid, s, "contains")

    for src in meta.get("produced_by", []):
        if isinstance(src, str):
            add(src, nid, "produces")

    for pc in meta.get("preconditions", []):
        if isinstance(pc, dict) and pc.get("source"):
            add(pc["source"], nid, "precondition_for")

    for k, v in meta.get("connections", {}).items():
        vals = v if isinstance(v, list) else [v]
        for val in vals:
            if not isinstance(val, str) or not val:
                continue
            if k == "follows_from":
                add(val, nid, "leads_to")
            else:
                add(nid, val, k)

    seen: set[tuple] = set()
    edges: list[dict] = []
    for src, tgt, typ in raw:
        if src not in node_ids or tgt not in node_ids:
            continue
        key = (src, tgt, typ)
        if key not in seen:
            seen.add(key)
            edges.append({"source": src, "target": tgt, "type": typ})
    return edges


class UniverseGraph:
    """Nodes plus typed adjacency, built once per run.

    Deliberately thin. It answers *what is connected to what* and *what participates*;
    it holds no opinion about whether any of that is correct. Every finding stays in a
    check — the graph exists so checks stop each computing their own answer to the same
    structural question, not so it can start producing findings of its own.
    """

    __slots__ = ("nodes", "edges", "_out", "_in", "_by_type")

    def __init__(self, nodes: dict[str, "NodeFile"], edges: list[dict]) -> None:
        self.nodes = nodes
        self.edges = edges
        self._out: dict[tuple[str, str], list[str]] = {}
        self._in: dict[tuple[str, str], list[str]] = {}
        self._by_type: dict[str, dict[str, "NodeFile"]] = {}
        for e in edges:
            self._out.setdefault((e["source"], e["type"]), []).append(e["target"])
            self._in.setdefault((e["target"], e["type"]), []).append(e["source"])
        for nid, node in nodes.items():
            self._by_type.setdefault(node.node_type, {})[nid] = node

    # ── construction ─────────────────────────────────────────────────────────

    @classmethod
    def build(cls, nodes: dict[str, "NodeFile"]) -> "UniverseGraph":
        """Derive the graph from parsed nodes. Pure — no I/O, no clock."""
        node_ids = set(nodes)
        edges: list[dict] = []
        seen: set[tuple] = set()
        for node in nodes.values():
            if node.parse_error:
                continue  # BR-S18: a header that would not read declares no edges
            for e in build_edges(node.header, node_ids):
                key = (e["source"], e["target"], e["type"])
                if key not in seen:
                    seen.add(key)
                    edges.append(e)
        return cls(nodes, edges)

    # ── node queries ─────────────────────────────────────────────────────────

    def get(self, node_id: str) -> Optional["NodeFile"]:
        return self.nodes.get(node_id)

    def of_type(self, node_type: str) -> dict[str, "NodeFile"]:
        """Every node of a type, participating or not."""
        return self._by_type.get(node_type, {})

    def participating_of_type(self, node_type: str) -> dict[str, "NodeFile"]:
        """Every node of a type that takes part in semantic checking (BR-ST6, BR-DP1)."""
        return {nid: n for nid, n in self.of_type(node_type).items() if participates(n)}

    def participates(self, node_id: str) -> bool:
        return participates(self.nodes.get(node_id))

    # ── adjacency ────────────────────────────────────────────────────────────

    def targets(self, node_id: str, edge_type: str) -> list[str]:
        """Nodes this one points at along `edge_type`, in declaration order."""
        return list(self._out.get((node_id, edge_type), ()))

    def sources(self, node_id: str, edge_type: str) -> list[str]:
        """Nodes pointing at this one along `edge_type`, in node order."""
        return list(self._in.get((node_id, edge_type), ()))

    def has_edge(self, source: str, target: str, edge_type: str) -> bool:
        return target in self._out.get((source, edge_type), ())
