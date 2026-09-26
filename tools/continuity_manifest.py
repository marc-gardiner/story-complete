"""The Continuity test manifest — the implementation-side input, Layers 0 and 1.

Format spec: `docs/CONTINUITY-MANIFEST.md`. Self-model: `object.test-continuity`
(`manifest-provenance-required`).

A conformance run matches two documents: the test plan `continuity_plan.py` derives from
the spec graph, and the manifest an extractor derives from the implementation. This
module owns the second one — parsing it, and refusing it when it is not what it claims to
be.

**Layer 0 is BR-CT1 and it runs first, alone.** A manifest with no extraction provenance
is rejected *unread*. Every later layer would otherwise be validating a self-report: the
same harness that can override the spine can write a flattering manifest, and a manifest
that conforms perfectly to this format proves nothing about the code unless it was
mechanically derived from the code. Checking assertions against a self-report produces a
confident answer to the wrong question, which is worse than no answer.

The provenance block is deliberately weak — a determined harness can fabricate it,
exactly as ADR 0006 says of the ratification hash. What it catches is the failure that
happens by default rather than by malice: a harness summarising its own work instead of
collecting it.

**Layer 1** is format conformance. A manifest that does not parse is a malformed input,
not a spec violation, so these findings carry no BR ID — they are raised, not reported.
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.continuity_manifest", run_name="__main__")
    raise SystemExit(0)


import json
from typing import Union

MANIFEST_VERSION = "1.0"

# BR-CT1. All three are required: a partial provenance block is not a weaker claim,
# it is an unverifiable one — the same reading BR-S19 gives a `ratified` block with no
# `sha`, which blocks rather than being silently skipped.
REQUIRED_PROVENANCE_FIELDS = ("extractor", "method", "collected_at")

# `static-analysis` is the honest fallback where a stack has no collection API: it means
# the extractor read the test source rather than asking the runner what it collected.
# Accepted, but recorded, so the report can say which was used instead of treating the
# two as equivalent.
EXTRACTION_METHODS = ("runner-collection", "static-analysis")

RESULT_OUTCOMES = ("pass", "fail", "skip", "error")

_REQUIRED_TEST_FIELDS = ("test_id", "scene", "asserts")


class ManifestError(Exception):
    """The manifest is not usable as a conformance input.

    Raised rather than returned as a finding: a run against an unusable manifest has
    nothing to report *about the spec*, and reporting one would imply the comparison
    happened.
    """


def kind_vocabulary() -> set[str]:
    """The allowed `tests[].kind` values — `coverage_role`'s vocabulary, from the registry.

    Read, never restated. `coverage_role` already answers the question BR-CT4 asks —
    *what kind of coverage is this?* — on the spec side, and a manifest-side vocabulary
    for the same axis would need a translation table between spec-side `adversarial` and
    implementation-side `negative` forever. The translation table is where the drift
    would live (ADR 0005).

    One vocabulary, one registry, two enforcement points: Pass 1 checks node headers
    (BR-S16), Layer 1 checks the manifest, because a manifest is not a node and Pass 1
    never sees one.
    """
    from nsm._common import _load_yaml_sections
    from nsm.validate import NSM_DIR

    data = _load_yaml_sections(NSM_DIR / "meta.schema.yaml")
    return set((data.get("enum_values") or {}).get("coverage_role") or [])


def _check_provenance(manifest: dict) -> None:
    """Layer 0 — BR-CT1. Runs before anything else touches the manifest."""
    if "provenance" not in manifest:
        raise ManifestError(
            "BR-CT1: the manifest carries no `provenance` block, so it is a "
            "self-report rather than an extraction. Rejected unread — no later layer "
            "runs, because matching assertions against a self-report produces a "
            "confident answer to the wrong question. See docs/CONTINUITY-MANIFEST.md."
        )
    prov = manifest["provenance"]
    if not isinstance(prov, dict):
        raise ManifestError(
            f"BR-CT1: `provenance` is a {type(prov).__name__}, expected an object. "
            f"A provenance block that cannot be read asserts nothing checkable."
        )
    missing = [f for f in REQUIRED_PROVENANCE_FIELDS if not prov.get(f)]
    if missing:
        raise ManifestError(
            f"BR-CT1: `provenance` is missing {', '.join(missing)}. A partial "
            f"provenance block is not a weaker claim — it is an unverifiable one."
        )
    if prov["method"] not in EXTRACTION_METHODS:
        raise ManifestError(
            f"BR-CT1: unknown extraction method {prov['method']!r}; "
            f"expected one of {', '.join(EXTRACTION_METHODS)}."
        )


def _check_tests(manifest: dict) -> list[dict]:
    """Layer 1 — the `tests[]` array conforms."""
    tests = manifest.get("tests")
    if not isinstance(tests, list):
        raise ManifestError(
            f"`tests` is a {type(tests).__name__}, expected a list"
        )

    kinds = kind_vocabulary()
    seen: set[str] = set()
    normalized: list[dict] = []

    for index, entry in enumerate(tests):
        if not isinstance(entry, dict):
            raise ManifestError(f"tests[{index}] is not an object")
        missing = [f for f in _REQUIRED_TEST_FIELDS if f not in entry]
        if missing:
            raise ManifestError(
                f"tests[{index}] is missing {', '.join(missing)}"
            )
        test_id = entry["test_id"]
        if not isinstance(test_id, str):
            raise ManifestError(
                f"tests[{index}].test_id is a {type(test_id).__name__}, "
                f"expected a string"
            )
        # test_id is the key results[] joins on. A duplicate makes that join
        # ambiguous, which is BR-S20's failure one artifact over: the join silently
        # produces the wrong answer rather than failing.
        if test_id in seen:
            raise ManifestError(f"duplicate test_id {test_id!r}")
        seen.add(test_id)

        if not isinstance(entry["asserts"], list):
            raise ManifestError(
                f"tests[{index}].asserts is a {type(entry['asserts']).__name__}, "
                f"expected a list of outcome IDs"
            )
        kind = entry.get("kind", "") or ""
        if kind and kind not in kinds:
            raise ManifestError(
                f"tests[{index}].kind {kind!r} is not in the coverage vocabulary "
                f"({', '.join(sorted(kinds))}) — meta.schema.yaml § "
                f"enum_values.coverage_role"
            )
        normalized.append({
            "test_id":    test_id,
            "scene":      entry["scene"],
            "asserts":    list(entry["asserts"]),
            "kind":       kind,
            "nfr_checks": list(entry.get("nfr_checks") or []),
        })

    return normalized


def _check_results(manifest: dict, known_test_ids: set[str]) -> list[dict]:
    """Layer 1 — the optional `results[]` array conforms and joins."""
    results = manifest.get("results")
    if results is None:
        return []
    if not isinstance(results, list):
        raise ManifestError(
            f"`results` is a {type(results).__name__}, expected a list"
        )

    seen: set[str] = set()
    normalized: list[dict] = []
    for index, entry in enumerate(results):
        if not isinstance(entry, dict):
            raise ManifestError(f"results[{index}] is not an object")
        test_id = entry.get("test_id")
        if not isinstance(test_id, str):
            raise ManifestError(
                f"results[{index}].test_id is a {type(test_id).__name__}, "
                f"expected a string"
            )
        # The same rule `tests[]` carries, for the same reason. continuity_check builds
        # `{r["test_id"]: r["outcome"]}`, where the LAST entry wins — so a duplicate does
        # not make the join ambiguous, it makes it silently wrong. A retry-on-failure
        # harness emits exactly this shape (`t1: fail`, then `t1: pass`), and the run
        # would record a pass over a suite that failed, with BR-CT8 never firing.
        if test_id in seen:
            raise ManifestError(f"duplicate result for test_id {test_id!r}")
        seen.add(test_id)
        if test_id not in known_test_ids:
            raise ManifestError(
                f"results[{index}] reports on {test_id!r}, which is not in tests[] — "
                f"a result for a test the manifest does not declare cannot be joined"
            )
        outcome = entry.get("outcome")
        if outcome not in RESULT_OUTCOMES:
            raise ManifestError(
                f"results[{index}].outcome {outcome!r} is not one of "
                f"{', '.join(RESULT_OUTCOMES)}"
            )
        normalized.append({
            "test_id":     test_id,
            "outcome":     outcome,
            "duration_ms": entry.get("duration_ms"),
        })
    return normalized


def parse_manifest(source: Union[str, bytes, dict]) -> dict:
    """Parse and validate a manifest. Layer 0 first, then Layer 1.

    Returns a normalized manifest: every test carries `kind` and `nfr_checks` (empty
    when absent), `results` is always a list, and `collection_only` records whether the
    suite was actually run. That last flag matters — a manifest with no results can
    answer "does the suite cover what the spec declares?" but not "does it pass?", and
    an unrun suite must not read as a clean one.
    """
    if isinstance(source, (str, bytes)):
        try:
            manifest = json.loads(source)
        except json.JSONDecodeError as exc:
            raise ManifestError(f"manifest does not parse as JSON: {exc}") from exc
    else:
        manifest = source

    if not isinstance(manifest, dict):
        raise ManifestError(
            f"manifest is a {type(manifest).__name__}, expected an object"
        )

    # Layer 0 before Layer 1, always. A manifest that is both unprovenanced and
    # malformed must report the provenance failure: fixing the JSON of a self-report
    # produces a well-formed self-report.
    _check_provenance(manifest)

    version = manifest.get("manifest_version")
    if version != MANIFEST_VERSION:
        raise ManifestError(
            f"unknown manifest_version {version!r}; this engine reads "
            f"{MANIFEST_VERSION!r}"
        )

    tests = _check_tests(manifest)
    results = _check_results(manifest, {t["test_id"] for t in tests})

    return {
        "manifest_version": version,
        "provenance":       dict(manifest["provenance"]),
        "tests":            tests,
        "results":          results,
        # A content test, not a key-presence test. `"results": []` carries the key and
        # judges nothing: BR-CT8 cannot fire for any scene, so the run presented as clean
        # while claiming it had answered pass/fail. A suite that ran and collected zero
        # outcomes is arguably a third state, but collection-only is the reading that
        # cannot overstate — and overstating is the only error that matters here.
        "collection_only":  not results,
    }
