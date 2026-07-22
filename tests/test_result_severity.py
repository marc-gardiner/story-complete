"""Unit tests for severity → result aggregation (BR-G14).

An advisory names an opportunity, not a defect. It must not colour the result, and
it must not be dropped to achieve that — both halves are the rule, so both are
tested here.
"""
from nsm._node_io import Issue
from nsm.validate import _result_from_issues


def _issue(severity, node_id="scene.a", pass_num=3, field="f"):
    return Issue(node_id=node_id, pass_num=pass_num, field=field,
                 severity=severity, reason="test")


def test_no_issues_is_pass():
    assert _result_from_issues([]) == "pass"


def test_block_is_fail():
    assert _result_from_issues([_issue("block")]) == "fail"


def test_warn_is_warn():
    assert _result_from_issues([_issue("warn")]) == "warn"


def test_inform_alone_is_pass():
    """The rule. Before BR-G14 this returned 'warn'."""
    assert _result_from_issues([_issue("inform")]) == "pass"


def test_many_informs_still_pass():
    assert _result_from_issues([_issue("inform") for _ in range(10)]) == "pass"


def test_inform_does_not_mask_warn():
    assert _result_from_issues([_issue("inform"), _issue("warn")]) == "warn"


def test_inform_does_not_mask_block():
    assert _result_from_issues([_issue("inform"), _issue("block")]) == "fail"


def test_block_outranks_warn():
    assert _result_from_issues([_issue("warn"), _issue("block")]) == "fail"


def test_skip_short_circuits():
    assert _result_from_issues([_issue("block")], skip=True) == "skip"


class TestBucketing:
    """validate_universe reports informs separately rather than discarding them.

    A green result obtained by dropping the advisory would satisfy every test above
    and would be the wrong fix: the information is worth keeping, it just must not
    claim something needs doing.
    """

    def _run(self):
        from pathlib import Path
        from nsm.validate import validate_universe
        from nsm._node_io import load_nodes
        fixture = (Path(__file__).resolve().parent.parent
                   / "nsm" / "test" / "test.inform-only-is-pass")
        return validate_universe(load_nodes(fixture))

    def test_inform_only_universe_passes(self):
        assert self._run()["pass_3_result"] == "pass"

    def test_inform_is_still_emitted(self):
        informs = self._run()["informs"]
        assert len(informs) == 1
        assert informs[0].severity == "inform"
        assert informs[0].field == "universe_role"

    def test_informs_are_not_in_the_warnings_bucket(self):
        result = self._run()
        assert result["warnings"] == []
        assert result["failures"] == []

    def test_informs_remain_in_all_issues(self):
        """all_issues is what the CLI prints — the [INFO] line must survive."""
        assert any(i.severity == "inform" for i in self._run()["all_issues"])


# ─── BR-G21 — a scoping request the engine cannot honour is refused ──────────
# `if perspective and scoped_overlay:` validated the whole universe and said nothing
# when the universe did not declare scoped_overlay. Both halves of the fix are here
# because they serve different callers: the JSON field for an embedder calling
# validate_universe() directly, the exit code for the CLI (BUG-22).

import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent


def _universe(tmp_path: Path, scoped_overlay: bool) -> Path:
    udir = tmp_path / "universes" / "demo"
    (udir / "characters").mkdir(parents=True)
    header = {"id": "universe.demo", "type": "universe", "version": "1.0",
              "status": "active", "owned_by": "test", "genre": "product-spec",
              "universe_role": "standard"}
    if scoped_overlay:
        header["scoped_overlay"] = True
    (udir / "universe.demo.md").write_text(
        "```json\n" + json.dumps(header, indent=2) + "\n```\n\n# Universe\n",
        encoding="utf-8")
    (udir / "characters" / "character.a.md").write_text(
        '```json\n{"id": "character.a", "type": "character", "version": "1.0",\n'
        ' "status": "active", "owned_by": "test", "tags": ["keep"]}\n```\n\n# A\n',
        encoding="utf-8")
    (udir / "characters" / "character.b.md").write_text(
        '```json\n{"id": "character.b", "type": "character", "version": "1.0",\n'
        ' "status": "active", "owned_by": "test", "tags": ["drop"]}\n```\n\n# B\n',
        encoding="utf-8")
    return udir


def test_the_result_records_that_scoping_was_applied(tmp_path):
    from nsm._node_io import load_nodes
    from nsm.validate import validate_universe

    nodes = load_nodes(_universe(tmp_path, scoped_overlay=True))
    result = validate_universe(nodes, perspective="keep")
    assert result["perspective_applied"] is True


def test_the_result_records_that_scoping_was_not_applied(tmp_path):
    """The half a machine consumer needs: without this the two runs are
    indistinguishable in the JSON."""
    from nsm._node_io import load_nodes
    from nsm.validate import validate_universe

    nodes = load_nodes(_universe(tmp_path, scoped_overlay=False))
    result = validate_universe(nodes, perspective="keep")
    assert result["perspective_applied"] is False


def test_an_unscoped_run_records_nothing_either_way(tmp_path):
    """No perspective requested is not the same as one requested and dropped."""
    from nsm._node_io import load_nodes
    from nsm.validate import validate_universe

    nodes = load_nodes(_universe(tmp_path, scoped_overlay=False))
    assert validate_universe(nodes)["perspective_applied"] is None


@pytest.mark.parametrize("fmt", ["text", "json"])
def test_the_cli_refuses_a_perspective_it_cannot_honour(tmp_path, fmt):
    udir = _universe(tmp_path, scoped_overlay=False)
    proc = subprocess.run(
        [sys.executable, str(_ROOT / "nsm" / "validate.py"), "--path", str(udir),
         "--perspective", "keep", "--format", fmt],
        capture_output=True, text=True)

    assert proc.returncode == 1, (
        f"the CLI validated the whole universe under a --perspective it could not "
        f"apply, and exited {proc.returncode}. stdout:\n{proc.stdout}"
    )
    assert "scoped_overlay" in proc.stderr, (
        f"the error must name what the universe is missing:\n{proc.stderr}"
    )
    assert proc.stderr.lstrip().startswith("Error:"), (
        f"this was a Warning on stderr — easy to miss in CI, and the run carried on "
        f"validating a scope nobody asked for:\n{proc.stderr}"
    )
    assert "--- Pass 1" not in proc.stdout, (
        "the run must not proceed to validate the unscoped universe"
    )


def test_the_cli_still_accepts_a_perspective_it_can_honour(tmp_path):
    udir = _universe(tmp_path, scoped_overlay=True)
    proc = subprocess.run(
        [sys.executable, str(_ROOT / "nsm" / "validate.py"), "--path", str(udir),
         "--perspective", "keep", "--format", "json"],
        capture_output=True, text=True)

    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["universes"][0]["perspective_applied"] is True
