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


def test_check_coverage_empty_catalog_does_not_block(tmp_path):
    catalog = tmp_path / "BUSINESS-RULES.md"
    catalog.write_text("# no rules\n")
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    passed, messages = check_coverage(catalog, test_dir)
    assert passed
    assert any("WARN" in m for m in messages)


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
