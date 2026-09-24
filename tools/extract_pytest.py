"""Reference extractor — a Continuity test manifest from a pytest suite.

Format: `docs/CONTINUITY-MANIFEST.md`. This is the honest producer BR-CT1 needs: the
rule says "extracted, not self-reported", and without at least one tool that actually
extracts, every consumer hand-rolls the step the rule exists to guarantee.

Runs **client-side**. Story Complete never sees the consumer's code — only the manifest
crosses the boundary.

Two rules make this an extraction rather than a description, and an extractor for another
runner should copy both:

1. **Ask the runner; do not read the source.** `pytest --collect-only` reports what pytest
   will actually run, including parametrization and conditional skips. Parsing the test
   files instead would report what someone *wrote*, which is the described/observed
   distinction Layer 0 exists to enforce.
2. **Stamp your own provenance.** The tool that did the collecting is the tool that signs
   for it. That is the whole of what makes the claim auditable.

Scene and outcome IDs come from the tests themselves, by two conventions tried in order:
a `@pytest.mark.scene("scene.x", asserts=[...])` marker, then outcome IDs parsed out of
the docstring — the convention this repo's own suite already uses, where each test names
the outcome ID it covers.

A test whose scene cannot be determined is **omitted, never guessed**. A guessed mapping
produces a green Layer 2 over a suite that does not cover what the report claims, which
is precisely the failure this layer exists to prevent.
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.extract_pytest", run_name="__main__")
    raise SystemExit(0)


import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

from tools.continuity_manifest import MANIFEST_VERSION, parse_manifest

EXTRACTOR = "story-complete-pytest@0.1.0"

# `{scene-id}/o{n}` — the stable outcome ID (BR-S20). The same shape the plan emits, so
# the two sides of the join cannot disagree about what an ID looks like.
_OUTCOME_ID_RE = re.compile(r"\b(scene\.[a-z0-9-]+)/o(\d+)\b")

# junit-xml is parsed with the stdlib XML parser, not a regex. A self-closing
# `<testcase ... />` (the shape pytest emits for a pass) has no child elements, and a
# regex scanning forward for the next `</testcase>` reads the *following* test's
# `<failure>` as this one's — reporting a passing test as failed. The runner's record is
# the ground truth Layer 0 rests on; parsing it approximately defeats the point.
_OUTCOME_BY_TAG = {"failure": "fail", "error": "error", "skipped": "skip"}


def _run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(
        cmd, cwd=str(cwd), capture_output=True, text=True, check=False
    )
    return proc.returncode, proc.stdout + proc.stderr


def collect(project: Path, pytest_args: list[str]) -> tuple[list[str], str]:
    """Ask pytest what it will run. Returns (node ids, the command as run)."""
    cmd = [sys.executable, "-m", "pytest", "--collect-only", "-q", *pytest_args]
    code, out = _run(cmd, project)
    # `--collect-only -q` prints one node id per line, then a summary line. Exit code 5
    # means "no tests collected", which is a real answer, not a failure to extract.
    if code not in (0, 5):
        raise RuntimeError(f"pytest collection failed ({code}):\n{out}")
    node_ids = [
        line.strip() for line in out.splitlines()
        if "::" in line and not line.startswith(("=", "_", " "))
    ]
    return node_ids, " ".join(["pytest", "--collect-only", "-q", *pytest_args])


def _scene_and_outcomes(docstring: str) -> tuple[str, list[str]]:
    """Read the scene and outcome IDs a test's docstring names.

    The docstring convention is the fallback, and it is the one this repo already
    follows: `\"\"\"scene.test-suite-generated/o1 — no scene is silently skipped.\"\"\"`
    Every outcome ID mentioned is taken as asserted; the scene is the one they share.
    """
    found = _OUTCOME_ID_RE.findall(docstring or "")
    if not found:
        return "", []
    scenes = {scene for scene, _ in found}
    # A docstring naming outcomes from two scenes is ambiguous about which scene the
    # test covers. Omit rather than pick — see the module docstring.
    if len(scenes) != 1:
        return "", []
    scene = next(iter(scenes))
    return scene, sorted({f"{s}/o{n}" for s, n in found})


def _load_marked_tests(project: Path, node_ids: list[str]) -> dict[str, dict]:
    """Read `@pytest.mark.scene(...)` markers and docstrings via pytest's own collection.

    Imports the test modules through pytest so that markers are resolved the way pytest
    resolves them — asking the runner rather than re-implementing its semantics.
    """
    import importlib.util

    meta: dict[str, dict] = {}
    for node_id in node_ids:
        path_part, _, test_part = node_id.partition("::")
        module_path = project / path_part
        if not module_path.exists():
            continue
        try:
            spec = importlib.util.spec_from_file_location(
                f"_ct_{abs(hash(str(module_path)))}", module_path
            )
            if spec is None or spec.loader is None:
                continue
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception:
            # A module that will not import cannot be described. Omitting it is honest;
            # inventing an entry for it is the guess this extractor refuses to make.
            continue
        # Follow the node id's own path — `Class::Nested::test_x` is
        # module.Class.Nested.test_x. This used to look the bare function name up on
        # the module and then on any top-level class that had it, so a nested-class
        # test was never found and was omitted despite naming its scene, and two
        # classes sharing a method name both read the first one's docstring (BUG-A02).
        func = module
        for part in test_part.split("[")[0].split("::"):
            func = getattr(func, part, None)
            if func is None:
                break
        if func is None:
            continue

        scene, asserts, kind, nfr = "", [], "", []
        for mark in getattr(func, "pytestmark", []):
            if mark.name == "scene":
                scene = mark.args[0] if mark.args else mark.kwargs.get("scene", "")
                asserts = list(mark.kwargs.get("asserts") or [])
                kind = mark.kwargs.get("kind", "") or ""
                nfr = list(mark.kwargs.get("nfr_checks") or [])
        if not scene:
            scene, asserts = _scene_and_outcomes(func.__doc__ or "")
        if scene:
            meta[node_id] = {
                "scene": scene, "asserts": asserts, "kind": kind, "nfr_checks": nfr,
            }
    return meta


def _junit_address(node_id: str) -> tuple[str, str]:
    """The (classname, name) pytest's junit writer derives from a node id.

    Mirrors `_pytest.junitxml.mangle_test_address`: the file path becomes a dotted
    module path, every `::` segment but the last joins it as a class, and the
    parametrisation stays on the name. The mapping is lossy in that direction — `.`
    means both "directory" and "class" — so it is never inverted. Collected ids are
    mangled forwards and looked up instead, which keeps the id the runner reported.
    """
    path, bracket, params = node_id.partition("[")
    names = path.split("::")
    names[0] = re.sub(r"\.py$", "", names[0].replace("/", "."))
    names[-1] += bracket + params
    return ".".join(names[:-1]), names[-1]


def run_suite(project: Path, pytest_args: list[str], report: Path) -> list[dict]:
    """Run the suite and read the runner's own junit record. Observed, not described.

    Each result carries the node id `--collect-only` reported for that test. This used
    to rebuild the id from junit's dotted `classname`, which turned a test inside a
    class into `tests/test_x/TestG.py::test_b` — a path that does not exist — so every
    class-based result failed to join and was then discarded (BUG-A02). A junit case
    that matches no collected id is an extraction failure, never a guess.
    """
    node_ids, _ = collect(project, pytest_args)
    by_address: dict[tuple[str, str], str] = {}
    for node_id in node_ids:
        address = _junit_address(node_id)
        if address in by_address:
            raise RuntimeError(
                f"junit cannot tell {by_address[address]!r} from {node_id!r} — both "
                f"report as {'::'.join(address)!r}, so their results cannot be joined"
            )
        by_address[address] = node_id

    cmd = [sys.executable, "-m", "pytest", f"--junit-xml={report}", *pytest_args]
    _run(cmd, project)
    if not report.exists():
        return []

    import xml.etree.ElementTree as ET

    try:
        root = ET.parse(report).getroot()
    except ET.ParseError as exc:
        raise RuntimeError(f"could not read the junit report: {exc}") from exc

    results: list[dict] = []
    for case in root.iter("testcase"):
        address = (case.get("classname", ""), case.get("name", ""))
        test_id = by_address.get(address)
        if test_id is None:
            raise RuntimeError(
                f"the junit report has a result for {'::'.join(address)!r}, which "
                f"matches no test pytest collected — it cannot be joined, and dropping "
                f"it would report a suite run while discarding what it observed"
            )

        outcome = "pass"
        for child in case:
            if child.tag in _OUTCOME_BY_TAG:
                outcome = _OUTCOME_BY_TAG[child.tag]
                break

        time_s = case.get("time")
        results.append({
            "test_id": test_id,
            "outcome": outcome,
            "duration_ms": int(float(time_s) * 1000) if time_s else None,
        })
    return results


def _git_commit(project: Path) -> str:
    code, out = _run(["git", "rev-parse", "HEAD"], project)
    return out.strip() if code == 0 else ""


def build_manifest(
    project: Path, pytest_args: list[str], results: list[dict] | None = None,
    now: str = "",
) -> dict:
    """Collect, map to scenes, and stamp provenance. The whole of extraction."""
    node_ids, command = collect(project, pytest_args)
    meta = _load_marked_tests(project, node_ids)

    tests = [
        {
            "test_id":    node_id,
            "scene":      info["scene"],
            "asserts":    info["asserts"],
            "kind":       info["kind"],
            "nfr_checks": info["nfr_checks"],
        }
        for node_id, info in sorted(meta.items())
    ]

    manifest = {
        "manifest_version": MANIFEST_VERSION,
        "provenance": {
            "extractor": EXTRACTOR,
            # The runner was asked; the source was not read. This is the claim.
            "method": "runner-collection",
            "collected_at": now or datetime.datetime.now(
                datetime.timezone.utc).replace(microsecond=0).isoformat(),
            "commit": _git_commit(project),
            "command": command,
        },
        "tests": tests,
    }
    if results is not None:
        # The one legitimate omission: a test left out of tests[] because its scene
        # could not be determined has nothing to join to, and neither does its result.
        # This was `r["test_id"] in known`, which also discarded every result that
        # failed to join for any other reason — and a result that cannot join is an
        # extractor defect. It stays in, so parse_manifest refuses it loudly rather
        # than the manifest claiming a suite ran while dropping what it observed
        # (BUG-A02).
        omitted = set(node_ids) - {t["test_id"] for t in tests}
        manifest["results"] = [r for r in results if r["test_id"] not in omitted]
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract a Continuity test manifest from a pytest suite."
    )
    parser.add_argument("--project", type=Path, default=Path.cwd(),
                        help="the implementation repo root (default: cwd)")
    parser.add_argument("--output", type=Path, help="write here (default: stdout)")
    parser.add_argument("--run", action="store_true",
                        help="run the suite and include results[] (default: collect only)")
    parser.add_argument("pytest_args", nargs="*",
                        help="arguments passed through to pytest")
    args = parser.parse_args()

    results = None
    if args.run:
        report = args.project / ".continuity-junit.xml"
        try:
            results = run_suite(args.project, args.pytest_args, report)
        finally:
            report.unlink(missing_ok=True)

    try:
        manifest = build_manifest(args.project, args.pytest_args, results)
        parse_manifest(manifest)  # never emit a manifest our own checker would refuse
    except Exception as exc:
        print(f"extraction failed: {exc}", file=sys.stderr)
        raise SystemExit(1)

    text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        covered = len({t["scene"] for t in manifest["tests"]})
        print(f"{len(manifest['tests'])} tests over {covered} scenes -> {args.output}")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
