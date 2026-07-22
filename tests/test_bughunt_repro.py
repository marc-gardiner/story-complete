"""Bug-hunt repro tests — 2026-07-21 sweep. **All fixed; all now permanent.**

Each test asserted the CORRECT behaviour, so each FAILED while its bug was unfixed.
That is what made them evidence rather than opinion. Every one has since been un-gated
as its fix landed, which was the entire point of the gate — they are ordinary
regression tests now, and the bugs cannot come back silently. Full analysis:
`docs/plans/bug-hunt-remediation-2026-07-21.md`; the class-level guards that stop these
*shapes* returning are in `tests/test_ratchets.py`.

Several assertions were sharpened as their fix landed, and each is noted where it
happens: a proxy that counted raw `|` characters could not tell an escaped pipe from a
cell delimiter, and two tests described a contract the fix deliberately replaced. The
claim under test never moved.

`tests/bughunt_gate.py` and the `@bughunt` marker are kept for the next sweep.

Deliberately no module-level `BUSINESS_RULES` declaration: these tests are evidence of
defects, not covering fixtures for catalogued rules, and claiming BR coverage from here
would let a broken rule look covered (nsm/check_rule_coverage.py).
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from tests.bughunt_gate import bughunt

_ROOT = Path(__file__).resolve().parent.parent


# ─── helpers ─────────────────────────────────────────────────────────────────

def _node(nid, ntype, extra=None, prose="Body.\n"):
    header = {"id": nid, "type": ntype, "version": "1.0", "status": "active",
              "owned_by": "test"}
    if extra:
        header.update(extra)
    return "```json\n" + json.dumps(header, indent=2) + "\n```\n\n" + prose


def _run(args, cwd):
    return subprocess.run([sys.executable, *args], cwd=str(cwd),
                          capture_output=True, text=True)


# ─── BUG-01 ──────────────────────────────────────────────────────────────────
# The authoring export's "Satisfiable World State" section filters only
# `status == "stub"` (tools/nsm_context.py:222, _world_state_map). The validator's
# participation rule (nsm/_participation.py) excludes stub, draft AND deprecated, and
# _pass3_graph refuses to let a non-participating source satisfy a typed precondition.
# So the export offers an authoring agent world state that the validator will then
# reject — the export and the validator disagree about what exists.

def test_world_state_export_offers_only_nodes_the_validator_accepts():
    from nsm._node_io import load_nodes
    from nsm._participation import participates, node_status
    import tools.nsm_context as ctx

    nodes = load_nodes(_ROOT / "universes" / "story-complete")
    entries = ctx._world_state_map(nodes)

    leaked = sorted({
        f"{e['source']} ({node_status(nodes[e['source']])}) -> {e['outcome']}"
        for e in entries if not participates(nodes[e["source"]])
    })
    assert leaked == [], (
        "the authoring export offers world state from non-participating nodes. A typed "
        "precondition sourced from any of these is rejected by Pass 3, so the export is "
        "telling an authoring agent to write something the validator will block:\n  "
        + "\n  ".join(leaked)
    )


# ─── BUG-02 ──────────────────────────────────────────────────────────────────
# tools/visualize_radial.py:278 topo-sorts stories on edge type "follows_from".
# nsm/_graph.build_edges normalises follows_from to its inverse `leads_to` (line 82-83),
# so no edge of type "follows_from" ever exists in a serialize payload. The topo sort
# therefore sees zero edges, treats every story as a root, and returns them in
# alphabetical order — while the code comment claims "Primary: dependency order".

def test_radial_story_ring_is_ordered_by_dependency_not_alphabetically():
    import tools.visualize_radial as viz

    # story.alpha depends on story.zulu: alphabetical order is the REVERSE of causal order.
    nodes = [
        {"id": "story.alpha", "type": "story"},
        {"id": "story.zulu", "type": "story"},
    ]
    # What build_edges actually emits for `story.alpha: {follows_from: [story.zulu]}`.
    edges = [{"source": "story.zulu", "target": "story.alpha", "type": "leads_to"}]

    viz.compute_band_geometry({"story": 2}, 70.0)
    placed = viz.assign_radial_positions([dict(n) for n in nodes], edges)
    by_id = {n["id"]: n for n in placed}

    assert by_id["story.zulu"]["angle"] < by_id["story.alpha"]["angle"], (
        "the story ring must be ordered by dependency — story.zulu enables story.alpha, "
        "so it must be placed first. The topo sort runs on edge type 'follows_from', "
        "which build_edges never emits (it normalises to 'leads_to'), so ordering "
        "silently degrades to alphabetical."
    )


# ─── BUG-03 ──────────────────────────────────────────────────────────────────
# tools/mcp_server.py:88 — `dest = tmp_path / rel_path` where rel_path is a key of the
# client-supplied `universe_content` dict. pathlib discards the left operand when the
# right is absolute, so a caller can name any path on the server's filesystem. In
# hosted mode this is an authenticated arbitrary file write.

@pytest.mark.parametrize("key", [
    "{escape}",                       # absolute — pathlib discards the left operand
    "../escaped-the-sandbox.md",      # traversal
    "sub/../../escaped-the-sandbox.md",  # traversal that looks contained
])
def test_inline_universe_content_cannot_write_outside_its_sandbox(tmp_path, key):
    pytest.importorskip("mcp")
    from nsm._root import PathEscapeError
    from tools.mcp_server import _universe_dir

    escape_target = tmp_path / "escaped-the-sandbox.md"
    payload = {key.format(escape=escape_target): "written outside the universe dir"}

    # Refused, not skipped: dropping the key would silently validate a universe
    # missing a file the caller sent.
    with pytest.raises(PathEscapeError):
        with _universe_dir(None, payload):
            pass

    assert not escape_target.exists(), (
        f"universe_content wrote to {escape_target}, outside the temporary universe "
        "directory. Keys were joined with `tmp_path / rel_path`, and an absolute path "
        "(or a ../ traversal) escapes the sandbox entirely — arbitrary file write for "
        "any caller who reaches the MCP server."
    )


# ─── BUG-04 ──────────────────────────────────────────────────────────────────
# nsm/_cli.py:447-458 — the all-universes branch iterates the resolved root and reports
# whatever it finds. An empty root yields zero iterations, so `overall_exit` stays 0 and
# nothing is printed. nsm/_root.py's own docstring says this must never happen: "never a
# green run over zero universes... A validator that silently checks nothing is worse
# than no validator, because it is trusted."

def test_validating_an_empty_universe_root_is_not_reported_as_success(tmp_path):
    (tmp_path / "universes").mkdir()

    proc = _run([str(_ROOT / "nsm" / "validate.py")], cwd=tmp_path)

    assert proc.returncode != 0, (
        "the validator exited 0 over a universes root containing zero universes, "
        f"printing {proc.stdout.strip()!r}. A run that validated nothing must not "
        "report success — this is the merge gate, and it is trusted."
    )


# ─── BUG-05 ──────────────────────────────────────────────────────────────────
# tools/eval_writer.py:201-210 derives EVERY outcome's result from one scene-level
# boolean (`threshold_missed`, true when a BR-CT8 finding exists). BR-CT8 is computed in
# continuity_check.py:188-201 from the pass rate over covering TESTS and carries no
# outcome_id. So a scene that misses its threshold has every one of its outcomes recorded
# `fail` in an immutable evidence node, including outcomes whose covering tests passed.
# The module docstring forbids exactly this: "writing ... would manufacture evidence of a
# run that did not happen".

def test_eval_result_never_records_an_outcome_failure_no_layer_observed(tmp_path):
    from tools.eval_writer import write_back

    scene_dir = tmp_path / "scenes"
    scene_dir.mkdir(parents=True)
    (scene_dir / "scene.checkout.md").write_text(
        _node("scene.checkout", "scene", {
            "expected_outcomes": [
                {"id": "scene.checkout/o1", "outcome": "the cart totals correctly"},
                {"id": "scene.checkout/o2", "outcome": "the receipt is emailed"},
            ],
        }),
        encoding="utf-8",
    )

    plan = {"tests": [{
        "scene": "scene.checkout",
        "pass_threshold": 0.5,
        "assertions": [
            {"outcome_id": "scene.checkout/o1", "traceable": True},
            {"outcome_id": "scene.checkout/o2", "traceable": True},
        ],
    }]}
    # The run missed the scene's threshold, but no layer named an individual outcome as
    # failing: there is no BR-CT3 finding, so both outcomes were asserted by some test.
    # o1's asserting test passed; o2's failed. That is what Layer 3 observed, and it is
    # what the record must say — the whole defect was fanning BR-CT8's scene-level
    # verdict across both.
    report = {
        "layers_run": [0, 1, 2, 3],
        "conformance_unknown": [],
        "outcome_results": {"scene.checkout": {
            "scene.checkout/o1": "pass",
            "scene.checkout/o2": "fail",
        }},
        "findings": [{
            "rule": "BR-CT8", "layer": 3, "severity": "block", "scene": "scene.checkout",
            "outcome_id": "", "expected": "a pass rate of at least 0.50",
            "actual": "1/3 covering tests passed (0.33) — a skip is not a pass",
        }],
    }

    written = write_back(report, plan, tmp_path, run_date="2026-07-21")
    assert written, "expected an eval_result to be written"

    text = (tmp_path / "eval_results" / f"{written[0][0]}.md").read_text(encoding="utf-8")
    header = json.loads(text.split("```json\n", 1)[1].split("\n```", 1)[0])

    observed_failures = {
        oid for oid, verdict
        in report["outcome_results"]["scene.checkout"].items() if verdict == "fail"
    }
    fabricated = sorted(
        e["outcome_id"] for e in header["outcome_detail"]
        if e["result"] == "fail" and e["outcome_id"] not in observed_failures
    )
    assert fabricated == [], (
        "the eval_result records these outcomes as `fail` although no Continuity layer "
        f"observed them failing: {fabricated}. BR-CT8 is a scene-level verdict computed "
        "over tests and carries no outcome_id; fanning it out across every outcome "
        "manufactures per-outcome evidence in a record that is immutable by design."
    )


# ─── BUG-06 ──────────────────────────────────────────────────────────────────
# nsm/_node_write.py:33 — `norm = raw.replace("\r\n", "\n")`, and callers write back with
# newline="\n". So nsm-ratify rewrites the WHOLE file LF-only. This is precisely the
# defect BR-W3 removed from nsm/_rename.py ("a rename changing line endings it was never
# asked to touch"); the fix landed on the rename path and not on its sibling write paths.

def test_header_rewrite_preserves_the_files_existing_line_endings():
    from nsm._node_write import rewrite_header

    raw = (
        "```json\r\n"
        '{\r\n  "id": "scene.x",\r\n  "type": "scene"\r\n}\r\n'
        "```\r\n"
        "\r\n"
        "# Scene: X\r\n"
        "\r\n"
        "Prose the author wrote with CRLF endings.\r\n"
    )
    out = rewrite_header(raw, {"id": "scene.x", "type": "scene", "status": "active"})

    assert "\r\n" in out, (
        "rewriting a node header flattened a CRLF file to LF across its entire body. "
        "nsm-ratify records a one-line approval fact; it must not rewrite every line of "
        "the file, which turns a signature into a whole-file diff (BR-W3)."
    )


# ─── BUG-07 ──────────────────────────────────────────────────────────────────
# tools/serialize.py:103 normalises only the LOOKUP key
# (`outcomes.get(_norm(outcome))`) while nsm/_pass3_graph.py:154 normalises BOTH sides
# (`_norm(o) not in {_norm(k) for k in outcomes}`). An object whose outcome keys are
# kebab-case therefore validates clean and serializes as `resolved: null`.

def test_serializer_resolves_object_outcomes_the_validator_accepts():
    from nsm._node_io import NodeFile
    from tools.serialize import _resolve_preconditions

    obj = NodeFile(path=Path("object.checkout.md"), node_id="object.checkout",
                   node_type="object", filename="object.checkout.md",
                   header={"id": "object.checkout", "type": "object",
                           "outcomes": {"payment-taken": "the payment succeeded"}})
    scene_header = {
        "id": "scene.pay", "type": "scene",
        "preconditions": [{"source": "object.checkout", "outcome": "payment-taken"}],
    }

    resolved = _resolve_preconditions(scene_header, {"object.checkout": obj})[0]

    assert resolved["resolved"] is not None, (
        "the serializer reports this precondition unresolved, but Pass 3 accepts it: "
        "_pass3_graph normalises hyphens on both sides of the comparison, the serializer "
        "normalises only the key it looks up. Every kebab-case object outcome silently "
        "loses its resolved description in the export and the Continuity setup chain."
    )


# ─── BUG-08 ──────────────────────────────────────────────────────────────────
# The same asymmetry on the scene branch, worse: tools/serialize.py:99 compares
# `wc.get("id") == outcome` with NO normalisation at all, while _pass3_graph.py:139
# normalises both sides. A precondition the validator accepts serializes unresolved.

def test_serializer_resolves_scene_outcomes_the_validator_accepts():
    from nsm._node_io import NodeFile
    from nsm._pass1 import run_pass1
    from tools.serialize import _resolve_preconditions

    src = NodeFile(path=Path("scene.build.md"), node_id="scene.build",
                   node_type="scene", filename="scene.build.md",
                   header={"id": "scene.build", "type": "scene",
                           "world_change": [{"id": "house-built",
                                             "description": "the house stands"}]})
    scene_header = {
        "id": "scene.inspect", "type": "scene",
        "preconditions": [{"source": "scene.build", "outcome": "house_built"}],
    }

    resolved = _resolve_preconditions(scene_header, {"scene.build": src})[0]

    assert resolved["resolved"] is not None, (
        "Pass 3 treats `house_built` and `house-built` as the same outcome (it "
        "normalises both sides); the serializer compares them raw and reports the "
        "precondition unresolved. The validator and the export disagree about whether "
        "this scene's setup chain exists."
    )


# ─── BUG-09 ──────────────────────────────────────────────────────────────────
# tools/continuity_manifest.py:140 rejects a duplicate test_id in tests[] because "the
# join silently produces the wrong answer rather than failing". _check_results applies no
# such guard, and continuity_check.py:132 builds `{r["test_id"]: r["outcome"]}` — so when
# a manifest reports the same test twice, the LAST entry silently wins and a `fail`
# followed by a `pass` is recorded as a pass.

def test_duplicate_result_entries_are_rejected_like_duplicate_tests():
    from tools.continuity_manifest import ManifestError, parse_manifest

    manifest = {
        "manifest_version": "1.0",
        "provenance": {"extractor": "x", "method": "runner-collection",
                       "collected_at": "2026-07-21T00:00:00Z"},
        "tests": [{"test_id": "t1", "scene": "scene.x", "asserts": ["scene.x/o1"]}],
        "results": [{"test_id": "t1", "outcome": "fail"},
                    {"test_id": "t1", "outcome": "pass"}],
    }

    with pytest.raises(ManifestError):
        parse_manifest(manifest)


# ─── BUG-10 ──────────────────────────────────────────────────────────────────
# tools/nsm_context.py:72-77 defers a UniverseRootError into `UNIVERSES_ERROR` so the
# failure can be reported as one line "not as an import-time traceback". `UNIVERSES_ERROR`
# is then never read anywhere in the module, and main() does `UNIVERSES / args.universe`
# on None — producing the traceback the comment says it exists to prevent, with exit 1
# instead of the exit 2 that means "the engine is misconfigured".

def test_nsm_context_reports_a_broken_universes_root_as_one_line(tmp_path):
    (tmp_path / ".story-complete.toml").write_text(
        'universes_root = "does-not-exist"\n', encoding="utf-8")

    proc = _run([str(_ROOT / "tools" / "nsm_context.py"), "export", "--universe", "foo"],
                cwd=tmp_path)

    assert "Traceback" not in proc.stderr, (
        "nsm-context raised an import-deferred error as a traceback:\n" + proc.stderr)
    assert proc.returncode == 2, (
        f"expected exit 2 (engine misconfigured, as nsm-validate returns), got "
        f"{proc.returncode}. A caller cannot tell 'the engine cannot answer' from "
        f"'your repo has a problem'."
    )


# ─── BUG-11 ──────────────────────────────────────────────────────────────────
# tools/serialize.py:60 calls `resolve_universes_dir()` at module import with no guard,
# so a repo with a broken .story-complete.toml cannot run the serializer at all — not
# even `--help`, and not even with `--path`, which is documented to bypass root
# resolution entirely. tools/continuity_plan.py has the same failure in main().

def test_serialize_help_works_in_a_repo_with_a_broken_universes_root(tmp_path):
    (tmp_path / ".story-complete.toml").write_text(
        'universes_root = "does-not-exist"\n', encoding="utf-8")

    proc = _run([str(_ROOT / "tools" / "serialize.py"), "--help"], cwd=tmp_path)

    assert "Traceback" not in proc.stderr, (
        "serialize.py resolves the universe root at import time, so a broken config "
        "crashes it before argparse runs. --path is documented to override root "
        "resolution but cannot, because the import already failed:\n" + proc.stderr
    )


# ─── BUG-12 ──────────────────────────────────────────────────────────────────
# nsm/check_rule_coverage.py:67-75 — `_find_project_root` computes `parent =
# current.parent` and never assigns it back to `current`, so the loop tests the same
# directory ten times and falls through to `Path.cwd()`. The standalone entry point
# therefore only finds the catalogue when the caller happens to be standing in the repo
# root, and silently reports "catalog not found" anywhere else.

def test_find_project_root_walks_up_to_the_repo_root(tmp_path, monkeypatch):
    from nsm.check_rule_coverage import _find_project_root

    monkeypatch.chdir(tmp_path)  # cwd is NOT the repo
    found = _find_project_root(_ROOT / "nsm" / "check_rule_coverage.py")

    assert found == _ROOT, (
        f"_find_project_root returned {found} instead of {_ROOT}. It never reassigns "
        "`current`, so it never walks up — it just returns the current working "
        "directory, and `python nsm/check_rule_coverage.py` silently depends on cwd."
    )


# ─── BUG-13 ──────────────────────────────────────────────────────────────────
# nsm/check_rule_coverage.py:190-200 — a fixture with no `business_rule` key falls into a
# regex fallback. If the file mentions any BR ID anywhere (a comment, a `reason:` string)
# the fallback finds it, looks for a line starting with `business_rule:`, finds none, and
# adds the fixture to NEITHER `coverage` NOR `missing`. The fixture silently escapes the
# gate that exists to ensure every fixture declares what it covers.

def test_fixture_mentioning_a_br_id_without_declaring_one_is_reported_missing(tmp_path):
    from nsm.check_rule_coverage import collect_fixture_coverage

    fixture = tmp_path / "test.some-fixture"
    fixture.mkdir()
    (fixture / "expected.yaml").write_text(
        "# this fixture is about BR-S1 but never declares it\n"
        "pass_1_result: pass\n"
        "pass_2_result: pass\n"
        "pass_3_result: pass\n",
        encoding="utf-8",
    )

    coverage, missing = collect_fixture_coverage(tmp_path)

    assert "test.some-fixture" in missing, (
        "a fixture that declares no `business_rule` was neither counted as covering a "
        f"rule (coverage={coverage}) nor reported as missing the field (missing={missing}). "
        "Merely mentioning a BR ID in a comment is enough to slip past the check."
    )


# ─── BUG-14 ──────────────────────────────────────────────────────────────────
# nsm/_canonical.py:95 — `re.sub(r"\n+$", "\n", body)` collapses one-or-more trailing
# newlines to one, but a body with ZERO trailing newlines has nothing to match, so it
# stays unterminated and hashes differently. The docstring promises "trailing newlines
# collapsed to exactly one". Adding a final newline — what every end-of-file-fixer hook
# and most editors do on save — silently invalidates a ratification signature (BR-S19).

@pytest.mark.parametrize("suffix", ["", "\n", "\n\n", "\n\n\n", "\r\n"])
def test_trailing_newlines_do_not_change_a_content_hash(suffix):
    """Zero, one and many must all be the same hash — the rule as stated.

    One and two were already equal; zero was not, so a file that gained a final
    newline reported BR-S19 stale on a change that altered no content.
    """
    from nsm._canonical import content_hash

    body = ('```json\n{"id": "scene.x", "type": "scene"}\n```\n\n'
            "# Scene: X\n\nProse with no final newline.")

    assert content_hash(body + suffix) == content_hash(body + "\n"), (
        f"trailing {suffix!r} changed the content hash, so every `ratified` signature "
        "on that file reports stale. Trailing newlines normalise to exactly one."
    )


def test_the_body_content_still_decides_the_hash():
    """The fix must not make the hash indifferent to real edits."""
    from nsm._canonical import content_hash

    base = '```json\n{"id": "scene.x", "type": "scene"}\n```\n\n# Scene: X\n\nProse.\n'
    edited = base.replace("Prose.", "Different prose.")
    assert content_hash(base) != content_hash(edited)


# ─── BUG-15 ──────────────────────────────────────────────────────────────────
# tools/nsm_context.py:416-421 interpolates world_change descriptions straight into a
# markdown table. `_oneline()` escapes pipes and is used only by the authoring guide, not
# by the export. A description containing `|` splits the row into extra cells, corrupting
# the table that an authoring agent reads as its map of satisfiable world state.

@pytest.mark.parametrize("description", [
    "accepts a|b as alternatives",     # a pipe splits the row into an extra cell
    "line one\nline two",              # a newline ends the row mid-table
    "both a|b\nand a newline",
])
def test_world_state_table_survives_an_awkward_description(description):
    from nsm._node_io import NodeFile
    import tools.nsm_context as ctx

    scene = NodeFile(path=Path("scene.x.md"), node_id="scene.x", node_type="scene",
                     filename="scene.x.md",
                     header={"id": "scene.x", "type": "scene", "world_change": [
                         {"id": "parsed", "description": description}]},
                     prose="")
    nodes = {"scene.x": scene}
    md = ctx._render_markdown("u", nodes, {}, ctx._world_state_map(nodes),
                              ctx._graph_gaps(nodes))

    row = next(line for line in md.splitlines() if "`scene.x`" in line and "parsed" in line)
    # Cell delimiters only: an escaped `\|` is content, not a column boundary.
    delimiters = len(re.findall(r"(?<!\\)\|", row))
    assert delimiters == 5, (
        f"the row has {delimiters} cell delimiters instead of 5, so the table is "
        f"ragged:\n  {row}\n"
        "Descriptions are interpolated straight into the row; _oneline() escapes pipes "
        "and collapses newlines but was used only by the authoring guide."
    )


# ─── BUG-16 ──────────────────────────────────────────────────────────────────
# tools/continuity_manifest.py:243 — `collection_only` is `"results" not in manifest`, a
# key-presence test rather than a content test. A manifest carrying `"results": []`
# reports collection_only=False, so the report claims it answered "pass/fail"; but
# continuity_check.py:188 finds nothing to judge, so BR-CT8 never fires for any scene. An
# unrun suite reads as a clean one — the failure the surrounding comment names.

def test_a_manifest_with_no_results_does_not_claim_to_answer_pass_fail():
    from tools.continuity_manifest import parse_manifest

    parsed = parse_manifest({
        "manifest_version": "1.0",
        "provenance": {"extractor": "x", "method": "runner-collection",
                       "collected_at": "2026-07-21T00:00:00Z"},
        "tests": [{"test_id": "t1", "scene": "scene.x", "asserts": ["scene.x/o1"]}],
        "results": [],
    })

    assert parsed["collection_only"] is True, (
        "a manifest with an empty results[] is reported as having answered pass/fail. "
        "No test outcome exists, so BR-CT8 cannot fire for any scene, and the run "
        "presents as clean rather than as coverage-only."
    )


# ─── BUG-17 ──────────────────────────────────────────────────────────────────
# tools/backfill_outcome_ids.py:123-128 — `_restamp_ids` builds the search needle from
# the entry's EXISTING id. An entry with no `id` yields the needle `"id": null`, which is
# not in the file, so the count check refuses the whole scene. The tool whose stated job
# is "stamp stable outcome IDs into scenes" errors out on the one input that most needs
# stamping: an outcome that has no ID yet.

def test_backfill_stamps_outcome_entries_that_have_no_id_yet(tmp_path):
    from tools.backfill_outcome_ids import backfill_scene

    path = tmp_path / "scene.checkout.md"
    path.write_text(
        "```json\n"
        '{\n  "id": "scene.checkout",\n  "type": "scene",\n'
        '  "expected_outcomes": [\n    {"outcome": "the cart totals correctly"}\n  ],\n'
        '  "connections": {}\n}\n'
        "```\n\n# Scene\n",
        encoding="utf-8",
    )

    result = backfill_scene(path, dry_run=False)

    assert not result.startswith("error:"), (
        f"backfill returned {result!r} for an outcome entry carrying no id. Stamping "
        "missing IDs is the tool's purpose; it only succeeds on entries that already "
        "have one."
    )
