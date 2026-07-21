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


@pytest.mark.scene("scene.conformance-report-produced",
                   asserts=["scene.conformance-report-produced/o2"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_write_back_writes_one_node_per_evaluated_scene(tmp_path):
    universe = _universe(tmp_path)
    report = {"layers_run": [0, 1, 2, 3], "findings": [], "conformance_unknown": []}
    written = write_back(report, _plan(), universe, run_date="2026-07-18")
    assert len(written) == 1
    assert Path(written[0][1]).exists()
    assert _header(Path(written[0][1]).read_text(encoding="utf-8"))["result"] == "pass"


def test_a_run_that_never_reached_layer_3_records_nothing(tmp_path):
    """Writing a record for a run that did not evaluate would manufacture evidence of a
    run that did not happen — the same self-report Layer 0 exists to refuse."""
    universe = _universe(tmp_path)
    report = {"layers_run": [0, 1, 2],
              "findings": [{"rule": "BR-CT2", "scene": "scene.alpha", "outcome_id": ""}],
              "conformance_unknown": []}
    assert write_back(report, _plan(), universe, run_date="2026-07-18") == []


def test_a_conformance_unknown_scene_gets_no_record(tmp_path):
    universe = _universe(tmp_path)
    report = {"layers_run": [0, 1, 2, 3], "findings": [],
              "conformance_unknown": ["scene.alpha"]}
    assert write_back(report, _plan(), universe, run_date="2026-07-18") == []


def test_an_unasserted_outcome_is_recorded_as_skip_not_pass(tmp_path):
    """BR-CT3 said no assertion carries this outcome. The run did not observe it, so
    recording it as passing would be the flattering self-report in miniature."""
    universe = _universe(tmp_path)
    report = {"layers_run": [0, 1, 2, 3], "conformance_unknown": [], "findings": [
        {"rule": "BR-CT3", "scene": "scene.alpha", "outcome_id": "scene.alpha/o2"}]}
    written = write_back(report, _plan(), universe, run_date="2026-07-18")
    detail = _header(Path(written[0][1]).read_text(encoding="utf-8"))["outcome_detail"]
    results = {d["outcome_id"]: d["result"] for d in detail}
    assert results == {"scene.alpha/o1": "pass", "scene.alpha/o2": "skip"}


def test_a_second_run_on_the_same_day_writes_a_second_node(tmp_path):
    """An eval_result is never edited — a new run writes a new node. Overwriting is the
    one thing an immutable record must not do."""
    universe = _universe(tmp_path)
    report = {"layers_run": [0, 1, 2, 3], "findings": [], "conformance_unknown": []}
    first = write_back(report, _plan(), universe, run_date="2026-07-18")
    second = write_back(report, _plan(), universe, run_date="2026-07-18")
    assert first[0][0].endswith("-001")
    assert second[0][0].endswith("-002")
    assert Path(first[0][1]).exists() and Path(second[0][1]).exists()


def test_dry_run_writes_nothing(tmp_path):
    universe = _universe(tmp_path)
    report = {"layers_run": [0, 1, 2, 3], "findings": [], "conformance_unknown": []}
    written = write_back(report, _plan(), universe, run_date="2026-07-18", dry_run=True)
    assert written and not (universe / "eval_results").exists()


def test_written_nodes_validate(tmp_path):
    """The writer must not produce a node the engine would reject — schema v1.16 makes
    outcome_block_sha required, and a writer that omitted it would ship a blocking node."""
    universe = _universe(tmp_path)
    report = {"layers_run": [0, 1, 2, 3], "findings": [], "conformance_unknown": []}
    write_back(report, _plan(), universe, run_date="2026-07-18")
    issues = run_pass1(load_nodes(universe / "eval_results"))
    assert not [i for i in issues if i.severity == "block"], [i.reason for i in issues]
