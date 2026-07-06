#!/usr/bin/env python3
"""
audit_decision_points.py — classify candidate path-selection decision points.

"Non-empty affects" was the right Stage-2 engineering signal but the wrong
product signal: it cannot tell a genuinely tool-worthy narrative fork from three
false-positive shapes. This audit separates them.

False-positive shapes:

  UPSTREAM ARTIFACT   A path lights up a large fraction of the whole graph
                      because the scene sits near the root — e.g. "entering
                      Barovia" is upstream of almost everything, so previewing
                      its downstream is not a meaningful choice preview.

  FAILURE VARIANT     One "path" is a failure/dead-end variant the party does
                      not deliberate over — e.g. the premature castle assault,
                      or arriving in Barovia exhausted. Detected by scene_type
                      'adversarial' or failure keywords in the seed's outcomes.

  WEAK / GATE         Only one side has downstream content (presence/absence
                      gate), or one side's affects is a subset of the other
                      (overlapping; low symmetric divergence). Legitimate but
                      not a two-way fork.

Genuine forks (TRUE FORK) have >=2 non-empty paths whose affect sets diverge
(neither a subset of the other; Jaccard distance >= threshold) and are not
upstream-broad. They are ranked by average pairwise divergence.

Candidate decision points are discovered from:
  - contrasts_with clusters in the graph (Case A — auto-discovered, so this is a
    census independent of the hand-built path-scene-map). This source is
    universe-agnostic: it works on any universe's graph with no hand map.
  - Case B-split entries in a path-scene-map (outcome-filtered paths). This source
    is opt-in: it only runs when a map is supplied for the universe.

The contrasts census makes this a general graph-topology diagnostic — "how much
genuine branching does this universe contain, and where does it reconverge?" —
not just a butterfly-effect/Curse-of-Strahd tool. Run it on any universe:
    python scripts/audit_decision_points.py --universe <name>

Map resolution (for Case B-split discovery), when --map is not given:
    1. data/path-scene-map.<universe>.json   (per-universe map, if present)
    2. data/path-scene-map.json              (legacy, curse-of-strahd only)
    3. none                                   (contrasts-only census)

Read-only. The graph JSON is a generated artifact — regenerate it first:
    python tools/serialize.py --universe <name>
    python scripts/audit_decision_points.py --universe <name>
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive_path_affects as dpa  # noqa: E402

# --- Tunable thresholds (documented; surfaced in the report header) ----------

# A path whose affects exceed this fraction of all scenes is "too broad to
# preview" - its breadth comes from graph position, not from a discriminating
# choice.
UPSTREAM_FRACTION = 0.25

# Minimum average pairwise Jaccard distance between non-empty paths for the
# divergence to count as a genuine two-way fork rather than overlapping sets.
DIVERGENCE_MIN = 0.50

# Seed-scene signals that a "path" is a failure/dead-end variant, not a choice.
FAILURE_KEYWORDS = (
    "fail",
    "defeat",
    "scarred",
    "exhausted",
    "depleted",
    "triumphant",
    "consumed",
    "lost-to",
    "-lost",
)


# --- Discovery ----------------------------------------------------------------


def scene_index(graph):
    """id -> node, scenes only."""
    return {n["id"]: n for n in graph["nodes"] if n.get("type") == "scene"}


def contrasts_clusters(scenes):
    """
    Union-find over contrasts_with edges among scene nodes.
    Returns a list of clusters (each a sorted list of scene IDs, size >= 2).
    """
    parent = {sid: sid for sid in scenes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    for sid, node in scenes.items():
        for tgt in node.get("header", {}).get("connections", {}).get(
            "contrasts_with", []
        ):
            if tgt in scenes:
                union(sid, tgt)

    groups = {}
    for sid in scenes:
        groups.setdefault(find(sid), []).append(sid)
    return [sorted(g) for g in groups.values() if len(g) >= 2]


def discover_decision_points(graph, path_map):
    """
    Returns a list of decision points:
      {"id": str, "source": "contrasts"|"map",
       "paths": {label: (seed_scene_ids, outcome_filter_or_None)}}
    """
    scenes = scene_index(graph)
    points = []

    # Case A - auto-discovered contrasts_with clusters
    for cluster in contrasts_clusters(scenes):
        label_for = lambda s: s.replace("scene.", "")
        points.append(
            {
                "id": "contrasts:" + "|".join(label_for(s) for s in cluster),
                "source": "contrasts",
                "paths": {label_for(s): ([s], None) for s in cluster},
            }
        )

    # Case B-split - dict-form path entries in the map (avoids double-counting
    # Case A scenarios, which appear as list-form entries here).
    for scenario_id, paths in path_map.items():
        if scenario_id.startswith("_"):
            continue
        dict_paths = {
            p: e
            for p, e in paths.items()
            if not p.startswith("_") and isinstance(e, dict)
        }
        if not dict_paths:
            continue
        normalized = {}
        for label, entry in dict_paths.items():
            seeds, ofilter = dpa.normalize_path_entry(entry)
            normalized[label] = (seeds, ofilter)
        points.append(
            {"id": scenario_id, "source": "map", "paths": normalized}
        )

    return points


# --- Classification -----------------------------------------------------------


def seed_is_failure(seed_ids, scenes):
    """True if any seed scene is a failure/dead-end variant."""
    for sid in seed_ids:
        node = scenes.get(sid, {})
        st = node.get("header", {}).get("scene_type", [])
        st = [st] if isinstance(st, str) else st
        if "adversarial" in st:
            return True
        hay = sid.lower()
        for wc in node.get("header", {}).get("world_change", []):
            hay += " " + str(wc.get("id", "")).lower()
        if any(k in hay for k in FAILURE_KEYWORDS):
            return True
    return False


def jaccard_distance(a, b):
    a, b = set(a), set(b)
    union = a | b
    if not union:
        return 0.0
    return 1.0 - len(a & b) / len(union)


def avg_pairwise_divergence(affect_sets):
    sets = [s for s in affect_sets if s]
    if len(sets) < 2:
        return 0.0
    dists, n = 0.0, 0
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            dists += jaccard_distance(sets[i], sets[j])
            n += 1
    return dists / n if n else 0.0


def has_subset_pair(affect_sets):
    sets = [set(s) for s in affect_sets if s]
    for i in range(len(sets)):
        for j in range(len(sets)):
            if i != j and sets[i] and sets[i] <= sets[j]:
                return True
    return False


def classify(point, scenes, oc, swc, total_scenes):
    """Returns (category, score, evidence dict)."""
    path_affects = {}
    seeds_by_path = {}
    for label, (seeds, ofilter) in point["paths"].items():
        seeds_by_path[label] = seeds
        path_affects[label] = (
            dpa.get_all_downstream_scenes(seeds, oc, swc, seed_outcome_filter=ofilter)
            if seeds
            else set()
        )

    sizes = {l: len(a) for l, a in path_affects.items()}
    nonempty = {l: a for l, a in path_affects.items() if a}
    max_size = max(sizes.values()) if sizes else 0
    divergence = avg_pairwise_divergence(list(path_affects.values()))
    any_failure = any(seed_is_failure(seeds_by_path[l], scenes) for l in seeds_by_path)

    evidence = {
        "sizes": sizes,
        "max_size": max_size,
        "max_fraction": round(max_size / total_scenes, 3) if total_scenes else 0,
        "nonempty_paths": len(nonempty),
        "divergence": round(divergence, 3),
        "has_failure_variant": any_failure,
        "subset_overlap": has_subset_pair(list(path_affects.values())),
    }

    # Decision order
    if not nonempty:
        return "E_FLAT_LEAF", 0.0, evidence
    if max_size >= UPSTREAM_FRACTION * total_scenes:
        return "D_UPSTREAM_ARTIFACT", 0.0, evidence
    if any_failure:
        return "C_FAILURE_VARIANT", 0.0, evidence
    if len(nonempty) == 1:
        return "B_GATE", float(max_size), evidence
    # >=2 non-empty
    if evidence["subset_overlap"] or divergence < DIVERGENCE_MIN:
        return "B_WEAK_FORK", divergence, evidence
    return "A_TRUE_FORK", divergence, evidence


CATEGORY_LABEL = {
    "A_TRUE_FORK": "TRUE FORK       (>=2 sides, divergent - genuinely tool-worthy)",
    "B_GATE": "GATE            (presence/absence - one side has content)",
    "B_WEAK_FORK": "WEAK FORK       (>=2 sides but overlapping/subset)",
    "C_FAILURE_VARIANT": "FAILURE VARIANT (a side is a failure/dead-end, not a choice)",
    "D_UPSTREAM_ARTIFACT": "UPSTREAM ARTIFACT (lights up too much of the graph)",
    "E_FLAT_LEAF": "FLAT / LEAF     (all paths empty - flat by design or unwired)",
}
CATEGORY_ORDER = [
    "A_TRUE_FORK",
    "B_GATE",
    "B_WEAK_FORK",
    "C_FAILURE_VARIANT",
    "D_UPSTREAM_ARTIFACT",
    "E_FLAT_LEAF",
]


def resolve_paths(universe, map_arg):
    """
    Returns (graph_path, map_path_or_None).

    graph_path is universes/<universe>/<universe>.json (the gitignored serialized
    artifact). map_path is resolved per the docstring's precedence; it is optional
    — without it the audit still runs the universe-agnostic contrasts census.
    """
    graph_path = dpa.ROOT / "universes" / universe / f"{universe}.json"
    if map_arg:
        return graph_path, Path(map_arg)
    per_universe = dpa.ROOT / "data" / f"path-scene-map.{universe}.json"
    legacy = dpa.ROOT / "data" / "path-scene-map.json"
    if per_universe.exists():
        return graph_path, per_universe
    if universe == "curse-of-strahd" and legacy.exists():
        return graph_path, legacy
    return graph_path, None


def main():
    ap = argparse.ArgumentParser(description="Classify candidate decision points in a universe graph.")
    ap.add_argument(
        "--universe",
        default="curse-of-strahd",
        help="universe to audit (default: curse-of-strahd)",
    )
    ap.add_argument(
        "--map",
        default=None,
        help="path-scene-map JSON enabling Case B-split discovery (optional; "
        "auto-resolved per universe when omitted)",
    )
    args = ap.parse_args()

    graph_path, map_path = resolve_paths(args.universe, args.map)
    if not graph_path.exists():
        sys.exit(
            f"Graph not found: {graph_path}\n"
            f"Regenerate it first: python tools/serialize.py --universe {args.universe}"
        )
    graph = dpa.load_json(graph_path)
    has_map = map_path is not None and map_path.exists()
    path_map = dpa.load_json(map_path) if has_map else {}

    oc, swc = dpa.build_indexes(graph)
    scenes = scene_index(graph)
    total_scenes = len(scenes)

    points = discover_decision_points(graph, path_map)
    results = []
    for p in points:
        cat, score, ev = classify(p, scenes, oc, swc, total_scenes)
        results.append((cat, score, p, ev))

    map_note = (
        f"map {map_path.relative_to(dpa.ROOT)}"
        if has_map
        else "no map (contrasts census only)"
    )
    print(
        f"Decision-point audit - universe '{args.universe}' - "
        f"{total_scenes} scenes, {len(points)} candidate points - {map_note}"
    )
    print(
        f"Thresholds: upstream >= {UPSTREAM_FRACTION:.0%} of scenes, "
        f"true-fork divergence >= {DIVERGENCE_MIN:.2f} (Jaccard)\n"
    )

    by_cat = {c: [] for c in CATEGORY_ORDER}
    for cat, score, p, ev in results:
        by_cat[cat].append((score, p, ev))

    for cat in CATEGORY_ORDER:
        bucket = sorted(by_cat[cat], key=lambda x: -x[0])
        print(f"== {CATEGORY_LABEL[cat]} - {len(bucket)} ==")
        if not bucket:
            print("   (none)\n")
            continue
        for score, p, ev in bucket:
            name = p["id"].replace("contrasts:", "")
            print(f"   {name}  [{p['source']}]")
            print(
                f"        sizes={ev['sizes']}  nonempty={ev['nonempty_paths']}  "
                f"divergence={ev['divergence']}  max_frac={ev['max_fraction']}"
                + ("  FAILURE" if ev["has_failure_variant"] else "")
                + ("  SUBSET" if ev["subset_overlap"] else "")
            )
        print()

    tool_worthy = len(by_cat["A_TRUE_FORK"]) + len(by_cat["B_GATE"]) + len(
        by_cat["B_WEAK_FORK"]
    )
    true_forks = len(by_cat["A_TRUE_FORK"])
    print(
        f"Tool-worthy (TRUE FORK + GATE + WEAK FORK): {tool_worthy}  "
        f"(of which TRUE FORK: {true_forks}).  "
        f"Path-divergence ceiling for this universe: {true_forks} genuine fork(s)."
    )
    # The >=20 UI-ship gate is specific to the butterfly-effect tool, which only
    # consumes curse-of-strahd. For other universes this is a pure topology census.
    if args.universe == "curse-of-strahd":
        print(
            f"Butterfly-effect UI-ship gate: >=20 scenarios.  "
            f"{'MET' if tool_worthy >= 20 else 'NOT MET'}."
        )


if __name__ == "__main__":
    main()
