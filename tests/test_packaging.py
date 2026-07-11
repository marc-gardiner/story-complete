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

from _common import resolve_universes_dir

_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def pyproject() -> dict:
    return tomllib.loads((_ROOT / "pyproject.toml").read_text(encoding="utf-8"))


# ─── Universe resolution ──────────────────────────────────────────────────────

def test_universes_resolves_beside_engine_in_repo():
    """In a clone, universes/ sits beside the engine and wins regardless of cwd."""
    assert resolve_universes_dir() == _ROOT / "universes"


def test_universes_falls_back_to_cwd_when_engine_is_installed(monkeypatch, tmp_path):
    """Installed in site-packages there is no universes/ beside the engine — use cwd."""
    import _common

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


def test_hook_finds_repo_root_by_universes_dir(tmp_path):
    """A spec repo has universes/ and no nsm/ — the hook must still find the root."""
    import importlib.util

    hook_path = _ROOT / ".claude" / "hooks" / "validate_node.py"
    spec = importlib.util.spec_from_file_location("validate_node_hook", hook_path)
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)

    spec_repo = tmp_path / "spec-repo"
    node = spec_repo / "universes" / "u" / "scenes" / "scene.x.md"
    node.parent.mkdir(parents=True)
    node.write_text("x", encoding="utf-8")

    assert hook.find_project_root(node) == spec_repo
    assert hook.extract_universe(str(node)) == "u"
