"""The Continuity write-back — immutable eval_result nodes.

Spec: `object.test-continuity` (`eval-result-written`, `stale-eval-detected`) and
`scene.conformance-report-produced`. BR-CT6 and BR-S21 are enforced by validator passes
and carry `nsm/test/` fixtures; this module covers the *writer* — the tool that produces
the nodes those rules then police.
"""
import json
from pathlib import Path

import pytest

from nsm._canonical import content_hash, outcome_block_hash
from nsm._node_io import load_nodes
from nsm._pass1 import run_pass1
from tools.eval_writer import build_eval_result, write_back

_SCENE = """```json
{
  "id": "scene.alpha",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "pass_threshold": 1.0,
  "world_change": [
    { "id": "done", "description": "it happened", "outcome_type": "signal" }
  ],
  "expected_outcomes": [
    { "id": "scene.alpha/o1", "outcome": "**It works**" },
    { "id": "scene.alpha/o2", "outcome": "**It is logged**" }
  ]
}
```

# Scene: Alpha

## Expected Outcomes

- **It works**
- **It is logged**
"""


def _built(**overrides) -> str:
    kwargs = dict(
        scene_id="scene.alpha",
        scene_raw=_SCENE,
        outcome_results={"scene.alpha/o1": "pass", "scene.alpha/o2": "pass"},
        threshold=1.0,
        run_date="2026-07-18",
        node_id="eval_result.alpha-2026-07-18-001",
    )
    kwargs.update(overrides)
    return build_eval_result(**kwargs)


def _header(raw: str) -> dict:
    return json.loads(raw.split("```json\n", 1)[1].split("\n```", 1)[0])


# ── The record carries what the loop needs ──────────────────────────────────

@pytest.mark.scene("scene.conformance-report-produced",
                   asserts=["scene.conformance-report-produced/o2"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_the_record_carries_the_scenes_outcome_block_hash():
    """The staleness anchor, and the entire mechanism of BR-CT6."""
    header = _header(_built())
    assert header["outcome_block_sha"] == outcome_block_hash(_SCENE)


def test_outcome_detail_keys_on_stable_outcome_ids():
    header = _header(_built())
    assert [d["outcome_id"] for d in header["outcome_detail"]] == [
        "scene.alpha/o1", "scene.alpha/o2"]
    assert all("severity" not in d for d in header["outcome_detail"]), (
        "an eval_result reports what happened, not how much it mattered (ADR 0008)"
    )


def test_pass_rate_is_computed_over_outcomes_and_compared_to_the_threshold():
    header = _header(_built(
        outcome_results={"scene.alpha/o1": "pass", "scene.alpha/o2": "fail"}))
    assert header["pass_rate"] == 0.5
    assert header["result"] == "fail"


def test_a_run_that_evaluated_nothing_is_inconclusive_not_passing():
    """0/0 is not a pass. It is a run that answered nothing, and `inconclusive` is the
    schema's word for exactly that."""
    header = _header(_built(outcome_results={}))
    assert header["result"] == "inconclusive"
    assert header["pass_rate"] == 0.0


def test_a_sub_one_threshold_can_still_pass():
    header = _header(_built(
        threshold=0.5,
        outcome_results={"scene.alpha/o1": "pass", "scene.alpha/o2": "fail"}))
    assert header["result"] == "pass"


# ── The record is sealed against edits (BR-S21) ─────────────────────────────

def test_the_record_seals_itself_and_the_seal_verifies():
    """`sealed` is excluded from the content hash for the same reason `ratified` is —
    a hash cannot include itself — so stamping the block in cannot invalidate it."""
    raw = _built()
    header = _header(raw)
    assert header["sealed"]["sha"] == content_hash(raw)


def test_an_edited_record_fails_its_own_seal(tmp_path):
    """End to end: the writer's output, edited, blocks at Pass 1 (BR-S21)."""
    path = tmp_path / "eval_result.alpha-2026-07-18-001.md"
    path.write_text(_built(), encoding="utf-8")
    assert not [i for i in run_pass1(load_nodes(tmp_path))
                if i.rule_id == "schema.mutated-eval-result"]

    path.write_text(path.read_text(encoding="utf-8")
                    .replace('"pass_rate": 1.0', '"pass_rate": 0.4'), encoding="utf-8")
    blocks = [i for i in run_pass1(load_nodes(tmp_path))
              if i.rule_id == "schema.mutated-eval-result"]
    assert len(blocks) == 1
    assert blocks[0].field == "sealed.sha" and blocks[0].severity == "block"


def test_the_node_carries_the_required_narrative_sections():
    raw = _built()
    for section in ("## What Was Tested", "## What Passed",
                    "## What Failed", "## Interpretation"):
        assert section in raw, f"missing required section {section}"


def test_the_node_id_does_not_double_the_type_prefix():
    """`eval_result.scene.alpha-…` would put two type prefixes in one identifier."""
    assert _header(_built())["id"] == "eval_result.alpha-2026-07-18-001"


# ── write_back only records what was actually evaluated ─────────────────────

def _universe(tmp_path: Path) -> Path:
    universe = tmp_path / "demo"
    (universe / "scenes").mkdir(parents=True)
    (universe / "scenes" / "scene.alpha.md").write_text(_SCENE, encoding="utf-8")
    return universe


def _plan() -> dict:
    return {"tests": [{
        "scene": "scene.alpha", "status": "active", "pass_threshold": 1.0,
        "assertions": [
            {"outcome_id": "scene.alpha/o1", "outcome": "x", "traceable": True},
            {"outcome_id": "scene.alpha/o2", "outcome": "y", "traceable": True}],
        "adversarial": [], "nfr_checks": [], "layer_3_ready": True}]}


def _report(outcome_results=None, **overrides) -> dict:
    """A report as continuity_check now emits it (version 1.1).

    `outcome_results` is required and not defaulted to something cheerful: the writer
    records what a layer judged, and a report that judged nothing must not be turned
    into a record that says everything passed (BUG-05).
    """
    report = {
        "layers_run": [0, 1, 2, 3],
        "findings": [],
        "conformance_unknown": [],
        "outcome_results": {"scene.alpha": outcome_results} if outcome_results else {},
    }
    report.update(overrides)
    return report


_BOTH_PASSED = {"scene.alpha/o1": "pass", "scene.alpha/o2": "pass"}


@pytest.mark.scene("scene.conformance-report-produced",
                   asserts=["scene.conformance-report-produced/o2"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_write_back_writes_one_node_per_evaluated_scene(tmp_path):
    universe = _universe(tmp_path)
    written = write_back(_report(_BOTH_PASSED), _plan(), universe, run_date="2026-07-18")
    assert len(written) == 1
    assert Path(written[0][1]).exists()
    assert _header(Path(written[0][1]).read_text(encoding="utf-8"))["result"] == "pass"


def test_a_run_that_never_reached_layer_3_records_nothing(tmp_path):
    """Writing a record for a run that did not evaluate would manufacture evidence of a
    run that did not happen — the same self-report Layer 0 exists to refuse."""
    universe = _universe(tmp_path)
    report = _report(
        _BOTH_PASSED, layers_run=[0, 1, 2],
        findings=[{"rule": "BR-CT2", "scene": "scene.alpha", "outcome_id": ""}])
    assert write_back(report, _plan(), universe, run_date="2026-07-18") == []


def test_a_conformance_unknown_scene_gets_no_record(tmp_path):
    """Layer 3 could not run on the scene (no stable outcome IDs), so the report carries
    no outcome_results for it. Nothing was evaluated; nothing is recorded."""
    universe = _universe(tmp_path)
    report = _report(conformance_unknown=["scene.alpha"])
    assert write_back(report, _plan(), universe, run_date="2026-07-18") == []


def test_a_scene_unknown_for_an_unjudged_outcome_keeps_its_record(tmp_path):
    """BUG-A01 lists a scene as conformance unknown when Layer 3 ran on it but some
    outcome had no result. Its judged outcomes are still evidence — dropping the record
    would lose a real failure — and the unjudged one is recorded as unknown."""
    universe = _universe(tmp_path)
    report = _report({"scene.alpha/o1": "fail", "scene.alpha/o2": "unknown"},
                     conformance_unknown=["scene.alpha"])
    written = write_back(report, _plan(), universe, run_date="2026-07-18")
    assert len(written) == 1
    header = _header(Path(written[0][1]).read_text(encoding="utf-8"))
    assert {d["outcome_id"]: d["result"] for d in header["outcome_detail"]} == {
        "scene.alpha/o1": "fail", "scene.alpha/o2": "unknown"}
    assert header["result"] == "fail"


def test_an_unasserted_outcome_is_recorded_as_skip_not_pass(tmp_path):
    """BR-CT3 said no assertion carries this outcome. The run did not observe it, so
    recording it as passing would be the flattering self-report in miniature."""
    universe = _universe(tmp_path)
    report = _report({"scene.alpha/o1": "pass", "scene.alpha/o2": "skip"},
                     findings=[{"rule": "BR-CT3", "scene": "scene.alpha",
                                "outcome_id": "scene.alpha/o2"}])
    written = write_back(report, _plan(), universe, run_date="2026-07-18")
    detail = _header(Path(written[0][1]).read_text(encoding="utf-8"))["outcome_detail"]
    results = {d["outcome_id"]: d["result"] for d in detail}
    assert results == {"scene.alpha/o1": "pass", "scene.alpha/o2": "skip"}


def test_a_second_run_on_the_same_day_writes_a_second_node(tmp_path):
    """An eval_result is never edited — a new run writes a new node. Overwriting is the
    one thing an immutable record must not do."""
    universe = _universe(tmp_path)
    report = _report(_BOTH_PASSED)
    first = write_back(report, _plan(), universe, run_date="2026-07-18")
    second = write_back(report, _plan(), universe, run_date="2026-07-18")
    assert first[0][0].endswith("-001")
    assert second[0][0].endswith("-002")
    assert Path(first[0][1]).exists() and Path(second[0][1]).exists()


def test_dry_run_writes_nothing(tmp_path):
    universe = _universe(tmp_path)
    written = write_back(_report(_BOTH_PASSED), _plan(), universe,
                         run_date="2026-07-18", dry_run=True)
    assert written and not (universe / "eval_results").exists()


def test_written_nodes_validate(tmp_path):
    """The writer must not produce a node the engine would reject — schema v1.16 makes
    outcome_block_sha required, and a writer that omitted it would ship a blocking node."""
    universe = _universe(tmp_path)
    write_back(_report(_BOTH_PASSED), _plan(), universe, run_date="2026-07-18")
    issues = run_pass1(load_nodes(universe / "eval_results"))
    assert not [i for i in issues if i.severity == "block"], [i.reason for i in issues]


# ── BUG-05 — the record states what a layer observed, and nothing else ───────

def test_the_writer_refuses_a_report_that_carries_no_per_outcome_verdicts(tmp_path):
    """The one thing it must not do is fill the gap itself.

    It used to: one scene-level boolean (`threshold_missed`, true when any BR-CT8
    finding existed) fanned across every outcome. BR-CT8 is computed over covering
    *tests* and carries no outcome_id, so a scene missing its threshold recorded every
    outcome `fail` — including ones whose covering tests passed — and a scene meeting
    it recorded every outcome `pass` even when covering tests failed.
    """
    universe = _universe(tmp_path)
    stale = {"layers_run": [0, 1, 2, 3], "findings": [], "conformance_unknown": []}

    with pytest.raises(ValueError, match="outcome_results"):
        write_back(stale, _plan(), universe, run_date="2026-07-18")


def test_a_threshold_miss_does_not_fail_outcomes_whose_tests_passed(tmp_path):
    universe = _universe(tmp_path)
    report = _report(
        {"scene.alpha/o1": "pass", "scene.alpha/o2": "fail"},
        findings=[{"rule": "BR-CT8", "scene": "scene.alpha", "outcome_id": "",
                   "severity": "block"}])

    written = write_back(report, _plan(), universe, run_date="2026-07-18")
    header = _header(Path(written[0][1]).read_text(encoding="utf-8"))

    assert {d["outcome_id"]: d["result"] for d in header["outcome_detail"]} == {
        "scene.alpha/o1": "pass", "scene.alpha/o2": "fail"}
    assert header["pass_rate"] == 0.5, (
        f"pass_rate was {header['pass_rate']} — it used to be exactly 0.0 or 1.0 and "
        "never the observed rate, because every outcome inherited one scene-level "
        "boolean"
    )


def test_an_outcome_no_layer_judged_is_recorded_unknown_not_passed(tmp_path):
    """A collection-only run answers coverage, not pass/fail. Recording `pass` for it
    is BR-CT8's failure inside the evidence record."""
    universe = _universe(tmp_path)
    report = _report({"scene.alpha/o1": "unknown", "scene.alpha/o2": "unknown"})

    written = write_back(report, _plan(), universe, run_date="2026-07-18")
    header = _header(Path(written[0][1]).read_text(encoding="utf-8"))

    assert {d["result"] for d in header["outcome_detail"]} == {"unknown"}
    assert header["result"] == "inconclusive", (
        "a scene where nothing was judged is not a pass at 0/0"
    )


def test_unjudged_outcomes_are_outside_the_pass_rate(tmp_path):
    """Counting them would push the rate toward 0 on a coverage gap and toward 1 on an
    unrun suite — an evidence record moving with something other than the evidence."""
    universe = _universe(tmp_path)
    report = _report({"scene.alpha/o1": "pass", "scene.alpha/o2": "unknown"})

    written = write_back(report, _plan(), universe, run_date="2026-07-18")
    header = _header(Path(written[0][1]).read_text(encoding="utf-8"))

    assert header["pass_rate"] == 1.0
    assert header["result"] == "pass"


# ── BUG-20 — a judged scene the writer cannot locate is not dropped ──────────

def test_a_scene_in_a_nested_directory_is_still_found(tmp_path):
    """`_scene_path` reconstructed `universe_dir/scenes/{id}.md` while `load_nodes`
    rglobs, so any other layout produced a bare `continue` — an evaluated scene with
    no record and no warning."""
    universe = tmp_path / "demo"
    (universe / "scenes" / "act-one").mkdir(parents=True)
    (universe / "scenes" / "act-one" / "scene.alpha.md").write_text(
        _SCENE, encoding="utf-8")

    written = write_back(_report(_BOTH_PASSED), _plan(), universe,
                         run_date="2026-07-18")
    assert len(written) == 1


def test_a_filename_that_differs_from_the_declared_id_is_still_found(tmp_path):
    universe = tmp_path / "demo"
    (universe / "scenes").mkdir(parents=True)
    (universe / "scenes" / "scene.renamed-on-disk.md").write_text(
        _SCENE, encoding="utf-8")

    written = write_back(_report(_BOTH_PASSED), _plan(), universe,
                         run_date="2026-07-18")
    assert len(written) == 1


def test_a_judged_scene_that_cannot_be_located_raises(tmp_path):
    """Silent loss of the run's evidence, in the subsystem whose whole claim is that
    proof is recorded."""
    universe = tmp_path / "demo"
    (universe / "scenes").mkdir(parents=True)
    (universe / "scenes" / "scene.other.md").write_text(
        _SCENE.replace("scene.alpha", "scene.other"), encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="scene.alpha"):
        write_back(_report(_BOTH_PASSED), _plan(), universe, run_date="2026-07-18")
