"""A fixture validates the universe it declares, or it fails (BR-G15).

The defect this guards against was not a fixture that broke. It was a fixture that
kept passing: test.golden-three-pigs pointed at app/ long after app/ stopped
existing, and a tag-scan fallback quietly supplied a node set nobody had chosen —
one missing the universe node, so the genre profile and every Pass 4 assertion were
silently inert while the fixture reported green.
"""
import shutil

import pytest
import yaml

from pathlib import Path

BUSINESS_RULES = ["BR-G15", "BR-G19"]

REPO_ROOT = Path(__file__).resolve().parent.parent
TEST_DIR = REPO_ROOT / "nsm" / "test"


def _fixtures_with_declared_paths():
    for d in sorted(TEST_DIR.iterdir()):
        expected = d / "expected.yaml"
        if not expected.exists():
            continue
        data = yaml.safe_load(expected.read_text(encoding="utf-8")) or {}
        if data.get("universe_path"):
            yield d.name, d, data


@pytest.mark.parametrize(
    "name,fixture_dir,data",
    list(_fixtures_with_declared_paths()),
    ids=lambda v: v if isinstance(v, str) else "",
)
def test_declared_universe_path_resolves(name, fixture_dir, data):
    """Every declared universe_path points at a directory that is actually there."""
    resolved = (fixture_dir / data["universe_path"]).resolve()
    assert resolved.is_dir(), (
        f"{name} declares universe_path '{data['universe_path']}' which does not "
        f"resolve ({resolved})"
    )


@pytest.mark.parametrize(
    "name,fixture_dir,data",
    list(_fixtures_with_declared_paths()),
    ids=lambda v: v if isinstance(v, str) else "",
)
def test_declared_path_loads_the_universe_node(name, fixture_dir, data):
    """The loaded node set includes the universe node.

    Without it there is no genre and no Pass 4 assertions, and the fixture reports a
    pass over checks that never ran. A tag_filter is the way to lose it — universe
    nodes need not carry tags — so this asserts the outcome rather than the mechanism.
    """
    from nsm._node_io import load_nodes

    resolved = (fixture_dir / data["universe_path"]).resolve()
    nodes = load_nodes(resolved, data.get("tag_filter"))
    assert any(n.node_type == "universe" for n in nodes.values()), (
        f"{name} loads no universe node from '{data['universe_path']}'"
        + (f" under tag_filter '{data['tag_filter']}'" if data.get("tag_filter") else "")
        + " — genre resolution and Pass 4 assertions would both be silently inert"
    )


class TestStalePathIsLoud:
    """A stale path fails; a not-shipped universe skips. Same filesystem symptom."""

    def _fixture_copy(self, tmp_path, universe_path):
        src = TEST_DIR / "test.golden-three-pigs"
        dst = tmp_path / "test.stale-probe"
        shutil.copytree(src, dst)
        expected = dst / "expected.yaml"
        data = expected.read_text(encoding="utf-8")
        data = data.replace(
            'universe_path: "../../../universes/three-pigs"',
            f'universe_path: "{universe_path}"',
        )
        expected.write_text(data, encoding="utf-8")
        return dst

    def test_stale_path_fails_when_source_repo_is_present(self, tmp_path):
        from nsm.validate import _run_fixture

        fixture = self._fixture_copy(tmp_path, "../../../app")
        status, diffs = _run_fixture(fixture)

        assert status == "fail", (
            "a declared path that misses the reference universes must fail, not skip "
            "and not be rescued by scanning for a tag"
        )
        assert any("does not resolve" in d for d in diffs)

    def test_failure_names_the_offending_path(self, tmp_path):
        from nsm.validate import _run_fixture

        fixture = self._fixture_copy(tmp_path, "../../../nowhere")
        _status, diffs = _run_fixture(fixture)
        assert any("../../../nowhere" in d for d in diffs), (
            "the message must name the path the author has to fix"
        )


# ─── Corpus schema pin (nsm/test/CORPUS.yaml) ────────────────────────────────

class TestCorpusSchemaPin:
    """One pin for the whole corpus — a schema bump updates one file, not 78."""

    def test_corpus_pin_exists_and_matches_current_schema(self):
        from nsm.validate import NSM_DIR, _corpus_schema_pin
        from nsm._common import _load_yaml_sections
        pin = _corpus_schema_pin()
        assert pin, "nsm/test/CORPUS.yaml is missing or declares no schema_version"
        current = str(_load_yaml_sections(NSM_DIR / "meta.schema.yaml").get("version"))
        assert pin == current, (
            f"corpus pin {pin!r} != current schema {current!r} — "
            "update nsm/test/CORPUS.yaml with the schema bump"
        )

    def test_no_fixture_carries_a_redundant_pin(self):
        """A per-fixture schema_version exists only to pin OLD behaviour; one that
        merely repeats the corpus pin is churn reintroducing itself."""
        import yaml
        from nsm.validate import TEST_DIR, _corpus_schema_pin
        pin = _corpus_schema_pin()
        redundant = []
        for exp in TEST_DIR.glob("*/expected.yaml"):
            with exp.open(encoding="utf-8") as f:
                declared = str((yaml.safe_load(f) or {}).get("schema_version", ""))
            if declared and declared == pin:
                redundant.append(exp.parent.name)
        assert not redundant, f"fixtures repeating the corpus pin: {redundant}"


# ─── BR-G19 — the fixture runner's verdict states its own scope (BUG-23) ─────
# `f"{passed}/{passed + failed} fixtures passed"` excluded skips from the denominator
# and then printed "All fixtures passed." unconditionally whenever nothing failed. A
# run where every golden fixture skipped printed `94/94 … All fixtures passed` and
# exited 0 — while CLAUDE.md's pre-PR gate reads "all fixtures must pass".

class TestTheVerdictNamesWhatItSkipped:
    def test_a_run_with_skips_does_not_claim_completeness(self):
        from nsm.validate import _fixture_summary

        lines = _fixture_summary(passed=90, failed=0, skipped=4)
        text = "\n".join(lines)

        assert "94" in text, (
            f"skipped fixtures are outside the denominator, so the summary reports "
            f"fewer fixtures than the corpus holds:\n{text}"
        )
        assert "4" in text, f"the summary does not name the 4 skips:\n{text}"
        assert "All fixtures passed." not in lines, (
            f"a run that skipped 4 fixtures claimed all of them passed:\n{text}"
        )

    def test_a_clean_run_still_says_so_plainly(self):
        from nsm.validate import _fixture_summary

        lines = _fixture_summary(passed=109, failed=0, skipped=0)
        assert "All fixtures passed." in lines, lines

    def test_a_failing_run_is_unambiguous(self):
        from nsm.validate import _fixture_summary

        text = "\n".join(_fixture_summary(passed=100, failed=9, skipped=0))
        assert "9" in text and "All fixtures passed." not in text, text


class TestCorpusSizeIsPinned:
    """BR-G19 / BUG-A18: the fixture corpus cannot shrink (or grow) in silence."""

    def test_matching_count_is_not_a_problem(self):
        from nsm.validate import _corpus_size_problem

        pinned = yaml.safe_load((TEST_DIR / "CORPUS.yaml").read_text(encoding="utf-8"))
        assert _corpus_size_problem(pinned["fixture_count"]) is None

    def test_a_shrunken_corpus_names_both_numbers(self):
        from nsm.validate import _corpus_size_problem

        pinned = yaml.safe_load((TEST_DIR / "CORPUS.yaml").read_text(encoding="utf-8"))
        msg = _corpus_size_problem(pinned["fixture_count"] - 1)
        assert msg and str(pinned["fixture_count"]) in msg and str(pinned["fixture_count"] - 1) in msg

    def test_run_test_mode_fails_on_a_shrunken_corpus(self, monkeypatch, capsys):
        from nsm import validate

        monkeypatch.setattr(validate, "_corpus_size_problem", lambda n: "corpus shrank")
        assert validate.run_test_mode() == 1
        assert "corpus shrank" in capsys.readouterr().out
