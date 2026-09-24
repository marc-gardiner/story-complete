"""Graph-mediated rename — nsm/_rename.py (BR-W1).

The operation's whole claim is that it leaves no dangling reference. These tests are
mostly about the ways that claim could quietly be false: a reference in a field the
edge model does not carry, a partial write, a signature renewed on the author's behalf.
"""
import json
import shutil
from pathlib import Path

import pytest

from nsm._node_io import load_nodes
from nsm._pass1 import run_pass1
from nsm._pass2 import run_pass2
from nsm._rename import (
    RenameError,
    plan_rename,
    rename_node,
    verify_rename,
    _replace_in,
)

# Rules this module is the covering evidence for (nsm/check_rule_coverage.py).
BUSINESS_RULES = ["BR-W1", "BR-W2", "BR-W3", "BR-W4"]

_ROOT = Path(__file__).resolve().parent.parent


def _node(nid, ntype, extra=None, prose="Body.\n"):
    header = {"id": nid, "type": ntype, "version": "1.0", "status": "active",
              "owned_by": "test"}
    if extra:
        header.update(extra)
    return "```json\n" + json.dumps(header, indent=2) + "\n```\n\n" + prose


@pytest.fixture
def universe(tmp_path):
    """A small universe exercising both edge and non-edge reference forms."""
    u = tmp_path / "demo"
    for sub in ("characters", "locations", "objects", "scenes", "stories", "rules"):
        (u / sub).mkdir(parents=True)
    (u / "characters/character.hero.md").write_text(
        _node("character.hero", "character"), encoding="utf-8")
    (u / "locations/location.hall.md").write_text(
        _node("location.hall", "location"), encoding="utf-8")
    (u / "objects/object.widget.md").write_text(
        _node("object.widget", "object"), encoding="utf-8")
    (u / "objects/object.helper.md").write_text(
        # header-level depends_on: a reference the edge model does NOT carry
        _node("object.helper", "object", {"depends_on": ["object.widget"]}),
        encoding="utf-8")
    (u / "rules/rule.speed.md").write_text(
        # applies_to: also not an edge
        _node("rule.speed", "rule", {"category": "performance",
                                     "assertion": "fast",
                                     "review_frequency": "monthly",
                                     "applies_to": ["object.widget"]}),
        encoding="utf-8")
    (u / "scenes/scene.one.md").write_text(
        _node("scene.one", "scene",
              {"primary_character": "character.hero", "location": "location.hall",
               "object": "object.widget",
               "world_change": [{"id": "done", "description": "d"}]}),
        encoding="utf-8")
    (u / "scenes/scene.two.md").write_text(
        _node("scene.two", "scene",
              {"primary_character": "character.hero", "location": "location.hall",
               "object": "object.widget",
               "preconditions": [{"source": "scene.one", "outcome": "done"}],
               "connections": {"follows_from": ["scene.one"]}},
              prose="Mentions scene.one in prose.\n"),
        encoding="utf-8")
    (u / "stories/story.main.md").write_text(
        _node("story.main", "story",
              {"character": "character.hero", "scenes": ["scene.one", "scene.two"],
               "world_effects": ["x"]}),
        encoding="utf-8")
    return u


# ── the claim: no dangling reference survives ────────────────────────────────

def test_rename_updates_every_reference_and_verifies(universe):
    plan = rename_node(universe, "scene.one", "scene.opening")
    assert verify_rename(universe, "scene.one", "scene.opening") == []
    nodes = load_nodes(universe)
    assert "scene.opening" in nodes and "scene.one" not in nodes
    assert (universe / "scenes/scene.opening.md").exists()
    assert not (universe / "scenes/scene.one.md").exists()
    # story.scenes[], the typed precondition source, and follows_from
    assert nodes["story.main"].header["scenes"] == ["scene.opening", "scene.two"]
    assert nodes["scene.two"].header["preconditions"][0]["source"] == "scene.opening"
    assert nodes["scene.two"].header["connections"]["follows_from"] == ["scene.opening"]
    assert plan.reference_count == 3


def test_rename_updates_references_the_edge_model_does_not_carry(universe):
    """The reason this walks headers rather than edges.

    `rule.applies_to` and header-level `depends_on` hold node IDs and produce no edge.
    An edge-driven rename would leave both dangling — the failure being automated away,
    reintroduced by the automation.
    """
    from nsm._graph import UniverseGraph
    nodes = load_nodes(universe)
    g = UniverseGraph.build(nodes)
    pairs = {(e["source"], e["target"]) for e in g.edges}
    assert ("rule.speed", "object.widget") not in pairs
    assert ("object.helper", "object.widget") not in pairs

    rename_node(universe, "object.widget", "object.gadget")
    nodes = load_nodes(universe)
    assert nodes["rule.speed"].header["applies_to"] == ["object.gadget"]
    assert nodes["object.helper"].header["depends_on"] == ["object.gadget"]
    assert verify_rename(universe, "object.widget", "object.gadget") == []


def test_renamed_universe_still_passes_reference_resolution(universe):
    """The end-to-end claim: Pass 2 finds nothing after a rename."""
    rename_node(universe, "character.hero", "character.protagonist")
    nodes = load_nodes(universe)
    issues = run_pass2(nodes, run_pass1(nodes))
    blocks = [i for i in issues if i.severity == "block"]
    assert blocks == [], [i.reason for i in blocks]


# ── refusals: every failure happens before anything is written ───────────────

@pytest.mark.parametrize("old,new,fragment", [
    ("scene.missing", "scene.x", "no node with id"),
    ("scene.one", "scene.two", "already exists"),
    ("scene.one", "object.one", "does not start with"),
    ("scene.one", "scene.Not_Kebab", "kebab-case"),
    ("scene.one", "scene.", "no name after"),
    ("scene.one", "scene.one", "same id"),
])
def test_invalid_renames_are_refused(universe, old, new, fragment):
    before = {p: p.read_bytes() for p in universe.rglob("*.md")}
    with pytest.raises(RenameError) as exc:
        rename_node(universe, old, new)
    assert fragment in str(exc.value)
    assert {p: p.read_bytes() for p in universe.rglob("*.md")} == before, \
        "a refused rename must leave every file untouched"


def test_rename_may_not_change_a_nodes_type(universe):
    """`scene.one` -> `object.one` would make the file name and id disagree."""
    with pytest.raises(RenameError, match="may not change a node's type"):
        rename_node(universe, "scene.one", "object.one")


# ── what it deliberately will not do ─────────────────────────────────────────

def test_prose_mentions_are_reported_not_rewritten(universe):
    plan = rename_node(universe, "scene.one", "scene.opening")
    assert plan.prose_mentions.get("scene.two") == 1
    body = (universe / "scenes/scene.two.md").read_text(encoding="utf-8")
    assert "Mentions scene.one in prose." in body, \
        "prose must be left alone — blind replacement through free text corrupts it"


def test_ratified_signatures_are_reported_not_renewed(universe, monkeypatch):
    """Renaming changes content, so signatures break. Re-signing would forge approval."""
    from nsm._canonical import content_hash
    path = universe / "stories/story.main.md"
    raw = path.read_text(encoding="utf-8")
    header = json.loads(raw.split("```json\n")[1].split("\n```")[0])
    header["ratified"] = {"by": "someone", "on": "2026-07-21", "sha": content_hash(raw)}
    from nsm._node_write import rewrite_header
    path.write_text(rewrite_header(raw, header), encoding="utf-8")

    plan = rename_node(universe, "scene.one", "scene.opening")
    assert "story.main" in plan.invalidated_signatures

    nodes = load_nodes(universe)
    signed = nodes["story.main"].header["ratified"]
    assert signed["by"] == "someone", "the rename must not re-sign on the author's behalf"
    # Ratification is disabled (2026-09-24), so nothing blocks on the broken signature
    # today. BR-W2's guarantee is that the rename leaves it broken rather than renewed,
    # which is what makes it block the moment the check is switched back on.
    import nsm._pass1 as pass1
    monkeypatch.setattr(pass1, "RATIFICATION_ENABLED", True)
    blocks = [i for i in run_pass1(nodes)
              if i.severity == "block" and i.node_id == "story.main"]
    assert blocks, "a broken signature must block at Pass 1 when BR-S19 is enabled"


def test_dry_run_writes_nothing(universe):
    before = {p: p.read_bytes() for p in universe.rglob("*.md")}
    plan = rename_node(universe, "scene.one", "scene.opening", dry_run=True)
    assert plan.reference_count == 3
    assert {p: p.read_bytes() for p in universe.rglob("*.md")} == before


# ── the structural walk itself ───────────────────────────────────────────────

def test_replace_walks_to_any_depth():
    value = {"a": ["x", {"b": ["x", "y"]}], "c": {"d": {"e": "x"}}, "f": "xx"}
    out, n = _replace_in(value, "x", "z")
    assert n == 3
    assert out == {"a": ["z", {"b": ["z", "y"]}], "c": {"d": {"e": "z"}}, "f": "xx"}


def test_replace_matches_whole_strings_only():
    """`scene.one` must not match inside `scene.one-more` — a rename is not a substring edit."""
    out, n = _replace_in({"a": "scene.one-more", "b": "scene.one"}, "scene.one", "scene.x")
    assert n == 1 and out == {"a": "scene.one-more", "b": "scene.x"}


def test_replace_leaves_dict_keys_alone():
    out, n = _replace_in({"scene.one": "scene.one"}, "scene.one", "scene.x")
    assert out == {"scene.one": "scene.x"} and n == 1


def test_partial_write_is_rolled_back(universe, monkeypatch):
    """A half-applied rename is worse than a refused one."""
    nodes = load_nodes(universe)
    plan = plan_rename(nodes, "scene.one", "scene.opening")
    before = {p: p.read_bytes() for p in universe.rglob("*.md")}

    # Patch the module's own writer rather than Path.write_text: the IO goes through
    # _write so line endings are never translated, and a test reaching past it would
    # pass while testing nothing.
    import nsm._rename as rename_mod
    real_write = rename_mod._write
    calls = {"n": 0}

    def flaky(path, text):
        calls["n"] += 1
        if calls["n"] > 1:
            raise OSError("disk full")
        return real_write(path, text)

    monkeypatch.setattr(rename_mod, "_write", flaky)
    from nsm._rename import apply_rename
    with pytest.raises(RenameError, match="rolled back"):
        apply_rename(plan)
    monkeypatch.undo()

    after = {p: p.read_bytes() for p in universe.rglob("*.md")}
    assert after == before, "rollback must restore every file it had written"


# ── the diff has to stay reviewable ──────────────────────────────────────────

def test_rename_does_not_reformat_the_header(universe):
    """A rename must change the references and nothing else.

    The first implementation re-serialized the header with json.dumps(indent=2), which
    expanded compact inline arrays. Renaming one object in career-compass rewrote 15
    files, almost entirely formatting churn. A spec change being a reviewable diff is
    why the files are the durable form at all, so a rename that reformats them spends
    the product's main advantage to save the tool some work.
    """
    path = universe / "objects/object.helper.md"
    path.write_text(
        '```json\n{\n  "id": "object.helper",\n  "type": "object",\n'
        '  "version": "1.0",\n  "status": "active",\n  "owned_by": "test",\n'
        '  "depends_on": ["object.widget"]\n}\n```\n\nBody.\n', encoding="utf-8")
    before = path.read_text(encoding="utf-8").splitlines()

    rename_node(universe, "object.widget", "object.gadget")
    after = path.read_text(encoding="utf-8").splitlines()

    assert len(before) == len(after), "the rename reflowed the header"
    differing = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
    assert len(differing) == 1, f"expected 1 changed line, got {len(differing)}"
    assert '"depends_on": ["object.gadget"]' in after[differing[0]]


def test_rename_round_trips_byte_for_byte(universe):
    """Rename and rename back leaves the universe exactly as it was."""
    before = {p.name: p.read_bytes() for p in universe.rglob("*.md")}
    rename_node(universe, "scene.one", "scene.opening")
    rename_node(universe, "scene.opening", "scene.one")
    assert {p.name: p.read_bytes() for p in universe.rglob("*.md")} == before


@pytest.mark.parametrize("eol", ["\n", "\r\n"], ids=["lf", "crlf"])
def test_line_endings_are_never_translated(universe, eol):
    """Whatever the file had, it keeps — on every platform, in both directions.

    The original test checked CRLF only, and passed on Windows for the wrong reason.
    `read_text()` opens in universal-newline mode, so CRLF became LF *in memory* before
    any write happened; `write_text()` then translated LF back to os.linesep. On Windows
    the two cancelled; on Linux CI only the first happened and CRLF files were flattened.

    The same pair silently rewrote **LF files as CRLF** on Windows — a rename changing
    line endings it was never asked to touch (BR-W3) — and no test was watching that
    direction. Parametrising both is what makes the platform accident visible.
    """
    path = universe / "objects/object.helper.md"
    body = path.read_bytes().decode("utf-8").replace("\r\n", "\n").replace("\n", eol)
    path.write_bytes(body.encode("utf-8"))
    before = path.read_bytes()

    rename_node(universe, "object.widget", "object.gadget")

    after = path.read_bytes()
    assert b"object.gadget" in after, "the rename did not happen"
    assert after.count(b"\r\n") == before.count(b"\r\n"), "CRLF count changed"
    assert after.count(b"\n") == before.count(b"\n"), "newline count changed"


def test_an_id_embedded_in_a_longer_string_is_left_alone(universe):
    """`"scene.one"` must not match inside a description that merely mentions it."""
    from nsm._rename import _rewrite_raw
    raw = ('```json\n{"id": "x", "d": "produced by scene.one here", '
           '"src": "scene.one"}\n```\n\nBody\n')
    out, n = _rewrite_raw(raw, "scene.one", "scene.two")
    assert n == 1
    assert '"produced by scene.one here"' in out and '"src": "scene.two"' in out


# ── derived identifiers ──────────────────────────────────────────────────────

def test_outcome_ids_are_repointed(universe):
    """Outcome ids are `{scene-id}/o{n}` (BR-S20) — a derived identifier, not a reference.

    Whole-string replacement alone left every outcome id on a renamed scene carrying the
    old prefix, and Pass 1 blocks on exactly that. It was invisible until a real scene
    was renamed: a derived identifier looks like ordinary data until the rule that
    derives it fires.
    """
    path = universe / "scenes/scene.one.md"
    header = json.loads(path.read_text(encoding="utf-8").split("```json\n")[1].split("\n```")[0])
    header["expected_outcomes"] = [
        {"id": "scene.one/o1", "outcome": "**First.**"},
        {"id": "scene.one/o2", "outcome": "**Second.**"},
    ]
    from nsm._node_write import rewrite_header
    path.write_text(rewrite_header(path.read_text(encoding="utf-8"), header), encoding="utf-8")

    rename_node(universe, "scene.one", "scene.opening")
    nodes = load_nodes(universe)
    ids = [o["id"] for o in nodes["scene.opening"].header["expected_outcomes"]]
    assert ids == ["scene.opening/o1", "scene.opening/o2"]

    blocks = [i for i in run_pass1(nodes) if i.severity == "block"]
    assert blocks == [], [i.reason for i in blocks]


def test_a_suffix_does_not_make_a_prefix_match(universe):
    """`scene.one/o1` re-points; `scene.one-more` and `scene.one-more/o1` must not."""
    from nsm._rename import _rewrite_raw
    raw = ('```json\n{"a": "scene.one", "b": "scene.one/o1", '
           '"c": "scene.one-more", "d": "scene.one-more/o1"}\n```\n\nBody\n')
    out, n = _rewrite_raw(raw, "scene.one", "scene.x")
    assert n == 2
    assert '"a": "scene.x"' in out and '"b": "scene.x/o1"' in out
    assert '"c": "scene.one-more"' in out and '"d": "scene.one-more/o1"' in out
    struct, sn = _replace_in(
        {"a": "scene.one", "b": "scene.one/o1",
         "c": "scene.one-more", "d": "scene.one-more/o1"}, "scene.one", "scene.x")
    assert sn == n, "the textual edit and the structural walk must agree"
    assert struct == {"a": "scene.x", "b": "scene.x/o1",
                      "c": "scene.one-more", "d": "scene.one-more/o1"}


@pytest.mark.parametrize("name", ["three-pigs", "career-compass"])
def test_a_real_universe_still_validates_after_a_rename(tmp_path, name):
    """The end-to-end proof, on real content. A synthetic fixture missed the outcome-id
    bug because it had no expected_outcomes; real universes have everything."""
    src = _ROOT / "universes" / name
    if not src.is_dir():
        pytest.skip("reference universes not present")
    dst = tmp_path / name
    shutil.copytree(src, dst)
    target = next(iter(sorted(
        nid for nid, n in load_nodes(dst).items() if n.node_type == "scene")))
    rename_node(dst, target, target.replace("scene.", "scene.renamed-", 1))

    from nsm.validate import validate_universe
    result = validate_universe(load_nodes(dst))
    assert result["pass_1_result"] != "fail", result
    assert result["pass_2_result"] != "fail", result
