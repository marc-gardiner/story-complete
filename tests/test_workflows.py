"""The merge-gate action and the release workflow (BUG-D12, D13, D14).

Neither runs in this repo's CI, so the properties that make them safe are pinned as text
here: a release asset is never overwritten, no action input is expanded into a shell
script, and the action does not ask setup-python for a cache a spec repo cannot key.
"""
import re
from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parent.parent


def _action() -> dict:
    return yaml.safe_load((_ROOT / "action.yml").read_text(encoding="utf-8"))


def test_the_release_workflow_never_overwrites_a_published_wheel():
    text = (_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    code = "\n".join(l for l in text.splitlines() if not l.strip().startswith("#"))
    assert "--clobber" not in code, (
        "`gh release upload --clobber` replaces the wheel every pinned spec repo installs; "
        "a re-run against a moved tag would ship different logic under the same version "
        "(BUG-D12)")


def test_no_action_input_is_expanded_inside_a_shell_script():
    offenders = [
        step.get("name", step.get("uses", "?"))
        for step in _action()["runs"]["steps"]
        if re.search(r"\$\{\{\s*inputs\.", step.get("run", "") or "")
    ]
    assert offenders == [], (
        f"steps {offenders} paste `${{{{ inputs.* }}}}` into a run script; GitHub expands "
        "it before bash runs, so an input can inject code. Pass it through `env:` "
        "(BUG-D14)")


def test_the_action_does_not_ask_for_a_pip_cache_a_spec_repo_cannot_key():
    for step in _action()["runs"]["steps"]:
        if str(step.get("uses", "")).startswith("actions/setup-python"):
            with_ = step.get("with") or {}
            assert "cache" not in with_ or "cache-dependency-path" in with_, (
                "setup-python's pip cache keys on a dependency file in the checked-out "
                "repo; a spec repo has none, so the step fails (BUG-D13)")
