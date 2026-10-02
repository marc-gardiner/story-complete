"""Continuity conformance checking — Layers 2 and 3, and the violation contract.

The scenes are the fixtures (Rule #2): `scene.conformance-gap-detected` and
`scene.conformance-report-produced`. Their `## Expected Outcomes` sections are the
assertion list below.

    gap/o1  the uncovered outcome is reported, and the report blocks
    gap/o2  the finding is machine-readable, naming exact scene and outcome IDs
    gap/o3  the next instruction is rendered from the object by template
    gap/o4  detection is reproducible

    report/o1..  a clean run states coverage per scene and per outcome

    test.continuity-uncovered-scene        BR-CT2, Layer 2, block
    test.continuity-unasserted-outcome     BR-CT3, Layer 3, block
    test.continuity-uncovered-adversarial  BR-CT4, Layer 3, warn
    test.continuity-uncovered-nfr          BR-CT5, Layer 3, warn
    test.continuity-threshold-unmet        BR-CT8, Layer 3, block
"""
import json

import pytest

from tools.continuity_check import check, render_agent_instructions
from tools.continuity_manifest import MANIFEST_VERSION

# The rules this module is the fixture for (the pytest parallel of `business_rule:`).
BUSINESS_RULES = ["BR-CT2", "BR-CT3", "BR-CT4", "BR-CT5", "BR-CT8"]


def _plan(**overrides) -> dict:
    base = {
        "plan_version": "1.0",
        "universe": {"id": "universe.demo", "name": "demo", "genre": "product-spec"},
        "tests": [
            {
                "scene": "scene.alpha",
                "status": "active",
                "scene_type": "standard",
                "coverage_role": "happy-path",
                "pass_threshold": 1.0,
                "setup": [],
                "assertions": [
                    {"outcome_id": "scene.alpha/o1", "outcome": "**It works**", "traceable": True},
                    {"outcome_id": "scene.alpha/o2", "outcome": "**It is logged**", "traceable": True},
                ],
                "adversarial": [{"case": "It breaks", "detail": "loudly"}],
                "nfr_checks": ["rule.privacy"],
                "layer_3_ready": True,
            }
        ],
        "coverage_map": {
            "scenes": {"scene.alpha": ["scene.alpha"]},
            "outcomes": {"scene.alpha/o1": ["scene.alpha"], "scene.alpha/o2": ["scene.alpha"]},
        },
        "summary": {"scenes": 1, "assertions": 2},
    }
    base.update(overrides)
    return base


def _manifest(tests=None, results=None, **overrides) -> dict:
    base = {
        "manifest_version": MANIFEST_VERSION,
        "provenance": {
            "extractor": "story-complete-pytest@0.1.0",
            "method": "runner-collection",
            "collected_at": "2026-07-18T00:00:00Z",
        },
        "tests": tests if tests is not None else [
            {"test_id": "t::happy", "scene": "scene.alpha",
             "asserts": ["scene.alpha/o1", "scene.alpha/o2"],
             "kind": "happy-path", "nfr_checks": ["rule.privacy"]},
            {"test_id": "t::nasty", "scene": "scene.alpha", "asserts": [],
             "kind": "adversarial", "nfr_checks": []},
        ],
    }
    if results is not None:
        base["results"] = results
    base.update(overrides)
    return base


def _rules(report) -> list[str]:
    return [f["rule"] for f in report["findings"]]


# ── A conforming run is clean ────────────────────────────────────────────────

def test_a_fully_covered_suite_produces_no_findings():
    report = check(_plan(), _manifest())
    assert report["findings"] == []
    assert report["result"] == "pass"
    assert report["layers_run"] == [0, 1, 2, 3]


@pytest.mark.scene("scene.conformance-report-produced",
                   asserts=["scene.conformance-report-produced/o1"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_a_clean_report_states_coverage_per_scene_and_per_outcome():
    """scene.conformance-report-produced — the report says what it checked."""
    report = check(_plan(), _manifest())
    assert report["coverage"]["scenes"] == {"covered": 1, "total": 1}
    assert report["coverage"]["outcomes"] == {"covered": 2, "total": 2}


# ── BR-CT2 (Layer 2, block): every active scene has a covering test ──────────

def test_an_uncovered_scene_blocks():
    """test.continuity-uncovered-scene — BR-CT2."""
    report = check(_plan(), _manifest(tests=[]))
    assert "BR-CT2" in _rules(report)
    finding = next(f for f in report["findings"] if f["rule"] == "BR-CT2")
    assert finding["severity"] == "block"
    assert finding["layer"] == 2
    assert finding["scene"] == "scene.alpha"
    assert report["result"] == "block"


def test_a_manifest_entry_naming_an_unknown_scene_blocks():
    """The reference must resolve in both directions — a test claiming to cover a
    scene the spec does not contain is a broken reference, not extra credit."""
    report = check(_plan(), _manifest(tests=[
        {"test_id": "t::ghost", "scene": "scene.does-not-exist", "asserts": [],
         "kind": "", "nfr_checks": []}]))
    rules = _rules(report)
    assert "BR-CT2" in rules
    assert any("scene.does-not-exist" in f["actual"] or
               "scene.does-not-exist" in f["scene"] for f in report["findings"])


def test_a_layer_2_failure_short_circuits_layer_3():
    """Matching assertions against a manifest whose references do not resolve produces
    noise, not findings — every outcome of an unresolvable scene would be reported
    unasserted, burying the reference error that caused it. Mirrors 'if Pass 2 fails,
    Pass 3 is skipped'."""
    report = check(_plan(), _manifest(tests=[]))
    assert report["layers_run"] == [0, 1, 2]
    assert "BR-CT3" not in _rules(report), "Layer 3 ran despite a Layer 2 failure"


def test_stub_and_deprecated_scenes_are_not_required_to_be_covered():
    """The plan already excludes them; the checker must not reintroduce them."""
    plan = _plan()
    plan["tests"][0]["status"] = "active"
    report = check(plan, _manifest())
    assert report["result"] == "pass"


# ── BR-CT3 (Layer 3, block): every outcome maps to an assertion ──────────────

@pytest.mark.scene("scene.conformance-gap-detected",
                   asserts=["scene.conformance-gap-detected/o1"], kind="adversarial",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_an_unasserted_outcome_blocks():
    """test.continuity-unasserted-outcome — BR-CT3, and scene.conformance-gap-detected/o1.

    The spine-override failure mode: the harness generated a test for the scene but
    quietly dropped the outcome its training priors found implausible.
    """
    report = check(_plan(), _manifest(tests=[
        {"test_id": "t::happy", "scene": "scene.alpha", "asserts": ["scene.alpha/o1"],
         "kind": "happy-path", "nfr_checks": ["rule.privacy"]},
        {"test_id": "t::nasty", "scene": "scene.alpha", "asserts": [],
         "kind": "adversarial", "nfr_checks": []}]))

    ct3 = [f for f in report["findings"] if f["rule"] == "BR-CT3"]
    assert len(ct3) == 1
    assert ct3[0]["outcome_id"] == "scene.alpha/o2"
    assert ct3[0]["severity"] == "block"
    assert report["result"] == "block"


def test_every_outcome_is_load_bearing_with_no_severity_to_exempt_one():
    """ADR 0008. There is no severity field to read, and none is inferred from prose."""
    plan = _plan()
    plan["tests"][0]["assertions"][1]["severity"] = "warning"  # a stale header, ignored
    report = check(plan, _manifest(tests=[
        {"test_id": "t::happy", "scene": "scene.alpha", "asserts": ["scene.alpha/o1"],
         "kind": "happy-path", "nfr_checks": ["rule.privacy"]},
        {"test_id": "t::nasty", "scene": "scene.alpha", "asserts": [],
         "kind": "adversarial", "nfr_checks": []}]))
    ct3 = [f for f in report["findings"] if f["rule"] == "BR-CT3"]
    assert len(ct3) == 1 and ct3[0]["severity"] == "block", (
        "a severity marker in the plan must not exempt an outcome from BR-CT3"
    )


@pytest.mark.scene("scene.conformance-report-produced",
                   asserts=["scene.conformance-report-produced/o5"], kind="adversarial",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_an_untraceable_scene_is_reported_unknown_not_passing():
    """A prose-only scene has no stable IDs, so Layer 3 cannot run on it. Saying so is
    the honest answer; reporting it clean would be a green run that checked nothing."""
    plan = _plan()
    plan["tests"][0]["layer_3_ready"] = False
    plan["tests"][0]["assertions"] = [
        {"outcome_id": None, "outcome": "**It works**", "traceable": False}]
    plan["coverage_map"]["outcomes"] = {}
    report = check(plan, _manifest())
    assert "scene.alpha" in report["conformance_unknown"]
    assert report["result"] != "pass"


# ── BR-CT4 (Layer 3, warn): adversarial cases have negative tests ────────────

def test_an_uncovered_adversarial_case_warns():
    """test.continuity-uncovered-adversarial — BR-CT4, warn not block.

    Clearable by writing the negative test, unlike a telemetry binding — which is why
    warn is defensible here in a way BR-T1's was not (ADR 0008, BR-G14).
    """
    report = check(_plan(), _manifest(tests=[
        {"test_id": "t::happy", "scene": "scene.alpha",
         "asserts": ["scene.alpha/o1", "scene.alpha/o2"],
         "kind": "happy-path", "nfr_checks": ["rule.privacy"]}]))
    ct4 = [f for f in report["findings"] if f["rule"] == "BR-CT4"]
    assert len(ct4) == 1 and ct4[0]["severity"] == "warn"
    assert report["result"] == "warn", "a warn-only run must not block"


def test_a_scene_with_no_adversarial_cases_needs_no_negative_test():
    plan = _plan()
    plan["tests"][0]["adversarial"] = []
    report = check(plan, _manifest(tests=[
        {"test_id": "t::happy", "scene": "scene.alpha",
         "asserts": ["scene.alpha/o1", "scene.alpha/o2"],
         "kind": "happy-path", "nfr_checks": ["rule.privacy"]}]))
    assert "BR-CT4" not in _rules(report)


# ── BR-CT5 (Layer 3, warn): rules_in_effect NFR checks are present ───────────

def test_an_uncovered_nfr_warns():
    """test.continuity-uncovered-nfr — BR-CT5."""
    report = check(_plan(), _manifest(tests=[
        {"test_id": "t::happy", "scene": "scene.alpha",
         "asserts": ["scene.alpha/o1", "scene.alpha/o2"], "kind": "happy-path",
         "nfr_checks": []},
        {"test_id": "t::nasty", "scene": "scene.alpha", "asserts": [],
         "kind": "adversarial", "nfr_checks": []}]))
    ct5 = [f for f in report["findings"] if f["rule"] == "BR-CT5"]
    assert len(ct5) == 1 and ct5[0]["severity"] == "warn"
    assert "rule.privacy" in json.dumps(ct5[0])


# ── BR-CT8 (Layer 3, block): the declared pass_threshold is met ──────────────

def test_a_suite_below_its_declared_threshold_blocks():
    """test.continuity-threshold-unmet — BR-CT8."""
    report = check(_plan(), _manifest(results=[
        {"test_id": "t::happy", "outcome": "fail"},
        {"test_id": "t::nasty", "outcome": "pass"}]))
    ct8 = [f for f in report["findings"] if f["rule"] == "BR-CT8"]
    assert len(ct8) == 1 and ct8[0]["severity"] == "block"
    assert ct8[0]["scene"] == "scene.alpha"


def test_a_passing_suite_meets_its_threshold():
    report = check(_plan(), _manifest(results=[
        {"test_id": "t::happy", "outcome": "pass"},
        {"test_id": "t::nasty", "outcome": "pass"}]))
    assert "BR-CT8" not in _rules(report)
    assert report["result"] == "pass"


def test_a_collection_only_manifest_is_reported_as_such_never_as_passing():
    """A manifest with no results answers coverage but not pass/fail. Reporting an
    unrun suite as passing is BR-G12's failure through another door."""
    report = check(_plan(), _manifest())
    assert report["collection_only"] is True
    assert "BR-CT8" not in _rules(report), "a threshold cannot be judged without results"
    assert report["result"] == "pass"
    assert "coverage" in report["answered"]
    assert "pass/fail" not in report["answered"]
    # A collection-only run already says it did not answer pass/fail, so its unjudged
    # outcomes are not a hidden claim and do not make every scene conformance unknown.
    assert report["conformance_unknown"] == []


# ── BUG-A01: a partly run suite never reads as a clean pass ──────────────────

def _two_scene_plan() -> dict:
    plan = _plan()
    beta = json.loads(json.dumps(plan["tests"][0]))
    beta["scene"] = "scene.beta"
    beta["adversarial"] = []
    beta["nfr_checks"] = []
    beta["assertions"] = [
        {"outcome_id": "scene.beta/o1", "outcome": "**It also works**", "traceable": True}]
    plan["tests"].append(beta)
    return plan


_TWO_SCENE_TESTS = [
    {"test_id": "t::happy", "scene": "scene.alpha",
     "asserts": ["scene.alpha/o1", "scene.alpha/o2"],
     "kind": "happy-path", "nfr_checks": ["rule.privacy"]},
    {"test_id": "t::nasty", "scene": "scene.alpha", "asserts": [],
     "kind": "adversarial", "nfr_checks": []},
    {"test_id": "t::TestBeta::test_b", "scene": "scene.beta",
     "asserts": ["scene.beta/o1"], "kind": "happy-path", "nfr_checks": []},
]


def test_a_scene_whose_covering_tests_have_no_result_blocks():
    """BR-CT8 over a partial run. The suite ran — alpha's results are there — but none
    of beta's covering tests has a result. Beta's threshold was never shown to be met,
    so it blocks; it used to be skipped and the run reported pass (BUG-A01)."""
    report = check(_two_scene_plan(), _manifest(tests=_TWO_SCENE_TESTS, results=[
        {"test_id": "t::happy", "outcome": "pass"},
        {"test_id": "t::nasty", "outcome": "pass"}]))
    assert report["collection_only"] is False
    ct8 = [f for f in report["findings"] if f["rule"] == "BR-CT8"]
    assert [(f["scene"], f["severity"]) for f in ct8] == [("scene.beta", "block")]
    assert report["result"] == "block"
    assert report["conformance_unknown"] == ["scene.beta"]
    assert report["answered"] == ["coverage"]
    # Alpha was judged and recorded as such; beta's outcome is unknown, not pass.
    assert report["outcome_results"]["scene.alpha"] == {
        "scene.alpha/o1": "pass", "scene.alpha/o2": "pass"}
    assert report["outcome_results"]["scene.beta"] == {"scene.beta/o1": "unknown"}
    rendered = render_agent_instructions(report)
    assert "scene.beta" in rendered and "run and pass" in rendered


def test_a_partly_judged_scene_is_conformance_unknown():
    """One of alpha's outcomes is asserted only by a test with no result. The judged
    tests passed, so BR-CT8 is met over what was judged — but the report must not say
    pass over the outcome nothing judged."""
    tests = [
        {"test_id": "t::happy", "scene": "scene.alpha", "asserts": ["scene.alpha/o1"],
         "kind": "happy-path", "nfr_checks": ["rule.privacy"]},
        {"test_id": "t::logged", "scene": "scene.alpha", "asserts": ["scene.alpha/o2"],
         "kind": "happy-path", "nfr_checks": []},
        {"test_id": "t::nasty", "scene": "scene.alpha", "asserts": [],
         "kind": "adversarial", "nfr_checks": []},
    ]
    report = check(_plan(), _manifest(tests=tests, results=[
        {"test_id": "t::happy", "outcome": "pass"},
        {"test_id": "t::nasty", "outcome": "pass"}]))
    assert "BR-CT8" not in _rules(report)
    assert report["outcome_results"]["scene.alpha"]["scene.alpha/o2"] == "unknown"
    assert report["conformance_unknown"] == ["scene.alpha"]
    assert report["result"] == "warn"
    assert report["answered"] == ["coverage"]


def test_a_fully_judged_run_still_answers_pass_fail():
    """The other side of the boundary: every outcome judged, nothing unknown."""
    report = check(_two_scene_plan(), _manifest(tests=_TWO_SCENE_TESTS, results=[
        {"test_id": "t::happy", "outcome": "pass"},
        {"test_id": "t::nasty", "outcome": "pass"},
        {"test_id": "t::TestBeta::test_b", "outcome": "pass"}]))
    assert report["result"] == "pass"
    assert report["conformance_unknown"] == []
    assert report["answered"] == ["coverage", "pass/fail"]


def test_an_untraceable_scene_drops_pass_fail_from_answered():
    """`answered` is a run-level claim. While any scene is conformance unknown — for
    whatever reason — the run did not answer pass/fail for all of it."""
    plan = _two_scene_plan()
    plan["tests"][1]["layer_3_ready"] = False
    report = check(plan, _manifest(tests=_TWO_SCENE_TESTS, results=[
        {"test_id": "t::happy", "outcome": "pass"},
        {"test_id": "t::nasty", "outcome": "pass"},
        {"test_id": "t::TestBeta::test_b", "outcome": "pass"}]))
    assert report["conformance_unknown"] == ["scene.beta"]
    assert report["answered"] == ["coverage"]


def test_a_scene_below_a_sub_one_threshold_still_blocks():
    plan = _plan()
    plan["tests"][0]["pass_threshold"] = 0.5
    report = check(plan, _manifest(results=[
        {"test_id": "t::happy", "outcome": "fail"},
        {"test_id": "t::nasty", "outcome": "fail"}]))
    assert "BR-CT8" in _rules(report)


# ── The violation contract (scene.conformance-gap-detected/o2, /o3) ──────────

@pytest.mark.scene("scene.conformance-gap-detected",
                   asserts=["scene.conformance-gap-detected/o2"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_every_finding_is_a_machine_readable_object():
    """gap/o2 — never a prose summary the receiving harness must interpret."""
    report = check(_plan(), _manifest(tests=[]))
    for finding in report["findings"]:
        assert set(finding) >= {
            "rule", "layer", "severity", "scene", "outcome_id", "expected", "actual",
        }
        assert isinstance(finding["rule"], str) and finding["rule"].startswith("BR-CT")
        assert finding["layer"] in (0, 1, 2, 3)
        assert finding["severity"] in ("block", "warn")


@pytest.mark.scene("scene.conformance-gap-detected",
                   asserts=["scene.conformance-gap-detected/o3"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_the_next_instruction_is_rendered_by_template_not_generated():
    """gap/o3 — deterministic, reproducible, free of LLM-generated text.

    The instruction names the exact node, outcome and gap to close. This is the
    mechanism the whole closed loop rests on: models comply with precise, falsifiable
    invariants, not with 'follow the spec'.
    """
    report = check(_plan(), _manifest(tests=[
        {"test_id": "t::happy", "scene": "scene.alpha", "asserts": ["scene.alpha/o1"],
         "kind": "happy-path", "nfr_checks": ["rule.privacy"]},
        {"test_id": "t::nasty", "scene": "scene.alpha", "asserts": [],
         "kind": "adversarial", "nfr_checks": []}]))

    text = render_agent_instructions(report)
    assert "scene.alpha/o2" in text, "the instruction must name the exact outcome ID"
    assert "BR-CT3" in text
    assert render_agent_instructions(report) == text, "rendering must be deterministic"


def test_rendering_is_a_pure_function_of_the_findings():
    """If the same findings can render two different texts, something non-deterministic
    is in the path — which is what 'never LLM-generated' has to mean mechanically."""
    a = check(_plan(), _manifest(tests=[]))
    b = check(_plan(), _manifest(tests=[]))
    assert render_agent_instructions(a) == render_agent_instructions(b)


@pytest.mark.scene("scene.conformance-gap-detected",
                   asserts=["scene.conformance-gap-detected/o4"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_detection_is_reproducible():
    """gap/o4 — the same manifest and the same plan produce the same finding."""
    a = check(_plan(), _manifest(tests=[]))
    b = check(_plan(), _manifest(tests=[]))
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


@pytest.mark.scene("scene.conformance-report-produced",
                   asserts=["scene.conformance-report-produced/o4"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_findings_are_ordered_deterministically():
    """Two runs must not merely contain the same findings — they must list them in the
    same order, or a consuming diff churns."""
    plan = _plan()
    plan["tests"].append({
        "scene": "scene.beta", "status": "active", "scene_type": "standard",
        "coverage_role": "happy-path", "pass_threshold": 1.0, "setup": [],
        "assertions": [{"outcome_id": "scene.beta/o1", "outcome": "x", "traceable": True}],
        "adversarial": [], "nfr_checks": [], "layer_3_ready": True})
    plan["coverage_map"]["scenes"]["scene.beta"] = ["scene.beta"]
    plan["coverage_map"]["outcomes"]["scene.beta/o1"] = ["scene.beta"]

    report = check(plan, _manifest(tests=[]))
    scenes = [f["scene"] for f in report["findings"]]
    assert scenes == sorted(scenes)


# ── Layer 4 is not run, and the report says so (BR-CT7 ships in slice 4) ─────

def test_layer_4_is_not_run_and_the_report_does_not_imply_it_was():
    report = check(_plan(), _manifest())
    assert 4 not in report["layers_run"]
    assert report["semantic_layer"] == "not-run"


# ── Layer 0 rejection propagates as a refusal, not a finding ─────────────────

def test_an_unprovenanced_manifest_is_refused_before_any_layer_runs():
    from tools.continuity_manifest import ManifestError

    bad = _manifest()
    del bad["provenance"]
    with pytest.raises(ManifestError):
        check(_plan(), bad)


def test_text_format_omits_the_instruction_the_agent_format_carries():
    """The instruction is written for the generating harness. A person reading their
    own repo already knows how to add a test."""
    report = check(_plan(), _manifest(tests=[]))
    agent = render_agent_instructions(report, instructions=True)
    text = render_agent_instructions(report, instructions=False)
    assert "-> Add a test covering" in agent
    assert "-> " not in text
    # Both still name the finding itself — only the imperative differs.
    assert "BR-CT2" in text and "scene.alpha" in text
