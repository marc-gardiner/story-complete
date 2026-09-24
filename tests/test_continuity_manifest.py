"""The Continuity test manifest — Layers 0 and 1.

Spec: `docs/CONTINUITY-MANIFEST.md`; self-model `object.test-continuity`
(`manifest-provenance-required`). BR-CT1 is the whole of Layer 0: a manifest with no
extraction provenance is rejected unread.

    test.continuity-unextracted-manifest   BR-CT1, Layer 0, block
    (Layer 1 conformance findings have no BR of their own — a manifest that does not
     parse is a malformed input, not a spec violation, and the plan lists Layer 1 as
     "manifest parses and conforms to the format spec" with no rule ID.)
"""
import json

# The rules this module is the fixture for — the pytest parallel of `business_rule:` in
# an nsm/test/ expected.yaml. Continuity's checks are tools taking two inputs, so no
# universe directory can express their fixture (plan § 7).
BUSINESS_RULES = ["BR-CT1"]

import pytest

from tools.continuity_manifest import (
    MANIFEST_VERSION,
    REQUIRED_PROVENANCE_FIELDS,
    ManifestError,
    kind_vocabulary,
    parse_manifest,
)


def _manifest(**overrides) -> dict:
    base = {
        "manifest_version": MANIFEST_VERSION,
        "provenance": {
            "extractor": "story-complete-pytest@0.1.0",
            "method": "runner-collection",
            "collected_at": "2026-07-18T00:00:00Z",
            "commit": "abc123",
            "command": "pytest --collect-only -q",
        },
        "tests": [
            {
                "test_id": "tests/test_dashboard.py::test_first_data",
                "scene": "scene.first-data-arrives",
                "asserts": ["scene.first-data-arrives/o1"],
                "kind": "happy-path",
                "nfr_checks": ["rule.no-personal-data"],
            }
        ],
        "results": [
            {"test_id": "tests/test_dashboard.py::test_first_data",
             "outcome": "pass", "duration_ms": 12}
        ],
    }
    base.update(overrides)
    return base


# ── Layer 0 / BR-CT1: provenance or nothing ──────────────────────────────────

def test_a_manifest_with_provenance_parses():
    m = parse_manifest(_manifest())
    assert m["provenance"]["extractor"] == "story-complete-pytest@0.1.0"


def test_a_manifest_with_no_provenance_is_rejected():
    """test.continuity-unextracted-manifest — BR-CT1.

    The whole of Layer 0. A manifest that conforms perfectly to the format proves
    nothing about the code unless it was mechanically derived from the code.
    """
    bad = _manifest()
    del bad["provenance"]
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert "BR-CT1" in str(exc.value)
    assert "provenance" in str(exc.value)


@pytest.mark.parametrize("field", REQUIRED_PROVENANCE_FIELDS)
def test_every_required_provenance_field_is_required(field):
    """A partial provenance block is not a weaker claim — it is an unverifiable one."""
    bad = _manifest()
    del bad["provenance"][field]
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert field in str(exc.value)


def test_provenance_that_is_not_an_object_is_rejected():
    """`"provenance": true` asserts nothing checkable — the same shape as BR-S19's
    unverifiable signature, which blocks rather than being silently skipped."""
    with pytest.raises(ManifestError):
        parse_manifest(_manifest(provenance="yes"))


def test_rejection_happens_before_any_other_validation():
    """Layer 0 rejects UNREAD. A manifest that is both unprovenanced and structurally
    broken must report the provenance failure — running later layers against a
    self-report produces a confident answer to the wrong question."""
    bad = {"manifest_version": MANIFEST_VERSION, "tests": "not-a-list"}
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert "BR-CT1" in str(exc.value)


def test_static_analysis_is_accepted_as_a_weaker_claim():
    m = parse_manifest(_manifest(provenance={
        "extractor": "x@1", "method": "static-analysis",
        "collected_at": "2026-07-18T00:00:00Z"}))
    assert m["provenance"]["method"] == "static-analysis"


def test_an_unknown_extraction_method_is_rejected():
    with pytest.raises(ManifestError) as exc:
        parse_manifest(_manifest(provenance={
            "extractor": "x@1", "method": "vibes",
            "collected_at": "2026-07-18T00:00:00Z"}))
    assert "vibes" in str(exc.value)


# ── Layer 1: the manifest conforms to its format ─────────────────────────────

def test_json_text_is_accepted_as_well_as_a_dict():
    assert parse_manifest(json.dumps(_manifest()))["tests"]


def test_unparseable_json_is_a_manifest_error_not_a_traceback():
    with pytest.raises(ManifestError) as exc:
        parse_manifest("{ broken,, }")
    assert "parse" in str(exc.value).lower()


def test_an_unknown_manifest_version_is_rejected():
    with pytest.raises(ManifestError) as exc:
        parse_manifest(_manifest(manifest_version="99.0"))
    assert "99.0" in str(exc.value)


@pytest.mark.parametrize("field", ["test_id", "scene", "asserts"])
def test_every_required_test_field_is_required(field):
    bad = _manifest()
    del bad["tests"][0][field]
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert field in str(exc.value)


def test_duplicate_test_ids_are_rejected():
    """test_id is the join key results[] uses. A duplicate makes that join ambiguous,
    which is BR-S20's failure one artifact over."""
    bad = _manifest()
    bad["tests"].append(dict(bad["tests"][0]))
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert "duplicate" in str(exc.value).lower()


def test_a_result_for_an_unknown_test_is_rejected():
    bad = _manifest()
    bad["results"][0]["test_id"] = "tests/nope.py::test_ghost"
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert "test_ghost" in str(exc.value)


def test_an_unknown_result_outcome_is_rejected():
    bad = _manifest()
    bad["results"][0]["outcome"] = "probably-fine"
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert "probably-fine" in str(exc.value)


def test_results_are_optional_and_the_manifest_says_so():
    """A collection-only manifest answers coverage but not pass/fail. The distinction
    is recorded rather than letting an unrun suite read as clean."""
    m = _manifest()
    del m["results"]
    parsed = parse_manifest(m)
    assert parsed["results"] == []
    assert parsed["collection_only"] is True
    assert parse_manifest(_manifest())["collection_only"] is False


def test_asserts_may_be_empty_but_must_be_a_list():
    m = _manifest()
    m["tests"][0]["asserts"] = []
    assert parse_manifest(m)["tests"][0]["asserts"] == []
    m["tests"][0]["asserts"] = "scene.x/o1"
    with pytest.raises(ManifestError):
        parse_manifest(m)


# ── The `kind` vocabulary is coverage_role's, read from the registry ─────────

def test_kind_vocabulary_is_read_from_the_schema_registry():
    """One vocabulary, one registry, two enforcement points (ADR 0005). A second
    manifest-side vocabulary would need a translation table forever, and the
    translation table is where the drift would live."""
    from nsm._common import _load_yaml_sections
    from nsm.validate import NSM_DIR

    declared = _load_yaml_sections(NSM_DIR / "meta.schema.yaml")["enum_values"]["coverage_role"]
    assert kind_vocabulary() == set(declared), (
        "the manifest kind vocabulary has drifted from enum_values.coverage_role"
    )
    assert "adversarial" in kind_vocabulary(), "BR-CT4 needs to identify negative tests"


def test_an_unknown_kind_is_rejected():
    bad = _manifest()
    bad["tests"][0]["kind"] = "negative"
    with pytest.raises(ManifestError) as exc:
        parse_manifest(bad)
    assert "negative" in str(exc.value)


def test_kind_is_optional():
    """Absent, the test still counts for BR-CT2 and BR-CT3; it just cannot satisfy
    BR-CT4, which warns. That is a report, not a defect."""
    m = _manifest()
    del m["tests"][0]["kind"]
    assert parse_manifest(m)["tests"][0]["kind"] == ""


# ── The reference extractor stamps its own provenance ────────────────────────

def test_extractor_produces_a_manifest_its_own_checker_accepts(tmp_path):
    """BR-CT1 is worth little without at least one honest producer. The extractor
    stamps `provenance.extractor` itself — the tool that did the collecting is the
    tool that signs for it."""
    from tools.extract_pytest import EXTRACTOR, build_manifest

    (tmp_path / "test_thing.py").write_text(
        'def test_one():\n'
        '    """scene.first-data-arrives/o1 — the thing happens."""\n'
        '    assert True\n',
        encoding="utf-8",
    )
    manifest = build_manifest(tmp_path, [], now="2026-07-18T00:00:00Z")
    parsed = parse_manifest(manifest)

    assert parsed["provenance"]["extractor"] == EXTRACTOR
    assert parsed["provenance"]["method"] == "runner-collection"
    assert parsed["collection_only"] is True
    assert parsed["tests"][0]["scene"] == "scene.first-data-arrives"
    assert parsed["tests"][0]["asserts"] == ["scene.first-data-arrives/o1"]


def test_extractor_omits_a_test_whose_scene_it_cannot_determine(tmp_path):
    """A guessed mapping produces a green Layer 2 over a suite that does not cover
    what the report claims — the exact failure this layer exists to prevent."""
    from tools.extract_pytest import build_manifest

    (tmp_path / "test_thing.py").write_text(
        'def test_unmapped():\n'
        '    """No scene named here at all."""\n'
        '    assert True\n'
        'def test_ambiguous():\n'
        '    """Covers scene.a/o1 and also scene.b/o1 — which scene is it?"""\n'
        '    assert True\n',
        encoding="utf-8",
    )
    manifest = build_manifest(tmp_path, [], now="2026-07-18T00:00:00Z")
    assert manifest["tests"] == [], "a test with no determinable scene must be omitted"


def test_extractor_reads_an_explicit_marker_in_preference_to_the_docstring(tmp_path):
    from tools.extract_pytest import build_manifest

    (tmp_path / "test_thing.py").write_text(
        'import pytest\n'
        '@pytest.mark.scene("scene.explicit", asserts=["scene.explicit/o2"],\n'
        '                   kind="adversarial", nfr_checks=["rule.privacy"])\n'
        'def test_marked():\n'
        '    """Mentions scene.other/o9 in prose, which the marker overrides."""\n'
        '    assert True\n',
        encoding="utf-8",
    )
    parsed = parse_manifest(build_manifest(tmp_path, [], now="2026-07-18T00:00:00Z"))
    entry = parsed["tests"][0]
    assert entry["scene"] == "scene.explicit"
    assert entry["asserts"] == ["scene.explicit/o2"]
    assert entry["kind"] == "adversarial"
    assert entry["nfr_checks"] == ["rule.privacy"]


def test_extractor_records_results_when_the_suite_is_run(tmp_path):
    """Results come from the runner's own junit record — observed, not described."""
    from tools.extract_pytest import build_manifest, run_suite

    (tmp_path / "test_thing.py").write_text(
        'def test_passes():\n'
        '    """scene.s/o1 — passes."""\n'
        '    assert True\n'
        'def test_fails():\n'
        '    """scene.s/o2 — fails."""\n'
        '    assert False\n',
        encoding="utf-8",
    )
    results = run_suite(tmp_path, [], tmp_path / "j.xml")
    parsed = parse_manifest(build_manifest(tmp_path, [], results, now="2026-07-18T00:00:00Z"))

    assert parsed["collection_only"] is False
    outcomes = {r["test_id"].split("::")[-1]: r["outcome"] for r in parsed["results"]}
    assert outcomes == {"test_passes": "pass", "test_fails": "fail"}


# ── Results carry the id the runner collected (BUG-A02) ──────────────────────
# run_suite rebuilt each id from junit's dotted classname, so a test in a class became
# `tests/test_x/TestG.py::test_b` — a path that does not exist — and build_manifest
# then filtered results[] to ids in tests[], so every class-based test's result was
# discarded from every manifest while _check_results' guard never saw one.

_SHAPES = (
    'import pytest\n\n'
    'def test_module_level():\n'
    '    """scene.s/o1 — module level."""\n'
    '    assert True\n\n\n'
    'class TestGrouped:\n'
    '    def test_in_a_class(self):\n'
    '        """scene.s/o2 — class based, and it fails."""\n'
    '        assert False\n\n'
    '    class TestNested:\n'
    '        def test_in_a_nested_class(self):\n'
    '            """scene.s/o3 — nested class."""\n'
    '            assert True\n\n'
    '    @pytest.mark.parametrize("n", [1, 2])\n'
    '    def test_parametrised(self, n):\n'
    '        """scene.s/o4 — parametrised inside a class."""\n'
    '        assert n == 1\n'
)


def test_every_declared_test_joins_to_its_result_whatever_its_shape(tmp_path):
    """A result the runner observed is not lost because of where the test was written."""
    from tools.extract_pytest import build_manifest, collect, run_suite

    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_shapes.py").write_text(_SHAPES, encoding="utf-8")

    collected, _ = collect(tmp_path, [])
    results = run_suite(tmp_path, [], tmp_path / "j.xml")
    parsed = parse_manifest(build_manifest(tmp_path, [], results, now="2026-07-18T00:00:00Z"))

    by_id = {r["test_id"]: r["outcome"] for r in parsed["results"]}
    assert {t["test_id"] for t in parsed["tests"]} == set(collected)
    assert by_id == {
        "tests/test_shapes.py::test_module_level": "pass",
        "tests/test_shapes.py::TestGrouped::test_in_a_class": "fail",
        "tests/test_shapes.py::TestGrouped::TestNested::test_in_a_nested_class": "pass",
        "tests/test_shapes.py::TestGrouped::test_parametrised[1]": "pass",
        "tests/test_shapes.py::TestGrouped::test_parametrised[2]": "fail",
    }


def test_two_classes_sharing_a_method_name_each_keep_their_own_scene(tmp_path):
    """The lookup followed the bare function name to the first top-level class that
    had it, so both tests below read TestA's docstring and claimed scene.a."""
    from tools.extract_pytest import build_manifest

    (tmp_path / "test_thing.py").write_text(
        'class TestA:\n'
        '    def test_same(self):\n'
        '        """scene.a/o1 — A."""\n'
        '        assert True\n\n\n'
        'class TestB:\n'
        '    def test_same(self):\n'
        '        """scene.b/o1 — B."""\n'
        '        assert True\n',
        encoding="utf-8",
    )
    parsed = parse_manifest(build_manifest(tmp_path, [], now="2026-07-18T00:00:00Z"))
    assert {t["test_id"]: t["scene"] for t in parsed["tests"]} == {
        "test_thing.py::TestA::test_same": "scene.a",
        "test_thing.py::TestB::test_same": "scene.b",
    }


def test_a_result_for_a_test_omitted_for_want_of_a_scene_is_left_out(tmp_path):
    """The one legitimate omission: the test itself was left out of tests[] because
    its scene could not be determined, so its result has nothing to join to."""
    from tools.extract_pytest import build_manifest, run_suite

    (tmp_path / "test_thing.py").write_text(
        'def test_mapped():\n'
        '    """scene.s/o1 — mapped."""\n'
        '    assert True\n'
        'def test_unmapped():\n'
        '    """Names no scene."""\n'
        '    assert True\n',
        encoding="utf-8",
    )
    results = run_suite(tmp_path, [], tmp_path / "j.xml")
    parsed = parse_manifest(build_manifest(tmp_path, [], results, now="2026-07-18T00:00:00Z"))
    assert [r["test_id"] for r in parsed["results"]] == ["test_thing.py::test_mapped"]


def test_a_result_that_joins_nothing_collected_is_not_dropped_in_silence(tmp_path):
    """The filter is what turned the checker's loud refusal into silence. A result
    for a test the runner never collected is an extractor defect, and the manifest
    must carry it to parse_manifest rather than discard it."""
    from tools.extract_pytest import build_manifest

    (tmp_path / "test_thing.py").write_text(
        'def test_one():\n'
        '    """scene.s/o1 — one."""\n'
        '    assert True\n',
        encoding="utf-8",
    )
    stray = {"test_id": "test_thing/Nowhere.py::test_one", "outcome": "fail",
             "duration_ms": 1}
    manifest = build_manifest(tmp_path, [], [stray], now="2026-07-18T00:00:00Z")
    assert stray in manifest["results"]
    with pytest.raises(ManifestError, match="not in tests"):
        parse_manifest(manifest)
