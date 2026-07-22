"""The universe graph — nsm/_graph.py.

The graph is a *derivation*, so the tests that matter are equivalence tests: it must
agree with the serializer that produced edges before it, and it must be reproducible.
A graph that quietly differs from the serialized form would split the product's idea of
its own structure in two, which is the condition this layer exists to end.
"""
from pathlib import Path

import pytest

from nsm._graph import UniverseGraph, build_edges
from nsm._node_io import load_nodes
from nsm._common import resolve_universes_dir

_UNIVERSES = resolve_universes_dir()
_NAMES = sorted(p.name for p in _UNIVERSES.iterdir() if p.is_dir()) if _UNIVERSES.exists() else []


def _graph(name: str) -> UniverseGraph:
    return UniverseGraph.build(load_nodes(_UNIVERSES / name))


@pytest.mark.skipif(not _NAMES, reason="reference universes not present (pip-installed engine)")
@pytest.mark.parametrize("name", _NAMES)
def test_graph_edges_match_the_serializer(name):
    """The graph's edge set is exactly what serialize.py emits — BR-G-graph equivalence.

    Not a tautology despite sharing build_edges: the serializer walks nodes and
    de-duplicates in its own loop, and this asserts the graph's independent assembly
    reaches the same set. If the two ever diverge, the serialized universe Continuity
    reads and the graph the validator checks would describe different worlds.
    """
    from tools.serialize import build_universe_payload
    _, _, ser_edges = build_universe_payload(_UNIVERSES / name, name)
    g = _graph(name)
    as_key = lambda es: sorted((e["source"], e["target"], e["type"]) for e in es)
    assert as_key(g.edges) == as_key(ser_edges)


@pytest.mark.skipif(not _NAMES, reason="reference universes not present")
@pytest.mark.parametrize("name", _NAMES)
def test_build_is_deterministic(name):
    """Same input, same graph — including order, which output depends on."""
    nodes = load_nodes(_UNIVERSES / name)
    a = UniverseGraph.build(nodes)
    b = UniverseGraph.build(nodes)
    assert [(e["source"], e["target"], e["type"]) for e in a.edges] == \
           [(e["source"], e["target"], e["type"]) for e in b.edges]


@pytest.mark.skipif(not _NAMES, reason="reference universes not present")
def test_adjacency_agrees_with_the_edge_list():
    """targets()/sources() are indexes over self.edges, and must not drift from it."""
    g = _graph("curse-of-strahd")
    for e in g.edges:
        assert e["target"] in g.targets(e["source"], e["type"])
        assert e["source"] in g.sources(e["target"], e["type"])
        assert g.has_edge(e["source"], e["target"], e["type"])


def test_follows_from_is_stored_as_leads_to():
    """Edges point the way causality runs, so a traversal never asks which field declared it."""
    meta = {"id": "scene.b", "connections": {"follows_from": ["scene.a"]}}
    edges = build_edges(meta, {"scene.a", "scene.b"})
    assert edges == [{"source": "scene.a", "target": "scene.b", "type": "leads_to"}]


def test_edges_to_nonexistent_nodes_are_dropped():
    """A dangling reference is Pass 2's finding, not an edge into nothing."""
    meta = {"id": "scene.b", "connections": {"follows_from": ["scene.ghost"]}}
    assert build_edges(meta, {"scene.b"}) == []


@pytest.mark.skipif(not _NAMES, reason="reference universes not present")
def test_participation_is_asked_not_remembered():
    """participating_of_type() excludes retired nodes — the self-model has one to check."""
    g = _graph("story-complete")
    assert "object.obsidian-plugin" in g.of_type("object")
    assert "object.obsidian-plugin" not in g.participating_of_type("object")


def test_parse_error_nodes_declare_no_edges():
    """BR-S18: a header that would not read cannot be asked what it connects to."""
    class Broken:
        node_type = "scene"
        parse_error = True
        header: dict = {}
    g = UniverseGraph.build({"broken.md": Broken()})
    assert g.edges == []


# ── traversal ────────────────────────────────────────────────────────────────

def _chain(n, edge="leads_to"):
    """n nodes in a line: s0 -> s1 -> ... via `edge`."""
    class N:
        def __init__(self, i):
            self.node_id = f"story.s{i}"
            self.node_type = "story"
            self.parse_error = False
            self.header = {"id": self.node_id, "type": "story", "status": "active",
                           "connections": {"follows_from": [f"story.s{i-1}"]} if i else {}}
    return UniverseGraph.build({f"story.s{i}": N(i) for i in range(n)})


def test_ancestors_is_transitive():
    g = _chain(60)
    assert len(g.ancestors("story.s59", "leads_to")) == 59
    assert g.ancestors("story.s0", "leads_to") == set()


def test_traversal_terminates_and_agrees_on_a_cycle():
    """Story cycles are undetected today, so the traversal must be correct on one.

    A memoised DFS would return answers depending on where it started — two stories in
    one cycle disagreeing about what precedes them, decided by file iteration order.
    """
    class N:
        def __init__(self, nid, ff):
            self.node_id, self.node_type, self.parse_error = nid, "story", False
            self.header = {"id": nid, "type": "story", "status": "active",
                           "connections": {"follows_from": ff}}
    nodes = {"story.a": N("story.a", ["story.c"]),
             "story.b": N("story.b", ["story.a"]),
             "story.c": N("story.c", ["story.b"])}
    g = UniverseGraph.build(nodes)
    seen = [sorted(g.ancestors(s, "leads_to")) for s in nodes]
    assert seen[0] == seen[1] == seen[2] == ["story.a", "story.b", "story.c"]


def test_within_scopes_every_hop_not_just_the_result():
    """A walk that may pass through an excluded node reaches places a scoped walk cannot."""
    g = _chain(4)
    unscoped = g.ancestors("story.s3", "leads_to")
    scoped = g.ancestors("story.s3", "leads_to", within={"story.s3", "story.s2"})
    assert unscoped == {"story.s0", "story.s1", "story.s2"}
    assert scoped == {"story.s2"}


def test_find_cycle_is_generic_over_edge_type():
    """The reason story cycles were missed: cycle detection was written against scenes."""
    class N:
        def __init__(self, nid, ff):
            self.node_id, self.node_type, self.parse_error = nid, "story", False
            self.header = {"id": nid, "type": "story", "status": "active",
                           "connections": {"follows_from": ff}}
    g = UniverseGraph.build({"story.a": N("story.a", ["story.b"]),
                             "story.b": N("story.b", ["story.a"])})
    cycle = g.find_cycle("leads_to")
    assert cycle is not None and cycle[0] == cycle[-1]
    assert _chain(5).find_cycle("leads_to") is None


def test_find_cycle_scope_restricts_the_search():
    g = _chain(5)
    assert g.find_cycle("leads_to", among={"story.s0", "story.s1"}) is None


# ── the structural guarantee ─────────────────────────────────────────────────

def test_pass3_context_exposes_no_raw_node_dict():
    """`c.nodes` is gone, and must stay gone.

    The BR-DP1 bug survived its own fix because 25 of the 40 Pass 3 checks were handed
    the unpartitioned node dict and each re-filtered on its own. A check that can only
    reach nodes through the graph cannot silently operate on a partition it did not ask
    for. Re-adding a raw dict to the context would restore the hazard, so this fails if
    anyone does.
    """
    from nsm._pass3 import _Ctx
    assert "nodes" not in _Ctx.__slots__, (
        "_Ctx exposes a raw node dict again — checks must go through c.graph"
    )
    assert "graph" in _Ctx.__slots__


def test_no_pass3_check_receives_a_raw_node_dict():
    """No registry row may hand a check anything but the graph for node access."""
    import re
    from pathlib import Path
    src = Path(__file__).resolve().parent.parent / "nsm" / "_pass3.py"
    table = re.search(r"PASS3_CHECKS.*?\n\)\n", src.read_text(encoding="utf-8"), re.S).group(0)
    offenders = [
        name for name, body in
        re.findall(r'\("([a-z0-9-]+)",.*?lambda c, i: (.*?)\),\n(?=    \(|\)\n)', table, re.S)
        if "c.nodes" in body
    ]
    assert offenders == [], f"checks still handed a raw node dict: {offenders}"


# ─── Traversal: the docstring's claim, and the depth it survives ─────────────
# BUG-26 and BUG-27 of the 2026-07-21 sweep. Neither affects any current caller:
# reachable_from returns a set, so the order is unobservable, and no universe here
# has a chain deep enough to overflow the stack. Both are traps for the next
# traversal — one written against a docstring that was wrong, one on a consuming
# repo larger than this one.

def _scene_node(nid: str):
    from nsm._node_io import NodeFile
    return NodeFile(path=Path(f"{nid}.md"), node_id=nid, node_type="scene",
                    filename=f"{nid}.md", header={"id": nid, "type": "scene"}, prose="")


def _synthetic(ids, edges) -> UniverseGraph:
    return UniverseGraph(nodes={nid: _scene_node(nid) for nid in ids}, edges=edges)


def _chain_graph(length: int, close_the_loop: bool = False) -> UniverseGraph:
    """A single `leads_to` chain n0 -> n1 -> ... -> n(length-1)."""
    ids = [f"scene.n{i}" for i in range(length)]
    edges = [{"source": ids[i], "target": ids[i + 1], "type": "leads_to"}
             for i in range(length - 1)]
    if close_the_loop:
        edges.append({"source": ids[-1], "target": ids[0], "type": "leads_to"})
    return _synthetic(ids, edges)


def test_reachable_from_visits_breadth_first_as_documented():
    """`queue.pop()` takes from the end, making the walk LIFO — a depth-first
    traversal under a docstring promising BFS. The set it returns hides that from
    every current caller and hands it to the next one."""
    #        a
    #       / \
    #      b   c        BFS: b, c, d, e   DFS: b, d, ... or c, e, ...
    #      |   |
    #      d   e
    graph = _synthetic(
        [f"scene.{n}" for n in "abcde"],
        [
            {"source": "scene.a", "target": "scene.b", "type": "leads_to"},
            {"source": "scene.a", "target": "scene.c", "type": "leads_to"},
            {"source": "scene.b", "target": "scene.d", "type": "leads_to"},
            {"source": "scene.c", "target": "scene.e", "type": "leads_to"},
        ],
    )
    order = list(graph.walk_from("scene.a", "leads_to"))

    assert order[:2] == ["scene.b", "scene.c"], (
        f"traversal order was {order} — both children of the start node must be "
        "visited before either grandchild. The docstring says BFS; `queue.pop()` "
        "made it a DFS (BUG-26)."
    )
    assert set(order) == graph.reachable_from("scene.a", "leads_to")


def test_reachable_from_terminates_on_a_cycle():
    graph = _chain_graph(5, close_the_loop=True)
    assert graph.reachable_from("scene.n0", "leads_to") == {
        f"scene.n{i}" for i in range(5)
    }


def test_find_cycle_survives_a_chain_deeper_than_the_recursion_limit():
    """Plain recursive DFS raised RecursionError out of the validator instead of
    reporting a finding. Fine at this corpus's scale; the engine is sold to repos
    larger than this one (BUG-27)."""
    import sys

    depth = sys.getrecursionlimit() * 2
    assert _chain_graph(depth).find_cycle("leads_to") is None


def test_find_cycle_still_finds_a_deep_cycle():
    depth = 2000
    cycle = _chain_graph(depth, close_the_loop=True).find_cycle("leads_to")
    assert cycle is not None
    assert cycle[0] == cycle[-1], "a reported cycle must return to its starting node"


def test_find_cycle_reports_the_same_cycle_as_the_recursive_walk_did():
    """The shape of the finding is part of the contract: the node list in path order,
    starting and ending on the repeated node, chosen in sorted node order so the
    finding is stable run to run."""
    graph = _synthetic(
        [f"scene.{n}" for n in "abc"],
        [
            {"source": "scene.a", "target": "scene.b", "type": "leads_to"},
            {"source": "scene.b", "target": "scene.c", "type": "leads_to"},
            {"source": "scene.c", "target": "scene.a", "type": "leads_to"},
        ],
    )
    assert graph.find_cycle("leads_to") == [
        "scene.a", "scene.b", "scene.c", "scene.a"
    ]
