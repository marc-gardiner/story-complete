"""The Continuity write-back — immutable `eval_result` nodes from a conformance run.

Spec: `object.test-continuity` (`eval-result-written`), `scene.conformance-report-produced`.

A conformance run concludes by recording what it observed. Each `eval_result` carries the
scene it evaluated, the run date, the pass rate against the scene's declared threshold,
per-outcome detail keyed on stable outcome IDs, and — the field that makes the loop close
— **the scene's outcome-block hash at run time**.

That hash is the whole of BR-CT6. A scene edited after its last eval is *conformance
unknown*, not passing, and Pass 3 reports it without anyone having to remember. Proof, in
this system, knows when it has expired.

**An eval_result is never edited.** It is evidence, not a design artefact: a new run
writes a new node. `sealed: { on, sha }` records the node's own content hash at write
time so that BR-S21 can catch an edit rather than merely forbidding one in prose — the
self-model claimed immutability long before anything enforced it.

Writing the first eval_result freezes the outcome-block fingerprint permanently (ADR
0006). That is why the scope was re-pointed two steps before this module existed.
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.eval_writer", run_name="__main__")
    raise SystemExit(0)


import argparse
import datetime
import json
import sys
from pathlib import Path

from nsm._canonical import content_hash, outcome_block_hash
from nsm._node_io import load_nodes

_SECTIONS = ("What Was Tested", "What Passed", "What Failed", "Interpretation")


def _node_id(scene_id: str, run_date: str, index: int) -> str:
    """`eval_result.{scene-name}-{YYYY-MM-DD}-{NNN}` — the schema's declared pattern.

    The scene *name*, not the full node ID: the prefix is already `eval_result.`, and
    `eval_result.scene.foo-...` would put two type prefixes in one identifier.
    """
    name = scene_id.split(".", 1)[1] if "." in scene_id else scene_id
    return f"eval_result.{name}-{run_date}-{index:03d}"


def _next_index(directory: Path, scene_id: str, run_date: str) -> int:
    """The first index not already on disk. Two runs on one day are two records, not an
    overwrite — overwriting is the one thing an immutable record must never do."""
    index = 1
    while (directory / f"{_node_id(scene_id, run_date, index)}.md").exists():
        index += 1
    return index


def build_eval_result(
    scene_id: str,
    scene_raw: str,
    outcome_results: dict[str, str],
    threshold: float,
    run_date: str,
    node_id: str,
    owned_by: str = "continuity-pipeline",
) -> str:
    """Render one eval_result node. Pure: no filesystem, no clock.

    `outcome_results` maps stable outcome ID -> pass | fail | skip | unknown. The pass
    rate is computed over outcomes rather than over tests, because the outcome is what
    the spec declares and the test is only how it was checked — and because a scene's
    `pass_threshold` is stated in those terms.

    **The denominator is the outcomes a layer actually judged.** `skip` (no test asserts
    it) and `unknown` (a test asserts it but the suite reported no outcome) are both
    "not judged", and they are different facts, so both are recorded and neither is
    counted. Counting them would push the rate toward 0 on a coverage gap and toward 1
    on an unrun suite — an evidence record that moves with something other than the
    evidence. A scene where nothing was judged is `inconclusive`, not a pass at 0/0.
    """
    detail = [
        {"outcome_id": oid, "result": outcome_results[oid]}
        for oid in sorted(outcome_results)
    ]
    judged = [e for e in detail if e["result"] in ("pass", "fail")]
    passed = sum(1 for entry in judged if entry["result"] == "pass")
    pass_rate = round(passed / len(judged), 4) if judged else 0.0

    if not judged:
        # A run that answered nothing about this scene. `inconclusive` is the schema's
        # word for exactly that, and it is not a pass at 0/0.
        result = "inconclusive"
    else:
        result = "pass" if pass_rate >= threshold else "fail"

    header = {
        "id": node_id,
        "type": "eval_result",
        "version": "1.0",
        "status": "active",
        "owned_by": owned_by,
        "scene_id": scene_id,
        "run_date": run_date,
        "pass_rate": pass_rate,
        "threshold": threshold,
        "result": result,
        # The staleness anchor. Computed from the scene as it was at run time, which is
        # the only moment this claim is true of.
        "outcome_block_sha": outcome_block_hash(scene_raw),
        "outcome_detail": detail,
    }

    failed = [e["outcome_id"] for e in detail if e["result"] == "fail"]
    skipped = [e["outcome_id"] for e in detail if e["result"] == "skip"]
    unjudged = [e["outcome_id"] for e in detail if e["result"] == "unknown"]

    body = [
        f"# Eval Result: {scene_id} ({run_date})",
        "",
        "## What Was Tested",
        "",
        f"`{scene_id}` — {len(detail)} expected outcome(s), {len(judged)} judged by this "
        f"run, evaluated against a declared pass threshold of {threshold}.",
        "",
        "## What Passed",
        "",
    ]
    body += ([f"- `{e['outcome_id']}`" for e in detail if e["result"] == "pass"]
             or ["None."])
    body += ["", "## What Failed", ""]
    body += ([f"- `{oid}`" for oid in failed] or ["None."])
    if skipped:
        body += ["", f"Not asserted by any test: "
                     f"{', '.join('`' + s + '`' for s in skipped)}."]
    if unjudged:
        body += ["", f"Asserted but not judged by this run: "
                     f"{', '.join('`' + s + '`' for s in unjudged)}."]
    body += [
        "",
        "## Interpretation",
        "",
        (f"Pass rate {pass_rate} over {len(judged)} judged outcome(s) against threshold "
         f"{threshold} — **{result}**."
         if judged else
         "No outcome of this scene was judged by this run, so it is inconclusive "
         "rather than passing."),
        "",
        "This record is immutable. A new run writes a new node; if the scene's outcome "
        "block changes, this record's `outcome_block_sha` stops matching and the scene "
        "becomes conformance unknown rather than passing (BR-CT6).",
        "",
    ]

    draft = "```json\n" + json.dumps(header, indent=2, ensure_ascii=False) + "\n```\n\n" \
        + "\n".join(body)

    # Seal last, over the finished bytes. `sealed` is excluded from the content hash
    # (schema v1.16) for the same reason `ratified` is — a hash cannot include itself —
    # so stamping the block in cannot invalidate it.
    header["sealed"] = {"on": run_date, "sha": content_hash(draft)}
    sealed = "```json\n" + json.dumps(header, indent=2, ensure_ascii=False) + "\n```\n\n" \
        + "\n".join(body)
    return sealed


def write_back(
    report: dict,
    plan: dict,
    universe_dir: Path,
    run_date: str = "",
    dry_run: bool = False,
) -> list[tuple[str, str]]:
    """Write one eval_result per evaluated scene. Returns [(node_id, path)].

    Only scenes the run actually judged get a record. A scene the manifest never covered
    was not evaluated, and writing "0/0, inconclusive" for it would manufacture evidence
    of a run that did not happen — the same self-report Layer 0 exists to refuse.

    **This function records; it does not judge.** Per-outcome verdicts come from
    `report["outcome_results"]`, computed by `continuity_check._layer_3` where the tests
    and their outcomes both are. It used to derive them here from findings: one
    scene-level boolean (`threshold_missed`, true when any BR-CT8 finding existed) fanned
    across every outcome. BR-CT8 is computed from the pass rate over covering *tests* and
    carries no outcome_id, so a scene that missed its threshold recorded **every** outcome
    `fail` — including outcomes whose covering tests passed — and a scene that met it
    recorded every outcome `pass` even when covering tests failed. `pass_rate` was
    therefore always exactly 0.0 or 1.0 and never the observed rate. Fabricated evidence,
    in a node the architecture calls proof (BUG-05).
    """
    run_date = run_date or datetime.date.today().isoformat()
    out_dir = universe_dir / "eval_results"

    plan_scenes = {t["scene"]: t for t in plan.get("tests") or []}

    # A scene is evaluated when the run reached Layer 3 for it: coverage was resolved and
    # its outcomes were matched. Layer 2 failures and scenes Layer 3 could not run on are
    # not evaluations and get no record.
    if 3 not in report.get("layers_run", []):
        return []
    unknown = set(report.get("conformance_unknown") or [])

    if "outcome_results" not in report:
        raise ValueError(
            "the report carries no `outcome_results` — it predates report version 1.1. "
            "Refusing to write: the only way to produce per-outcome records from an "
            "older report is to infer them from scene-level findings, which is the "
            "fabrication this field exists to remove (BUG-05). Re-run "
            "continuity_check.py against the manifest."
        )
    judged_by_scene = report["outcome_results"] or {}

    # Scene paths from the loaded graph, not reconstructed from the ID. `_scene_path`
    # looked only at `universe_dir/scenes/{scene_id}.md` while `load_nodes` rglobs, so a
    # scene in a nested directory — or one whose filename differs from its declared id —
    # was not found, and the caller did a bare `continue`: an evaluated scene got no
    # record and no warning, silently losing the run's evidence (BUG-20).
    scene_paths = {
        nid: node.path for nid, node in load_nodes(universe_dir).items()
        if node.node_type == "scene"
    }

    written: list[tuple[str, str]] = []
    if not dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    for scene_id in sorted(plan_scenes):
        # Two kinds of conformance unknown. Layer 3 could not run on the scene, so it has
        # no outcome_results and nothing to record; or Layer 3 ran and some outcome had
        # no result (BUG-A01). The second is still an evaluation — its judged outcomes
        # are evidence, and its unjudged ones are recorded as `unknown`.
        if scene_id in unknown and scene_id not in judged_by_scene:
            continue
        scene = plan_scenes[scene_id]
        assertions = [a for a in scene.get("assertions") or [] if a.get("traceable")]
        if not assertions:
            continue

        per_outcome = judged_by_scene.get(scene_id) or {}
        outcome_results = {
            a["outcome_id"]: per_outcome.get(a["outcome_id"], "unknown")
            for a in assertions
        }

        scene_path = scene_paths.get(scene_id)
        if scene_path is None:
            raise FileNotFoundError(
                f"{scene_id} was judged by this run but no scene node with that id was "
                f"found under {universe_dir}. Refusing to write a partial set of "
                f"records: a missing input is not a reason to drop evidence quietly "
                f"(BUG-20)."
            )
        scene_raw = scene_path.read_text(encoding="utf-8")

        index = _next_index(out_dir, scene_id, run_date) if not dry_run else 1
        node_id = _node_id(scene_id, run_date, index)
        # Explicit None check, not `.get(..., 1.0)` or `X or 1.0`: an explicit
        # `pass_threshold: null` keeps the key present (BUG-C01), and `0.0` is
        # itself a legitimate, falsy-but-valid threshold `or 1.0` would override.
        threshold = scene.get("pass_threshold")
        threshold = threshold if threshold is not None else 1.0
        content = build_eval_result(
            scene_id=scene_id,
            scene_raw=scene_raw,
            outcome_results=outcome_results,
            threshold=threshold,
            run_date=run_date,
            node_id=node_id,
        )
        target = out_dir / f"{node_id}.md"
        if not dry_run:
            target.write_text(content, encoding="utf-8")
        written.append((node_id, str(target)))

    return written


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write immutable eval_result nodes from a Continuity report."
    )
    parser.add_argument("--report", type=Path, required=True,
                        help="continuity_check.py --format json output")
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--universe", required=True, help="universe directory name")
    parser.add_argument("--run-date", default="", help="YYYY-MM-DD (default: today)")
    parser.add_argument("--dry-run", action="store_true",
                        help="report what would be written without writing it")
    args = parser.parse_args()

    # BR-G12: shared handler, so a declared-but-absent root is a one-line exit 2
    # here exactly as it is from nsm-validate, rather than a traceback (BUG-11).
    from nsm._root import resolve_root_or_exit

    root = resolve_root_or_exit(Path.cwd())
    universe_dir = root / args.universe
    if not universe_dir.exists():
        print(f"Error: universe not found: {universe_dir}", file=sys.stderr)
        raise SystemExit(2)

    report = json.loads(args.report.read_text(encoding="utf-8"))
    plan = json.loads(args.plan.read_text(encoding="utf-8"))

    written = write_back(report, plan, universe_dir,
                         run_date=args.run_date, dry_run=args.dry_run)
    if not written:
        print("no scenes were evaluated — nothing written "
              "(a run that did not reach Layer 3 has nothing to record)")
        return
    verb = "would write" if args.dry_run else "wrote"
    print(f"{verb} {len(written)} eval_result node(s):")
    for node_id, path in written:
        print(f"  {node_id} -> {path}")


if __name__ == "__main__":
    main()
