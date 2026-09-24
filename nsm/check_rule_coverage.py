"""
Business Rule Coverage Checker.

Verifies that every machine-enforced BR ID in docs/BUSINESS-RULES.md is referenced
by at least one test fixture, and that every expected.yaml declares a business_rule
field.

**A fixture has two possible homes, and the rule does not care which.** Most rules are
enforced by a validator pass, so their fixture is a universe in `nsm/test/` declaring
`business_rule:` in its `expected.yaml`. Some rules are enforced by a *tool* rather than
a pass — Continuity takes a plan and a manifest, two inputs, which no single universe
directory can express — so their fixture is a pytest module in `tests/` declaring a
module-level `BUSINESS_RULES = [...]`.

The check is "every machine-enforced rule has a covering fixture". Where that fixture
lives is an implementation detail of the check it covers; requiring the `nsm/test/` home
would force an implemented, enforced rule to be catalogued as GAP, which is a false entry
in the catalogue that is the single source of truth for what the engine enforces.

Called by validate.py --test after all fixtures pass.
Also callable standalone: python nsm/check_rule_coverage.py
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script: python nsm/check_rule_coverage.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("nsm.check_rule_coverage", run_name="__main__")
    raise SystemExit(0)


import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore


# BR IDs that are governance/process rules — not machine-enforced,
# so they cannot have fixture coverage and are excluded from the gap check.
MANUAL_ONLY_PREFIXES = ("BR-G",)

SEV1_BROKEN: set[str] = set()  # No rules currently classified SEV-1


class DuplicateRuleIdError(Exception):
    """Two catalogue rows claim the same BR ID — BR-G17.

    A BR ID is an identity. Parsing identities into a set merges duplicates rather
    than colliding them, so the catalogue documents two rules while the report counts
    one, one of them silently inherits the other's fixture coverage, and the run stays
    green. Fatal at parse time, naming every row that claims the ID.
    """


def _is_manual(br_id: str) -> bool:
    return any(br_id.startswith(pfx) for pfx in MANUAL_ONLY_PREFIXES)


def _find_project_root(start: Path) -> Path:
    """Walk up from `start` looking for the repo root.

    It never walked: `parent` was computed and never assigned back to `current`, so
    the loop tested the same directory ten times and fell through to `Path.cwd()`.
    `python nsm/check_rule_coverage.py` therefore found the catalogue only when the
    caller happened to be standing in the repo root, and printed "catalog not found"
    from anywhere else. Masked in CI and in `validate.py --test`, which both pass the
    catalogue path explicitly (BUG-12).
    """
    current = start if start.is_dir() else start.parent
    for _ in range(10):
        if (current / "nsm" / "validate.py").exists():
            return current
        parent = current.parent
        if parent == current:  # filesystem root; nowhere left to walk
            break
        current = parent
    return Path.cwd()


_CATEGORY_HEADING = re.compile(r"^##\s+Category\b.*$", re.MULTILINE)
_ANY_H2 = re.compile(r"^##\s+.*$", re.MULTILINE)


def _category_spans(text: str) -> list[tuple[int, int]]:
    """Character ranges of the `## Category N` sections — where rules are defined.

    A rule is defined once, in a category table. The Gap Summary and any other H2
    section may reference the same ID; those are cross-references, not definitions,
    and BR-G17 does not apply to them.
    """
    boundaries = [m.start() for m in _ANY_H2.finditer(text)] + [len(text)]
    spans: list[tuple[int, int]] = []
    for m in _CATEGORY_HEADING.finditer(text):
        end = next(b for b in boundaries if b > m.start())
        spans.append((m.start(), end))
    return spans


def extract_br_ids_from_catalog(
    catalog_path: Path,
) -> tuple[set[str], set[str], set[str]]:
    """
    Parse docs/BUSINESS-RULES.md and return (all_ids, machine_enforced_ids, gap_ids).

    Extracts BR IDs from table rows: cells matching | BR-XX |
    Identifies GAP, DEPRECATED and DISABLED rules by checking the last cell in the row.
    machine_enforced_ids excludes: BR-G* (governance/manual), GAP, DEPRECATED and
    DISABLED rules.
    gap_ids: rules documented but not currently enforced by the validator — not yet
    implemented (GAP), retired (DEPRECATED), or switched off by decision (DISABLED).
    """
    text = catalog_path.read_text(encoding="utf-8")

    # Row pattern: a table line containing a BR ID
    row_pattern = re.compile(r"^\s*\|\s*(BR-[A-Z]+\d+)\s*\|(.+)", re.MULTILINE)

    all_ids: set[str] = set()
    gap_ids: set[str] = set()
    # BR-G17: an ID is an identity. Track every row that *defines* one, so a duplicate
    # collides here rather than being absorbed by the set below.
    #
    # Scope is the `## Category N` tables — those are where a rule is defined. The Gap
    # Summary lists some of the same IDs again as cross-references; a rule appearing in
    # both is the document working, not a collision.
    claimed_at: dict[str, list[int]] = {}
    definition_spans = _category_spans(text)

    for m in row_pattern.finditer(text):
        br_id = m.group(1)
        rest = m.group(2)
        if any(start <= m.start() < end for start, end in definition_spans):
            line_no = text.count("\n", 0, m.start()) + 1
            claimed_at.setdefault(br_id, []).append(line_no)
        all_ids.add(br_id)
        # Exclude GAP rules (not yet implemented), DEPRECATED rules (retired) and
        # DISABLED rules (implemented, switched off by a recorded decision)
        if re.search(r"\|\s*(GAP|DEPRECATED|DISABLED)\s*\|?\s*$", rest):
            gap_ids.add(br_id)

    duplicates = {bid: lines for bid, lines in claimed_at.items() if len(lines) > 1}
    if duplicates:
        detail = "; ".join(
            f"{bid} claimed on lines {', '.join(str(n) for n in lines)}"
            for bid, lines in sorted(duplicates.items())
        )
        raise DuplicateRuleIdError(
            f"{catalog_path}: a BR ID identifies exactly one rule, but {detail}. "
            "Two rows sharing an ID merge into one rule that inherits the other's "
            "fixture coverage, and the run stays green (BR-G17). Give each rule its "
            "own ID."
        )

    machine_ids: set[str] = {
        bid for bid in all_ids
        if not _is_manual(bid) and bid not in gap_ids
    }
    return all_ids, machine_ids, gap_ids


def collect_fixture_coverage(test_dir: Path) -> tuple[dict[str, list[str]], list[str]]:
    """
    Read all expected.yaml files. Return (coverage_map, missing_field_fixtures).
    coverage_map: { br_id -> [fixture_id, ...] }
    missing_field_fixtures: fixture IDs with no business_rule field

    **`missing` is the default outcome.** Every fixture ends up in one bucket or the
    other: it declared a rule, or it is reported as not having done so. The old shape
    had a third, silent path — a fixture with no `business_rule` key fell into a regex
    fallback, and if the file mentioned any BR ID *anywhere* (a comment, a `reason:`
    string) the fallback ran, found no line starting with `business_rule:`, and added
    the fixture to **neither** list. It escaped the check that exists to guarantee
    every fixture declares what it covers (BUG-13). Only a fixture mentioning no BR ID
    at all was ever reported.
    """
    coverage: dict[str, list[str]] = {}
    missing: list[str] = []

    for fixture_dir in sorted(test_dir.iterdir()):
        if not fixture_dir.is_dir():
            continue
        expected_path = fixture_dir / "expected.yaml"
        if not expected_path.exists():
            continue

        text = expected_path.read_text(encoding="utf-8")

        # 1. The declared field, parsed as YAML.
        declared: list[str] = []
        if yaml is not None:
            try:
                data = yaml.safe_load(text)
            except Exception:
                data = None
            if isinstance(data, dict) and "business_rule" in data:
                value = data["business_rule"]
                declared = ([str(v) for v in value] if isinstance(value, list)
                            else [str(value)])

        # 2. Failing that, the `business_rule:` line itself — for a file YAML cannot
        #    parse, where the declaration is still legible. Scoped to that line: a BR
        #    ID mentioned anywhere else in the file is prose, not a declaration.
        if not declared:
            for line in text.splitlines():
                if line.strip().startswith("business_rule:"):
                    declared = re.findall(r"BR-[A-Z]+\d+", line)
                    break

        # 3. Neither yielded an ID. That is the whole of the condition — there is no
        #    fourth branch in which a fixture is silently neither covered nor missing.
        if not declared:
            missing.append(fixture_dir.name)
            continue

        for br_id in declared:
            coverage.setdefault(br_id, []).append(fixture_dir.name)

    return coverage, missing


# A pytest module declares the rules it covers with a module-level
# `BUSINESS_RULES = ["BR-CT1", ...]` — the direct parallel of `business_rule:` in an
# expected.yaml. Read by regex rather than by import: the coverage checker must be able
# to report on a test module that does not currently import cleanly, which is exactly
# when the report matters most.
_PYTEST_RULES_RE = re.compile(
    r"^BUSINESS_RULES\s*=\s*\[(.*?)\]", re.MULTILINE | re.DOTALL
)


def collect_pytest_coverage(tests_dir: Path) -> dict[str, list[str]]:
    """Read `BUSINESS_RULES = [...]` from pytest modules. { br_id -> [module, ...] }.

    Unlike `collect_fixture_coverage`, a module with no declaration is not a failure:
    most test modules cover engine behaviour that carries no BR ID, and demanding a
    declaration from all of them would make the field noise. The `nsm/test/` fixtures
    are held to the stricter rule because a universe fixture exists *only* to exercise
    a catalogued rule.
    """
    coverage: dict[str, list[str]] = {}
    if not tests_dir.is_dir():
        return coverage

    for module in sorted(tests_dir.glob("test_*.py")):
        text = module.read_text(encoding="utf-8", errors="replace")
        match = _PYTEST_RULES_RE.search(text)
        if not match:
            continue
        for br_id in re.findall(r"BR-[A-Z]+\d+", match.group(1)):
            coverage.setdefault(br_id, []).append(module.name)
    return coverage


def check_coverage(
    catalog_path: Path,
    test_dir: Path,
    verbose: bool = False,
    pytest_dir: Path | None = None,
) -> tuple[bool, list[str]]:
    """
    Run the full coverage check. Returns (passed, messages).
    passed=True means no gaps found (missing field is always a failure).
    """
    messages: list[str] = []

    try:
        all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(catalog_path)
    except DuplicateRuleIdError as exc:
        # The parser raises so callers can catch the type; the CLI renders it as a
        # normal blocking failure rather than a traceback (BR-G17).
        return False, [f"[coverage] FAIL: {exc}"]

    # BR-G20 — fail closed. This was `return True  # Don't block if catalog unreadable`,
    # so emptying the catalogue, corrupting it, or changing the table format enough that
    # the row regex stopped matching disarmed the one gate that guarantees every
    # enforced rule has a covering fixture — and `validate.py --test` printed the
    # warning among ~110 lines of fixture output and exited 0.
    #
    # The two absences are different, and the caller has already told them apart: a
    # catalogue *file* that was never shipped is the installed-engine case and is
    # skipped by validate.py before reaching here. A catalogue that is present and
    # yields zero rules is damage, and damage is not a state to pass over.
    if not all_ids:
        messages.append(
            f"[coverage] FAIL: no BR IDs found in {catalog_path}. The catalogue is "
            f"present but parses to zero rules — it has been emptied, corrupted, or "
            f"its table format has changed so the row pattern no longer matches. "
            f"Refusing to report coverage over a catalogue that declares nothing: "
            f"this gate is what guarantees every enforced rule has a fixture, and a "
            f"gate that disarms itself on damage to its own input is worse than no "
            f"gate (BR-G20)."
        )
        return False, messages

    coverage, missing_field = collect_fixture_coverage(test_dir)

    # Rules whose check is a tool rather than a pass declare their fixture in pytest.
    if pytest_dir is None:
        pytest_dir = catalog_path.parent.parent / "tests"
    for br_id, modules in collect_pytest_coverage(pytest_dir).items():
        coverage.setdefault(br_id, []).extend(modules)

    # 1. Fixtures missing business_rule field
    no_field_failures = []
    for fid in missing_field:
        no_field_failures.append(f"  {fid}")

    # 2. Machine-enforced BRs with no fixture coverage
    uncovered = sorted(
        bid for bid in machine_ids if bid not in coverage
    )

    passed = True

    if no_field_failures:
        passed = False
        messages.append(
            f"[coverage] FAIL: {len(no_field_failures)} fixture(s) missing "
            f"'business_rule' field:"
        )
        messages.extend(no_field_failures)

    if uncovered:
        passed = False
        messages.append(
            f"[coverage] FAIL: {len(uncovered)} machine-enforced BR ID(s) have "
            f"no covering fixture:"
        )
        for bid in uncovered:
            messages.append(f"  {bid}")
        messages.append(
            "  → Add a fixture for each uncovered rule, or mark it "
            "'GAP' in the Status column of docs/BUSINESS-RULES.md "
            "if it is not yet implemented in the validator."
        )

    if verbose and passed:
        messages.append(
            f"[coverage] PASS: all {len(machine_ids)} machine-enforced BR IDs "
            f"covered by {sum(len(v) for v in coverage.values())} fixture references "
            f"across {len(coverage)} unique IDs "
            f"({len(gap_ids)} GAP/DEPRECATED/DISABLED rules and "
            f"{len([b for b in all_ids if _is_manual(b)])} "
            f"governance rules excluded from requirement)."
        )

    return passed, messages


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Business rule coverage checker")
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args(argv)

    root = _find_project_root(Path(__file__))
    catalog = root / "docs" / "BUSINESS-RULES.md"
    test_dir = root / "nsm" / "test"

    if not catalog.exists():
        print(f"ERROR: catalog not found at {catalog}", file=sys.stderr)
        return 1

    passed, messages = check_coverage(catalog, test_dir, verbose=args.verbose or True)
    for msg in messages:
        print(msg)

    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
