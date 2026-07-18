"""Continuity generation mode — the spec is `scene.test-suite-generated`.

The scene is the fixture (Rule #2), so these tests are that scene's `## Expected
Outcomes` and `## When It Goes Wrong` sections made executable. Each test names the
stable outcome ID it covers, which is the same traceability contract the generated
plan itself carries.

    o1  every active scene has exactly one stub          blocking
    o2  every assertion carries its stable outcome ID    blocking
    o3  generation is deterministic                      blocking
    o4  adversarial cases and NFR checks carried through warning

    WIGW-1  refuses to generate from a universe that does not validate
    WIGW-2  outcomes without stable IDs are marked untraceable, not dropped
"""
import json
from pathlib import Path

import pytest

from tools.continuity_plan import (
    SpecNotValidError,
    build_plan,
    generate,
)

_ROOT = Path(__file__).resolve().parent.parent
_THREE_PIGS = _ROOT / "universes" / "three-pigs"


@pytest.fixture(scope="module")
def plan() -> dict:
    return generate(_THREE_PIGS, "three-pigs")


def _scenes(universe_dir: Path) -> list[dict]:
    from tools.serialize import build_universe_payload
    _, nodes, _ = build_universe_payload(universe_dir, universe_dir.name)
    return [
        n for n in nodes
        if n["type"] == "scene" and n["status"] not in ("stub", "deprecated")
    ]


# ── o1: every active scene has exactly one stub ──────────────────────────────

def test_every_active_scene_has_a_stub(plan):
    """scene.test-suite-generated/o1 — no scene is silently skipped."""
    covered = [t["scene"] for t in plan["tests"]]
    expected = {s["id"] for s in _scenes(_THREE_PIGS)}
    assert set(covered) == expected, (
        f"missing stubs: {expected - set(covered)}; "
        f"unexpected stubs: {set(covered) - expected}"
    )


def test_stubs_are_deduplicated(plan):
    """scene.test-suite-generated/o1 — exactly one, not at least one."""
    covered = [t["scene"] for t in plan["tests"]]
    assert len(covered) == len(set(covered)), "a scene was emitted more than once"


def test_stub_scenes_are_not_stubs_or_deprecated(plan):
    """A stub node has nothing to assert; generating for it invents coverage."""
    statuses = {t["scene"]: t["status"] for t in plan["tests"]}
    assert not [s for s, st in statuses.items() if st in ("stub", "deprecated")]


# ── o2: every assertion carries its stable outcome ID ────────────────────────

def test_every_assertion_carries_an_outcome_id(plan):
    """scene.test-suite-generated/o2 — traceability at generation time."""
    for test in plan["tests"]:
        for assertion in test["assertions"]:
            assert assertion.get("outcome_id"), (
                f"{test['scene']}: assertion without an outcome_id: {assertion}"
            )


def test_outcome_ids_are_unique_across_the_plan(plan):
    """A duplicate outcome ID makes the coverage join ambiguous (cf. BR-S20)."""
    ids = [
        a["outcome_id"]
        for t in plan["tests"]
        for a in t["assertions"]
        if a.get("traceable")
    ]
    assert len(ids) == len(set(ids)), "duplicate outcome ID across the plan"


def test_coverage_map_is_set_arithmetic_over_stable_ids(plan):
    """coverage-map-computed — scene -> tests, outcome -> assertions."""
    cov = plan["coverage_map"]
    assert set(cov["scenes"]) == {t["scene"] for t in plan["tests"]}
    traceable = {
        a["outcome_id"]
        for t in plan["tests"]
        for a in t["assertions"]
        if a.get("traceable")
    }
    assert set(cov["outcomes"]) == traceable


# ── o3: generation is deterministic ──────────────────────────────────────────

def test_generation_is_deterministic():
    """scene.test-suite-generated/o3 — same universe, same bytes, every run."""
    a = generate(_THREE_PIGS, "three-pigs")
    b = generate(_THREE_PIGS, "three-pigs")
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_plan_carries_no_wallclock_timestamp(plan):
    """The serialized universe stamps `generated_at`; propagating it kills o3."""
    assert "generated_at" not in json.dumps(plan), (
        "a wall-clock timestamp leaked into the plan — generation is no longer "
        "reproducible, and the golden fixture would churn on every run"
    )


# ── o4: adversarial cases and NFR checks are carried through ─────────────────

def test_adversarial_cases_are_carried_through(plan):
    """scene.test-suite-generated/o4 — When It Goes Wrong is not dropped."""
    with_adversarial = [t for t in plan["tests"] if t["adversarial"]]
    assert with_adversarial, "no scene carried an adversarial case; three-pigs has them"


def test_nfr_checks_come_from_rules_in_effect(plan):
    """scene.test-suite-generated/o4 — rules_in_effect becomes NFR checks."""
    with_nfr = [t for t in plan["tests"] if t["nfr_checks"]]
    assert with_nfr, "no scene carried an NFR check; three-pigs declares rules_in_effect"
    for test in with_nfr:
        for rule_id in test["nfr_checks"]:
            assert rule_id.startswith("rule."), f"not a rule node ID: {rule_id}"


def test_setup_chain_comes_from_typed_preconditions(plan):
    """The setup chain is resolved from upstream world_change, not invented."""
    chained = [
        t for t in plan["tests"]
        if any("from" in step for step in t["setup"])
    ]
    assert chained, "no scene resolved a typed precondition to an upstream outcome"
    for test in chained:
        for step in test["setup"]:
            if "from" in step:
                assert step.get("outcome"), f"{test['scene']}: chained step without outcome"


def test_pass_threshold_is_carried_from_the_scene(plan):
    for test in plan["tests"]:
        assert isinstance(test["pass_threshold"], (int, float))
        assert 0.0 <= test["pass_threshold"] <= 1.0


# ── WIGW-1: refuses to generate from a universe that does not validate ───────

def test_refuses_to_generate_from_an_invalid_universe(tmp_path):
    """An incoherent graph cannot be a conformance baseline.

    A scene whose id prefix contradicts its type is a Pass 1 blocking failure.
    """
    universe = tmp_path / "broken"
    (universe / "scenes").mkdir(parents=True)
    (universe / "scenes" / "scene.broken.md").write_text(
        '```json\n{"id": "character.wrong-prefix", "type": "scene", "status": "active"}\n```\n\n# Broken\n',
        encoding="utf-8",
    )

    with pytest.raises(SpecNotValidError) as exc:
        generate(universe, "broken")

    assert "conformance baseline" in str(exc.value).lower()


# ── WIGW-2: prose-only outcomes are marked untraceable, never dropped ────────

def test_prose_only_outcomes_are_marked_untraceable(tmp_path):
    """Layer 3 cannot run on them — the plan says so rather than degrading."""
    payload = {
        "universe": {"name": "x", "id": "universe.x"},
        "nodes": [{
            "id": "scene.prose-only",
            "type": "scene",
            "status": "active",
            "header": {"id": "scene.prose-only", "type": "scene", "pass_threshold": 1.0},
            "sections": {"expected_outcomes": "- **It works** — and nothing has an ID."},
            "resolved_preconditions": [],
        }],
        "edges": [],
    }
    plan = build_plan(payload)

    assertions = plan["tests"][0]["assertions"]
    assert assertions, "prose outcomes must still produce assertions, not be dropped"
    assert all(a["traceable"] is False for a in assertions)
    assert plan["tests"][0]["layer_3_ready"] is False
    assert plan["summary"]["untraceable_scenes"] == ["scene.prose-only"]


def test_structured_outcomes_are_traceable(plan):
    """The counterpart: a migrated scene is Layer 3 ready."""
    ready = [t for t in plan["tests"] if t["layer_3_ready"]]
    assert ready, "three-pigs is migrated; some scene must be Layer 3 ready"


# ── Golden: the plan for three-pigs is pinned ────────────────────────────────

_GOLDEN = _ROOT / "tests" / "golden" / "continuity-plan-three-pigs.json"


def test_matches_golden_plan(plan):
    """test.test-continuity-three-pigs — the pinned plan for the canonical universe.

    Regenerate deliberately, never reflexively:
        python -c "import json,pathlib,sys; sys.path.insert(0,'.'); \
from tools.continuity_plan import generate; \
p=generate(pathlib.Path('universes/three-pigs'),'three-pigs'); \
pathlib.Path('tests/golden/continuity-plan-three-pigs.json').write_text( \
json.dumps(p,ensure_ascii=False,indent=2,sort_keys=True)+chr(10),encoding='utf-8')"

    A diff here means the plan the harness consumes has changed. That is sometimes
    correct — a scene gained an outcome — and sometimes a regression in generation.
    Read the diff before regenerating.
    """
    golden = json.loads(_GOLDEN.read_text(encoding="utf-8"))
    assert plan == golden, (
        "the generated plan no longer matches the golden fixture; read the diff "
        "before regenerating"
    )


def test_no_unresolved_variables_reach_the_plan(plan):
    """A harness cannot check an assertion that reads `{{primary_character.name}}`."""
    assert "{{" not in json.dumps(plan), "an unresolved variable leaked into the plan"


def test_untyped_string_preconditions_become_conditions():
    """36 of the corpus's 168 preconditions serialize as bare strings, not dicts.

    They are still setup — dropping them would understate what the scene needs — but
    they carry no upstream outcome, so Layer 2 cannot chain them to a source scene.
    """
    payload = {
        "universe": {"name": "x", "id": "universe.x"},
        "nodes": [{
            "id": "scene.untyped",
            "type": "scene",
            "status": "active",
            "header": {"id": "scene.untyped", "type": "scene"},
            "sections": {},
            "resolved_preconditions": [
                "The party has made contact with the Vistani camp",
                {"source": "scene.earlier", "outcome": "contact-made"},
            ],
        }],
        "edges": [],
    }
    setup = build_plan(payload)["tests"][0]["setup"]
    assert setup[0] == {"condition": "The party has made contact with the Vistani camp"}
    assert setup[1]["from"] == "scene.earlier"


def test_generates_for_every_reference_universe():
    """The generator runs against the whole corpus, not just the canonical universe."""
    root = _ROOT / "universes"
    universes = sorted(p.name for p in root.iterdir() if (p / "scenes").is_dir())
    assert len(universes) >= 8, f"expected the full corpus, found {universes}"
    for name in universes:
        plan = generate(root / name, name)
        assert plan["tests"], f"{name}: generated an empty plan"
