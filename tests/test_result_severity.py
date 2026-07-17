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
