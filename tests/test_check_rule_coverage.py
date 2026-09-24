"""Unit tests for nsm/check_rule_coverage.py."""
import textwrap
from pathlib import Path

import pytest

from nsm.check_rule_coverage import (
    extract_br_ids_from_catalog,
    collect_fixture_coverage,
    check_coverage,
)


# ─── extract_br_ids_from_catalog ──────────────────────────────────────────────

def test_extract_active_br_ids(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text(textwrap.dedent("""\
        | BR-SC1 | rule text | SEV-1 | condition | fixture | ACTIVE |
        | BR-SC2 | rule text | SEV-2 | condition | fixture | ACTIVE |
    """))
    all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog)
    assert "BR-SC1" in machine_ids
    assert "BR-SC2" in machine_ids
    assert gap_ids == set()


def test_extract_excludes_gap_rules(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text(textwrap.dedent("""\
        | BR-SC1 | rule text | SEV-1 | condition | - | GAP |
        | BR-SC2 | rule text | SEV-2 | condition | fixture | ACTIVE |
    """))
    all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog)
    assert "BR-SC1" in gap_ids
    assert "BR-SC1" not in machine_ids
    assert "BR-SC2" in machine_ids


def test_extract_excludes_governance_rules(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text(textwrap.dedent("""\
        | BR-G1 | governance rule | process | n/a | n/a | ACTIVE |
        | BR-SC1 | rule text | SEV-1 | condition | fixture | ACTIVE |
    """))
    all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog)
    assert "BR-G1" not in machine_ids
    assert "BR-SC1" in machine_ids


def test_extract_excludes_deprecated_rules(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text(textwrap.dedent("""\
        | BR-SC1 | rule text | SEV-1 | condition | - | DEPRECATED |
        | BR-SC2 | rule text | SEV-2 | condition | fixture | ACTIVE |
    """))
    all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog)
    assert "BR-SC1" not in machine_ids
    assert "BR-SC2" in machine_ids


def test_extract_excludes_disabled_rules(tmp_path):
    """DISABLED: implemented and kept, switched off by a recorded decision (BR-S19,
    2026-09-24). Not enforced, so not required to have a covering fixture."""
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text(textwrap.dedent("""\
        | BR-SC1 | rule text | SEV-1 | condition | fixture | DISABLED |
        | BR-SC2 | rule text | SEV-2 | condition | fixture | ACTIVE |
    """))
    all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog)
    assert "BR-SC1" in all_ids and "BR-SC1" in gap_ids
    assert "BR-SC1" not in machine_ids
    assert "BR-SC2" in machine_ids


def test_the_live_catalogue_lists_br_s19_as_disabled():
    from pathlib import Path as _P
    catalog = _P(__file__).resolve().parent.parent / "docs" / "BUSINESS-RULES.md"
    _all, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog)
    assert "BR-S19" in gap_ids and "BR-S19" not in machine_ids


def test_extract_empty_catalog(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text("# No rules here\n")
    all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog)
    assert all_ids == set()
    assert machine_ids == set()


# ─── collect_fixture_coverage ─────────────────────────────────────────────────

def _make_fixture(test_dir: Path, name: str, content: str) -> Path:
    d = test_dir / name
    d.mkdir()
    (d / "expected.yaml").write_text(content)
    return d


def test_collect_coverage_yaml_list(tmp_path):
    _make_fixture(tmp_path, "test.foo", "business_rule: [BR-SC1, BR-SC2]\nresult: pass\n")
    coverage, missing = collect_fixture_coverage(tmp_path)
    assert "BR-SC1" in coverage
    assert "BR-SC2" in coverage
    assert missing == []


def test_collect_coverage_yaml_string(tmp_path):
    _make_fixture(tmp_path, "test.foo", "business_rule: BR-SC1\nresult: pass\n")
    coverage, missing = collect_fixture_coverage(tmp_path)
    assert "test.foo" in coverage["BR-SC1"]


def test_collect_missing_business_rule_field(tmp_path):
    _make_fixture(tmp_path, "test.no-rule", "result: pass\nexpected_issues: []\n")
    coverage, missing = collect_fixture_coverage(tmp_path)
    assert "test.no-rule" in missing


def test_collect_skips_non_directories(tmp_path):
    (tmp_path / "stray.txt").write_text("hello")
    coverage, missing = collect_fixture_coverage(tmp_path)
    assert coverage == {}
    assert missing == []


def test_collect_skips_dirs_without_expected_yaml(tmp_path):
    d = tmp_path / "test.empty"
    d.mkdir()
    (d / "input.md").write_text("# nothing\n")
    coverage, missing = collect_fixture_coverage(tmp_path)
    assert coverage == {}
    assert missing == []


# ─── check_coverage ───────────────────────────────────────────────────────────

def test_check_coverage_pass(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text("| BR-SC1 | rule | SEV-1 | cond | fix | ACTIVE |\n")
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    _make_fixture(test_dir, "test.foo", "business_rule: [BR-SC1]\nresult: pass\n")
    passed, messages = check_coverage(catalog, test_dir, verbose=True)
    assert passed
    assert any("PASS" in m for m in messages)


def test_check_coverage_fail_uncovered_br(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text("| BR-SC1 | rule | SEV-1 | cond | fix | ACTIVE |\n")
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    _make_fixture(test_dir, "test.foo", "business_rule: [BR-SC2]\nresult: pass\n")
    passed, messages = check_coverage(catalog, test_dir)
    assert not passed
    assert any("BR-SC1" in m for m in messages)


def test_check_coverage_fail_missing_field(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text("| BR-SC1 | rule | SEV-1 | cond | fix | ACTIVE |\n")
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    _make_fixture(test_dir, "test.foo", "result: pass\nexpected_issues: []\n")
    passed, messages = check_coverage(catalog, test_dir)
    assert not passed
    assert any("missing" in m.lower() for m in messages)


def test_check_coverage_empty_catalog_blocks(tmp_path):
    """Reversed deliberately (BR-G20, BUG-21).

    This asserted `passed is True` with a WARN, under the comment "Don't block if
    catalog unreadable" — which meant the gate guaranteeing every enforced rule has a
    fixture could be switched off by damaging the one file it reads. A catalogue that
    is present and declares nothing is damage, and the run must say so.
    """
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text("# no rules\n")
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    passed, messages = check_coverage(catalog, test_dir)
    assert not passed
    assert any("FAIL" in m for m in messages)


def test_check_coverage_gap_rules_excluded(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text(textwrap.dedent("""\
        | BR-SC1 | rule | SEV-1 | cond | - | GAP |
        | BR-SC2 | rule | SEV-2 | cond | fix | ACTIVE |
    """))
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    _make_fixture(test_dir, "test.foo", "business_rule: [BR-SC2]\nresult: pass\n")
    passed, messages = check_coverage(catalog, test_dir, verbose=True)
    assert passed


# ── A fixture's home may be pytest, not nsm/test/ ────────────────────────────

def test_pytest_modules_declare_the_rules_they_cover(tmp_path):
    """Continuity's checks are tools taking two inputs, so no universe directory can
    express their fixture. `BUSINESS_RULES = [...]` is the pytest parallel of
    `business_rule:` in an expected.yaml."""
    from nsm.check_rule_coverage import collect_pytest_coverage

    (tmp_path / "test_thing.py").write_text(
        'BUSINESS_RULES = ["BR-CT1", "BR-CT2"]\n\ndef test_x(): pass\n', encoding="utf-8")
    (tmp_path / "test_undeclared.py").write_text("def test_y(): pass\n", encoding="utf-8")

    coverage = collect_pytest_coverage(tmp_path)
    assert coverage == {"BR-CT1": ["test_thing.py"], "BR-CT2": ["test_thing.py"]}


def test_a_module_with_no_declaration_is_not_a_failure(tmp_path):
    """Most test modules cover engine behaviour carrying no BR ID; demanding a
    declaration from all of them would make the field noise. nsm/test/ fixtures are held
    to the stricter rule because a universe fixture exists only to exercise a rule."""
    from nsm.check_rule_coverage import collect_pytest_coverage

    (tmp_path / "test_plain.py").write_text("def test_y(): pass\n", encoding="utf-8")
    assert collect_pytest_coverage(tmp_path) == {}


def test_declaration_is_read_without_importing_the_module(tmp_path):
    """The checker must report on a module that does not import cleanly — which is
    exactly when the report matters most."""
    from nsm.check_rule_coverage import collect_pytest_coverage

    (tmp_path / "test_broken.py").write_text(
        'BUSINESS_RULES = ["BR-CT3"]\nimport a_module_that_does_not_exist\n',
        encoding="utf-8")
    assert collect_pytest_coverage(tmp_path) == {"BR-CT3": ["test_broken.py"]}


# ─── BR-G20 — the gate fails closed on a damaged catalogue (BUG-21) ──────────
# `if not all_ids: return True  # Don't block if catalog unreadable` meant the one
# gate guaranteeing every enforced rule has a fixture could be disarmed by damaging
# the single file it reads — and `validate.py --test` printed the warning among ~110
# lines of fixture output and exited 0.

def _fixture_dir(tmp_path):
    """A fixture corpus, so the catalogue is being read *for* something."""
    d = tmp_path / "nsm-test"
    (d / "test.something").mkdir(parents=True)
    (d / "test.something" / "expected.yaml").write_text(
        "business_rule: BR-S1\npass_1_result: pass\n", encoding="utf-8")
    return d


@pytest.mark.parametrize("damage,label", [
    ("", "emptied"),
    ("# Business Rules\n\nAll the rules used to be here.\n", "content lost"),
    ("| RULE-S1 | renamed the ID scheme | ACTIVE |\n", "row regex no longer matches"),
])
def test_a_catalogue_that_yields_no_rules_fails_the_gate(tmp_path, damage, label):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text(damage, encoding="utf-8")

    passed, messages = check_coverage(catalog, _fixture_dir(tmp_path), verbose=True)

    assert passed is False, (
        f"the coverage gate passed over a catalogue that was {label}. A catalogue "
        "parsing to zero rules beside a live fixture corpus is damage, not a "
        "legitimate state — and this gate fails open on damage to the very file it "
        "reads (BR-G20)."
    )
    assert any("FAIL" in m for m in messages), messages


def test_an_absent_catalogue_is_still_the_callers_decision(tmp_path):
    """The two absences are different. A catalogue that was never shipped is the
    installed-engine case and the caller skips it (validate.py --test); a catalogue
    present and yielding nothing is damage. `check_coverage` only ever sees the
    second, so it must not try to be clever about the first."""
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    src = (root / "nsm" / "validate.py").read_text(encoding="utf-8")
    assert "catalog.exists()" in src, (
        "validate.py must keep deciding the file-absent case itself — check_coverage "
        "failing closed is only safe because the caller separates the two absences"
    )


def test_the_live_catalogue_counts_continuity_rules_as_covered():
    """The end-to-end guarantee: BR-CT1 is ACTIVE and its pytest fixture is found."""
    from pathlib import Path
    from nsm.check_rule_coverage import check_coverage

    root = Path(__file__).resolve().parent.parent
    passed, messages = check_coverage(
        root / "docs" / "BUSINESS-RULES.md", root / "nsm" / "test", verbose=True)
    assert passed, "\n".join(messages)
