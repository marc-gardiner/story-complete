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
    WIGW-3  refuses a universe whose genre is not product-spec, naming the genre

The golden universe is **plausible**, not three-pigs. Continuity applies to the
`product-spec` genre only (`object.test-continuity` § What It Applies To), and
three-pigs is `serialized-drama` — the universe this fixture used to pin is one the
generator now refuses. plausible is product-spec, small (4 scenes, 17 outcomes), and
external, so it is stable enough to pin byte-for-byte.

`story-complete` is the real Continuity target, and it is asserted by **invariants, not
bytes**: CLAUDE.md mandates the self-model changes on every capability PR, so a
byte-pinned golden over it would be regenerated reflexively, and a golden regenerated
reflexively has stopped catching anything.
"""
import json
from pathlib import Path

import pytest

from tools.continuity_plan import (
    GenreNotApplicableError,
    SpecNotValidError,
    build_plan,
    generate,
)

_ROOT = Path(__file__).resolve().parent.parent
_PLAUSIBLE = _ROOT / "universes" / "plausible"
_STORY_COMPLETE = _ROOT / "universes" / "story-complete"


@pytest.fixture(scope="module")
def plan() -> dict:
    return generate(_PLAUSIBLE, "plausible")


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
    expected = {s["id"] for s in _scenes(_PLAUSIBLE)}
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
    a = generate(_PLAUSIBLE, "plausible")
    b = generate(_PLAUSIBLE, "plausible")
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
    assert ready, "plausible is migrated; some scene must be Layer 3 ready"


# ── WIGW-3: refuses a universe outside the product-spec genre ────────────────

@pytest.mark.parametrize("name,genre", [
    ("three-pigs", "serialized-drama"),
    ("curriculum-unit", "serialized-drama"),
    ("curse-of-strahd", "game-campaign"),
    ("requirements-conflict", "contract"),
    ("issue-triage", "maintenance-service"),
])
def test_refuses_a_universe_outside_the_product_spec_genre(name, genre):
    """Continuity checks a spec against a running implementation; these have none.

    The refusal names the genre. A universe that cannot be checked must not come back
    as an empty plan — an empty result is indistinguishable from a clean one, and that
    is BR-G12's failure (absence read as approval).
    """
    with pytest.raises(GenreNotApplicableError) as exc:
        generate(_ROOT / "universes" / name, name)

    message = str(exc.value)
    assert genre in message, f"the refusal must name the genre it refused: {message}"
    assert "product-spec" in message, "the refusal must name the genre that does apply"


def test_the_genre_gate_is_read_from_the_meta_file_not_hardcoded():
    """Rule #5: meta files are the source of truth.

    The gate is `continuity_applies` in meta.genre-profiles.yaml. If a genre's profile
    were to opt in tomorrow, the tool must follow without a code change — which is only
    true if it reads the registry rather than comparing against a literal.
    """
    from nsm._common import _get_genre_profile, _load_check_override_keys

    registry = _load_check_override_keys()
    assert "continuity_applies" in registry, (
        "the gate key is not registered; a profile declaring it would be silently ignored"
    )
    assert registry["continuity_applies"]["default"] == "suppressed", (
        "the default must be suppressed — a new genre opts in deliberately, never by "
        "inheriting a capability that does not apply to it"
    )
    # There is no half-run, so there is no `warning` value to name one.
    assert set(registry["continuity_applies"]["allowed_values"]) == {"blocking", "suppressed"}

    overrides = _get_genre_profile("product-spec").get("check_overrides") or {}
    assert overrides.get("continuity_applies") == "blocking"


# ── Golden: the plan for plausible is pinned ─────────────────────────────────

_GOLDEN = _ROOT / "tests" / "golden" / "continuity-plan-plausible.json"


def test_matches_golden_plan(plan):
    """test.continuity-plausible — the pinned plan for the golden universe.

    plausible is the golden because it is product-spec (so Continuity runs against it),
    small, and external — nothing in this repo's own development churns it. The
    self-model is deliberately *not* pinned this way; see the invariant tests below.

    Regenerate deliberately, never reflexively:
        python -c "import json,pathlib,sys; sys.path.insert(0,'.'); \
from tools.continuity_plan import generate; \
p=generate(pathlib.Path('universes/plausible'),'plausible'); \
pathlib.Path('tests/golden/continuity-plan-plausible.json').write_text( \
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
    """The generator meets the whole corpus, not just the golden universe.

    Slice 2's only real bug was invisible to the golden and obvious the moment every
    universe ran. Every universe must produce one of exactly two answers — a non-empty
    plan, or a refusal naming its genre. A third outcome (a crash, or an empty plan) is
    the failure this test exists to catch.
    """
    root = _ROOT / "universes"
    universes = sorted(p.name for p in root.iterdir() if (p / "scenes").is_dir())
    assert len(universes) >= 8, f"expected the full corpus, found {universes}"

    planned, refused = [], []
    for name in universes:
        try:
            plan = generate(root / name, name)
        except GenreNotApplicableError:
            refused.append(name)
            continue
        assert plan["tests"], f"{name}: generated an empty plan"
        assert plan["universe"]["genre"] == "product-spec", (
            f"{name}: a plan was generated for a genre Continuity does not apply to"
        )
        planned.append(name)

    assert planned == ["career-compass", "plausible", "story-complete"], planned
    assert refused, "no universe was refused; the genre gate is not running"


# ── story-complete: the real target, asserted by invariants rather than bytes ──

@pytest.fixture(scope="module")
def self_model_plan() -> dict:
    return generate(_STORY_COMPLETE, "story-complete")


def test_self_model_covers_every_active_scene(self_model_plan):
    """The self-model is the first Continuity target (ARCHITECTURE § Continuity and
    the self-model). Its plan must cover every active scene — but it is asserted here,
    not pinned to bytes: CLAUDE.md mandates the self-model changes on every capability
    PR, and a golden regenerated on every PR has stopped catching anything."""
    covered = {t["scene"] for t in self_model_plan["tests"]}
    expected = {s["id"] for s in _scenes(_STORY_COMPLETE)}
    assert covered == expected, f"uncovered: {expected - covered}"


def test_self_model_outcomes_are_all_traceable(self_model_plan):
    """Every outcome in the self-model carries a stable ID, so Layer 3 can run against
    the whole of it. A scene that slips back to prose-only outcomes would make the
    product unable to check itself — worth failing loudly rather than degrading."""
    assert self_model_plan["summary"]["untraceable_scenes"] == []
    assert (
        self_model_plan["summary"]["traceable_assertions"]
        == self_model_plan["summary"]["assertions"]
    )


def test_self_model_plan_has_no_unresolved_templates(self_model_plan):
    assert "{{" not in json.dumps(self_model_plan)


def test_self_model_generation_is_deterministic():
    a = generate(_STORY_COMPLETE, "story-complete")
    b = generate(_STORY_COMPLETE, "story-complete")
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
