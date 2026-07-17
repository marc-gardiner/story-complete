"""Packaging invariants — the engine must be installable into a repo that has no engine.

These do not build a wheel (too slow for the unit suite; CI does a real install).
They guard the three things that silently break an installed engine:

  1. universes/ resolution falling back to the working directory
  2. the console entry points named in pyproject.toml actually existing
  3. the spec-repo hook template drifting from the hook it was copied from
"""
import tomllib
from pathlib import Path

import pytest
import yaml

from nsm._common import resolve_universes_dir

_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def pyproject() -> dict:
    return tomllib.loads((_ROOT / "pyproject.toml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def action() -> dict:
    return yaml.safe_load((_ROOT / "action.yml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def template_workflow() -> dict:
    path = _ROOT / "templates" / "spec-repo" / ".github" / "workflows" / "validate.yml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


# ─── Universe resolution ──────────────────────────────────────────────────────

def test_universes_resolves_beside_engine_in_repo():
    """In a clone, universes/ sits beside the engine and wins regardless of cwd."""
    assert resolve_universes_dir() == _ROOT / "universes"


def test_universes_falls_back_to_cwd_when_engine_is_installed(monkeypatch, tmp_path):
    """Installed in site-packages there is no universes/ beside the engine — use cwd."""
    from nsm import _common

    fake_site_packages = tmp_path / "site-packages" / "nsm"
    fake_site_packages.mkdir(parents=True)
    monkeypatch.setattr(_common, "_NSM_DIR", fake_site_packages)

    spec_repo = tmp_path / "spec-repo"
    (spec_repo / "universes").mkdir(parents=True)
    monkeypatch.chdir(spec_repo)

    assert resolve_universes_dir() == spec_repo / "universes"


# ─── Entry points ─────────────────────────────────────────────────────────────

def test_console_scripts_resolve(pyproject):
    """Every `name = module:function` in [project.scripts] must actually import."""
    import importlib

    scripts = pyproject["project"]["scripts"]
    assert scripts, "no console scripts declared"

    for name, target in scripts.items():
        module_path, _, func_name = target.partition(":")
        module = importlib.import_module(module_path)
        assert callable(getattr(module, func_name, None)), (
            f"console script {name} points at {target}, which is not callable"
        )


def test_packages_have_init(pyproject):
    """setuptools needs __init__.py for each declared package."""
    for pkg in pyproject["tool"]["setuptools"]["packages"]:
        assert (_ROOT / pkg / "__init__.py").exists(), f"{pkg}/__init__.py missing"


def test_meta_files_ship_with_the_package(pyproject):
    """The validator reads its rules from the meta files at run time — an install
    without them is not a working validator."""
    patterns = pyproject["tool"]["setuptools"]["package-data"]["nsm"]
    assert "*.yaml" in patterns


def test_pass1_to_3_need_only_pyyaml(pyproject):
    """The local tier must install with no Docker, no service, no network.
    MCP server deps belong in an extra, not in the base dependency set."""
    assert pyproject["project"]["dependencies"] == ["pyyaml>=6.0"]
    assert "mcp" in pyproject["project"]["optional-dependencies"]


# ─── Hook template drift ──────────────────────────────────────────────────────

def test_spec_repo_hook_matches_the_engine_hook():
    """The spec-repo template hook is a copy. A copy that drifts is a copy that lies."""
    engine_hook = (_ROOT / ".claude" / "hooks" / "validate_node.py").read_text(encoding="utf-8")
    template_hook = (
        _ROOT / "templates" / "spec-repo" / ".claude" / "hooks" / "validate_node.py"
    ).read_text(encoding="utf-8")
    assert engine_hook == template_hook, (
        "templates/spec-repo/.claude/hooks/validate_node.py has drifted from "
        ".claude/hooks/validate_node.py — re-copy it."
    )


# ─── Merge gate (composite action) ────────────────────────────────────────────

def _gate_step(template_workflow: dict) -> dict:
    steps = template_workflow["jobs"]["validate"]["steps"]
    for step in steps:
        if "story-complete" in str(step.get("uses", "")):
            return step
    pytest.fail("template workflow does not reference the story-complete action")


def test_action_requires_a_pinned_engine_version(action):
    """An unpinned engine lets a node pass locally and fail at the gate."""
    assert action["inputs"]["engine-version"]["required"] is True
    assert "default" not in action["inputs"]["engine-version"], (
        "engine-version must not have a default — a default is an invitation to leave it unpinned"
    )


def test_action_validates_in_runner(action):
    """No hosted dependency: the engine is installed and run in the runner itself."""
    run_steps = " ".join(s.get("run", "") for s in action["runs"]["steps"])
    assert "nsm-validate" in run_steps
    assert "pip install" in run_steps


def test_action_installs_a_wheel_not_a_git_ref(action):
    """pip does not cache VCS builds, and a git tag is mutable. Install the release
    artifact — see docs/VERSIONING.md."""
    run_steps = " ".join(s.get("run", "") for s in action["runs"]["steps"])
    assert ".whl" in run_steps
    assert "git+http" not in run_steps


def test_template_workflow_pins_to_the_current_engine_version(pyproject, template_workflow):
    """The template's pin and the package version must not drift apart."""
    version = pyproject["project"]["version"]
    step = _gate_step(template_workflow)
    assert step["uses"].endswith(f"@v{version}"), (
        f"template workflow uses {step['uses']}, but pyproject version is {version}"
    )
    assert step["with"]["engine-version"] == f"v{version}"


def test_template_workflow_runs_on_pull_request(template_workflow):
    """A gate that does not run on PRs is not a gate."""
    # PyYAML parses a bare `on:` key as the boolean True (YAML 1.1).
    triggers = template_workflow.get("on", template_workflow.get(True))
    assert "pull_request" in triggers


def _load_hook():
    import importlib.util

    hook_path = _ROOT / ".claude" / "hooks" / "validate_node.py"
    spec = importlib.util.spec_from_file_location("validate_node_hook", hook_path)
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    return hook


def test_hook_names_the_universe_under_the_resolved_root(tmp_path):
    """The universe is the first directory under the root, whatever the root is.

    The root itself is the engine's answer (BR-G12); the layout beneath it is fixed.
    """
    hook = _load_hook()
    spec_repo = tmp_path / "spec-repo"

    for root_name in ("universes", "universe", "spec/universes"):
        root = spec_repo / root_name
        node = root / "u" / "scenes" / "scene.x.md"
        node.parent.mkdir(parents=True)
        node.write_text("x", encoding="utf-8")
        assert hook.extract_universe(str(node), root) == "u"


def test_hook_ignores_a_file_outside_the_universe_root(tmp_path):
    """Editing README.md must not trigger a validation run against a phantom universe."""
    hook = _load_hook()
    root = tmp_path / "universes"
    root.mkdir()
    outside = tmp_path / "README.md"
    outside.write_text("x", encoding="utf-8")

    assert hook.extract_universe(str(outside), root) is None


def test_hook_resolves_the_root_through_the_engine_not_its_own_convention():
    """The hook must reach the engine to answer 'where are the universes?'.

    In this repo that is the vendored tools/nsm_context.py, so the check works
    without the package being installed.
    """
    hook = _load_hook()
    command = hook.resolver_command(_ROOT / "nsm")
    assert command is not None
    assert command[-1].endswith("nsm_context.py")
