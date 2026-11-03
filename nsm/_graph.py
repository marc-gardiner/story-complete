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

from collections import deque
from typing import TYPE_CHECKING, Callable, Iterable, Iterator, Optional

if TYPE_CHECKING:  # pragma: no cover - typing only
    from ._node_io import NodeFile

from ._participation import participates


def find_cycle_over(neighbours: Callable[[str], Iterable[str]],
                     scope: Iterable[str]) -> Optional[list]:
    """One cycle over an arbitrary adjacency, as the node list in path order, or None.

    The traversal core of `UniverseGraph.find_cycle`, lifted out so a caller with its
    own adjacency (not built from typed edges — e.g. a single connection field read
    straight off raw headers) gets the same explicit-stack, non-recursive guarantee
    instead of writing its own recursive DFS and re-introducing BUG-27/BUG-C13's
    RecursionError on a long chain.
    """
    scope = set(scope)
    colour: dict[str, int] = {}  # 0 = in progress, 1 = done

    for root in sorted(scope):
        if root in colour:
            continue
        # Each frame is (node, iterator over its unexplored successors), which is
        # exactly what the call stack was holding.
        path: list = [root]
        colour[root] = 0
        stack: list = [(root, iter(neighbours(root)))]
        while stack:
            node, successors = stack[-1]
            advanced = False
            for nxt in successors:
                if nxt not in scope:
                    continue
                if colour.get(nxt) == 0:
                    return path[path.index(nxt):] + [nxt]
                if nxt not in colour:
                    colour[nxt] = 0
                    path.append(nxt)
                    stack.append((nxt, iter(neighbours(nxt))))
                    advanced = True
                    break
            if not advanced:
                colour[node] = 1
                path.pop()
                stack.pop()
    return None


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

    for sc in meta.get("secondary_characters") or []:
        if isinstance(sc, str):
            add(nid, sc, "involves")

    for s in meta.get("scenes") or []:
        if isinstance(s, str):
            add(nid, s, "contains")

    for src in meta.get("produced_by") or []:
        if isinstance(src, str):
            add(src, nid, "produces")

    for pc in meta.get("preconditions") or []:
        if isinstance(pc, dict) and pc.get("source"):
            add(pc["source"], nid, "precondition_for")

    for k, v in (meta.get("connections") or {}).items():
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

    # Read-only mapping protocol. A check resolving a reference wants a lookup, and
    # making the graph answer one directly is what let the conversion off `c.nodes`
    # be mechanical rather than a rewrite of forty checks. Deliberately read-only:
    # there is no __setitem__, because nothing may mutate the model mid-pass.

    def __contains__(self, node_id: object) -> bool:
        return node_id in self.nodes

    def __getitem__(self, node_id: str) -> "NodeFile":
        return self.nodes[node_id]

    def __len__(self) -> int:
        return len(self.nodes)

    def __iter__(self):
        return iter(self.nodes)

    def keys(self):
        return self.nodes.keys()

    def values(self):
        return self.nodes.values()

    def items(self):
        return self.nodes.items()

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

    # ── traversal ────────────────────────────────────────────────────────────
    #
    # Generic over edge type, which is the whole point. Cycle detection used to be
    # written against scenes specifically (`_p3_check_circular_follows_from` takes
    # `c.scenes`), so circular follows_from among *stories* was legal and unreported
    # — not decided, just never written (fixed: Pass 3 now runs the check over stories
    # too). A traversal that takes the edge type as an argument cannot forget a node type.

    def walk_from(self, start: str, edge_type: str,
                  reverse: bool = False,
                  within: Optional[Iterable[str]] = None) -> Iterator[str]:
        """Yield every node reachable from `start`, nearest first. See `reachable_from`.

        Exists so the traversal order is observable. `reachable_from` returns a set,
        which hid that the walk was a DFS under a docstring promising BFS: no caller
        could tell, and the next caller — one that cares about distance or path — would
        have trusted the docstring (BUG-26).
        """
        adjacency = self._in if reverse else self._out
        scope = set(within) if within is not None else None
        step = lambda n: (
            x for x in adjacency.get((n, edge_type), ())
            if scope is None or x in scope
        )
        seen: set = set()
        queue = deque(step(start))
        while queue:
            current = queue.popleft()  # FIFO — the "B" in BFS
            if current in seen:
                continue
            seen.add(current)
            yield current
            queue.extend(n for n in step(current) if n not in seen)

    def reachable_from(self, start: str, edge_type: str,
                       reverse: bool = False,
                       within: Optional[Iterable[str]] = None) -> set:
        """Every node reachable from `start`, excluding `start` unless a cycle returns to it.

        Iterative BFS, not a memoised DFS. The graph is not guaranteed acyclic — Pass 3
        reports a story cycle, but this walk runs on the graph before any block lands — and on a cyclic graph a memoised walk returns
        answers that depend on which node it started from, so two nodes in one cycle
        would disagree about what precedes them. Recomputing per start is correct
        whatever the graph does, and at this size (213 nodes in the largest universe)
        costs nothing worth optimising.

        `within` restricts every hop to a node subset. It is not the same as filtering
        the result: a walk that may *pass through* an excluded node reaches places a
        scoped walk cannot. Story-predecessor resolution needs the scoped form, because
        "story A precedes story B" must not be inferred by routing through a scene.
        """
        return set(self.walk_from(start, edge_type, reverse=reverse, within=within))

    def ancestors(self, start: str, edge_type: str,
                  within: Optional[Iterable[str]] = None) -> set:
        """Everything upstream of `start` — reachable_from against the arrows."""
        return self.reachable_from(start, edge_type, reverse=True, within=within)

    def find_cycle(self, edge_type: str,
                   among: Optional[Iterable[str]] = None) -> Optional[list]:
        """One cycle over `edge_type`, as the node list in path order, or None.

        Returns the first cycle in node order so the finding is stable run to run.
        `among` restricts the search to a node subset — a check that only governs
        scenes passes the scene IDs rather than filtering the result afterwards.

        **An explicit stack, not recursion.** This was a plain recursive DFS, which is
        fine at this corpus's scale ("213 nodes in the largest universe") and raises
        `RecursionError` out of the validator — rather than reporting a finding — on a
        consuming repo whose `follows_from` chain runs past ~1000 hops (BUG-27). The
        engine is sold to repos larger than this one, and the failure mode is the worst
        available: a crash where the answer was "no cycle".
        """
        scope = set(among) if among is not None else set(self.nodes)
        return find_cycle_over(
            lambda n: self._out.get((n, edge_type), ()), scope,
        )

    def index_by_target(self, edge_type: str) -> dict[str, list]:
        """target -> sources, for every edge of a type. One pass, not one per node."""
        out: dict[str, list] = {}
        for e in self.edges:
            if e["type"] == edge_type:
                out.setdefault(e["target"], []).append(e["source"])
        return out
