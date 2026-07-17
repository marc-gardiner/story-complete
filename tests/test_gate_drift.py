"""Gate drift detection — BR-G11.

The INVEST and SPIDR gates exist twice: as specs (meta.*-gate.yaml) and as code
(_pass3_invest.py, _pass3_spidr.py). Nothing used to check that the two agreed.
They have already disagreed once — the May 2026 taxonomy incident left three files
inconsistent for weeks with no automated detection.

A rule documented but not enforced is worse than one that does not exist: authors
trust it. A rule enforced but not documented is worse still: it fails a build for
a reason nobody can look up.

These tests assert three-way agreement between the spec, the code, and the fixtures.
"""
from pathlib import Path

import pytest

from nsm._common import (
    GATE_OVERRIDE_KEYS,
    _get_gate_rules,
    _load_yaml_sections,
    gate_severity,
)
from nsm._node_io import load_nodes

import nsm.validate as _validate

_ROOT = Path(__file__).resolve().parent.parent
_NSM = _ROOT / "nsm"
_VALID_SEVERITIES = {"block", "warn", "inform"}


@pytest.fixture(scope="module")
def declared() -> dict:
    """Every Pass 3 gate rule declared in the meta files."""
    return _get_gate_rules()


@pytest.fixture(scope="module")
def emitted() -> dict[str, set[str]]:
    """Every gate rule_id the code actually emits, mapped to the severities it emits.

    Collected by running the real validator over the whole corpus — every regression
    fixture and every universe. This proves the check *fires*, not merely that a
    constant naming it exists somewhere.
    """
    seen: dict[str, set[str]] = {}

    universes = [d for d in (_ROOT / "universes").iterdir() if d.is_dir()]
    fixtures = [
        d for d in (_NSM / "test").iterdir()
        if d.is_dir() and (d / "expected.yaml").exists()
    ]

    for target in universes + fixtures:
        nodes = load_nodes(target)
        if not nodes:
            continue
        result = _validate.validate_universe(nodes)
        for issue in result["all_issues"]:
            rid = getattr(issue, "rule_id", "")
            if rid.startswith(("invest.", "spidr.")):
                seen.setdefault(rid, set()).add(issue.severity)
    return seen


@pytest.fixture(scope="module")
def fixture_coverage() -> dict[str, set[str]]:
    """rule_id -> the fixture directories that exercise it."""
    seen: dict[str, set[str]] = {}
    for d in sorted((_NSM / "test").iterdir()):
        if not (d.is_dir() and (d / "expected.yaml").exists()):
            continue
        nodes = load_nodes(d)
        if not nodes:
            continue
        for issue in _validate.validate_universe(nodes)["all_issues"]:
            rid = getattr(issue, "rule_id", "")
            if rid.startswith(("invest.", "spidr.")):
                seen.setdefault(rid, set()).add(d.name)
    return seen


# ─── The three-way agreement ──────────────────────────────────────────────────

def test_every_declared_rule_is_implemented(declared, emitted):
    """A rule in the spec that the code never emits is a promise the validator
    does not keep."""
    missing = sorted(set(declared) - set(emitted))
    assert not missing, (
        "declared in a gate spec but never emitted by the validator: "
        f"{missing} — either implement the check or remove it from the spec"
    )


def test_every_emitted_rule_is_declared(declared, emitted):
    """A check the code enforces but no spec declares fails a build for a reason
    nobody can look up."""
    undocumented = sorted(set(emitted) - set(declared))
    assert not undocumented, (
        "emitted by the validator but not declared in any gate spec: "
        f"{undocumented} — add it to pass_3_rules in the gate meta file"
    )


def test_every_declared_rule_has_a_fixture(declared, fixture_coverage):
    """A rule with no fixture is a rule whose behaviour nothing pins down."""
    unexercised = sorted(set(declared) - set(fixture_coverage))
    assert not unexercised, (
        f"no regression fixture exercises: {unexercised} — "
        "a rule nothing tests is a rule that can silently stop working"
    )


# ─── Severity is read, not restated ───────────────────────────────────────────

def test_declared_severities_are_valid(declared):
    for rule_id, spec in declared.items():
        assert spec["severity"] in _VALID_SEVERITIES, (
            f"{rule_id} declares severity '{spec['severity']}', "
            f"which is not one of {sorted(_VALID_SEVERITIES)}"
        )


def test_emitted_severity_matches_the_spec(declared, emitted):
    """Where a rule is not genre-overridable, the severity the code emits must be
    exactly what the spec declares. This is the check that would have caught a
    hardcoded severity drifting away from its documented value."""
    for rule_id, severities in sorted(emitted.items()):
        if rule_id in GATE_OVERRIDE_KEYS:
            # A genre profile may legitimately raise or lower these.
            assert severities <= _VALID_SEVERITIES, (
                f"{rule_id} emitted an unknown severity: {sorted(severities)}"
            )
            continue
        expected = declared[rule_id]["severity"]
        assert severities == {expected}, (
            f"{rule_id}: spec declares '{expected}', code emitted {sorted(severities)}"
        )


def test_override_keys_exist_in_the_genre_profiles(declared):
    """A check cannot claim an override key the genre profiles do not register,
    and the key is what a profile uses to raise or lower it."""
    profiles = _load_yaml_sections(_NSM / "meta.genre-profiles.yaml")
    registered = set(profiles.get("check_override_keys") or {})

    for rule_id, key in GATE_OVERRIDE_KEYS.items():
        assert rule_id in declared, (
            f"{rule_id} is declared genre-overridable but is not in any gate spec"
        )
        assert key in registered, (
            f"{rule_id} claims override key '{key}', which is not registered in "
            f"meta.genre-profiles.yaml § check_override_keys"
        )


def test_gate_severity_reads_the_meta_file():
    """gate_severity() must return what the spec says, not the fallback."""
    for rule_id, spec in _get_gate_rules().items():
        assert gate_severity(rule_id, "inform") == spec["severity"]

    # An unknown rule falls back rather than exploding — the validator must still
    # run if a meta file is unreadable.
    assert gate_severity("invest.does-not-exist", "warn") == "warn"


def test_both_gates_are_represented(declared):
    assert any(r.startswith("invest.") for r in declared)
    assert any(r.startswith("spidr.") for r in declared)


# ─── The spec must not contradict itself ──────────────────────────────────────
#
# Each gate spec states its rules twice: once in the human-facing per-criterion /
# per-dimension blocks, and once in the machine-facing pass_3_rules list that the
# validator actually reads. Two statements of one rule is two places for the rule
# to be. If an author updates the prose block and not pass_3_rules, the docs say
# one thing and the validator does another — with nothing to catch it, because the
# validator only ever reads the second block.

def _walk_declarations(node, found: dict[str, str]) -> dict[str, str]:
    """Collect every {id, severity} pair anywhere in a gate spec."""
    if isinstance(node, dict):
        rid, sev = node.get("id"), node.get("severity")
        if isinstance(rid, str) and rid.startswith(("invest.", "spidr.")) and sev:
            # Severity is sometimes prosed: "warn (genre-overridable via ...)".
            found.setdefault(rid, str(sev).strip().split()[0])
        for value in node.values():
            _walk_declarations(value, found)
    elif isinstance(node, list):
        for item in node:
            _walk_declarations(item, found)
    return found


@pytest.fixture(scope="module")
def prose_declarations() -> dict[str, str]:
    found: dict[str, str] = {}
    for fname in ("meta.invest-gate.yaml", "meta.spidr-gate.yaml"):
        _walk_declarations(_load_yaml_sections(_NSM / fname), found)
    return found


def test_prose_blocks_and_pass_3_rules_agree(declared, prose_declarations):
    """Every rule the spec's prose declares as actionable must appear in the
    pass_3_rules list the validator reads — with the same severity."""
    for rule_id, severity in sorted(prose_declarations.items()):
        if severity == "none":
            # Deliberately not a Pass 3 check (Pass 4 only, or no structural proxy).
            assert rule_id not in declared, (
                f"{rule_id} is declared 'severity: none' in the spec prose but "
                f"appears in pass_3_rules — the spec contradicts itself"
            )
            continue

        assert rule_id in declared, (
            f"{rule_id} is described in the gate spec prose but is absent from "
            f"pass_3_rules — the validator reads pass_3_rules, so this rule is "
            f"documented and not enforced"
        )
        assert declared[rule_id]["severity"] == severity, (
            f"{rule_id}: spec prose says '{severity}', pass_3_rules says "
            f"'{declared[rule_id]['severity']}' — the spec contradicts itself"
        )


def test_every_pass_3_rule_is_described_in_the_prose(declared, prose_declarations):
    """The inverse: a rule in pass_3_rules with no prose block is a rule an author
    cannot look up when it fails their build."""
    undescribed = sorted(set(declared) - set(prose_declarations))
    assert not undescribed, (
        f"in pass_3_rules but not described anywhere in the gate spec prose: "
        f"{undescribed}"
    )
