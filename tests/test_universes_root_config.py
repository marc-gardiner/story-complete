"""BR-G12 — a universe root that is declared but absent fails loudly.

The engine governs products that already exist, and those products already have a
directory layout their own tooling refers to. So a spec repo may declare where its
universes live (`universes_root` in `.story-complete.toml`) rather than being told.

The rule under test is not the config — it is the *failure mode*. A validator that
resolves nothing, finds zero universes, and reports success is worse than no
validator at all, because the author believes they were checked. That is precisely
what Chronium's `universe/` layout produced against a hardcoded `universes/`: hooks
that matched no files and exited green.

Every path below therefore asserts one of two things: the root resolves to what was
declared, or the engine refuses to run.
"""
import io
import json
import textwrap
from pathlib import Path

import pytest

from nsm._common import CONFIG_FILENAME, UniverseRootError, resolve_universes_dir


def _repo(tmp_path: Path, toml: str | None, universe_dirs: tuple[str, ...] = ()) -> Path:
    """A throwaway repo: optional config file, plus whatever universe roots it needs."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    for d in universe_dirs:
        (tmp_path / d / "demo" / "scenes").mkdir(parents=True)
    if toml is not None:
        (tmp_path / CONFIG_FILENAME).write_text(textwrap.dedent(toml))
    return tmp_path


# ─── The default is unchanged ────────────────────────────────────────────────
# The common case must cost nothing. A repo that lays its universes out the way
# the engine expects should never need to know this feature exists.

def test_no_config_falls_back_to_universes_dir(tmp_path):
    repo = _repo(tmp_path, toml=None, universe_dirs=("universes",))
    assert resolve_universes_dir(start=repo) == repo / "universes"


def test_config_without_universes_root_key_falls_back(tmp_path):
    """The file may exist for other reasons. Absent the key, behaviour is the default."""
    repo = _repo(tmp_path, toml="# no universes_root here\n", universe_dirs=("universes",))
    assert resolve_universes_dir(start=repo) == repo / "universes"


# ─── A declared root is honoured ─────────────────────────────────────────────

def test_declared_root_is_used(tmp_path):
    """Chronium's case: the universe lives in `universe/`, and the repo says so."""
    repo = _repo(tmp_path, toml='universes_root = "universe"\n', universe_dirs=("universe",))
    assert resolve_universes_dir(start=repo) == repo / "universe"


def test_declared_root_wins_over_a_default_that_also_exists(tmp_path):
    """An explicit declaration is not a hint. If both exist, the declared one governs."""
    repo = _repo(tmp_path, toml='universes_root = "universe"\n',
                 universe_dirs=("universe", "universes"))
    assert resolve_universes_dir(start=repo) == repo / "universe"


def test_config_is_found_by_walking_up_from_a_subdirectory(tmp_path):
    """Hooks and CLI runs fire from wherever the author happens to be standing."""
    repo = _repo(tmp_path, toml='universes_root = "universe"\n', universe_dirs=("universe",))
    deep = repo / "universe" / "demo" / "scenes"
    assert resolve_universes_dir(start=deep) == repo / "universe"


def test_nested_root_path_is_allowed(tmp_path):
    repo = _repo(tmp_path, toml='universes_root = "spec/universes"\n',
                 universe_dirs=("spec/universes",))
    assert resolve_universes_dir(start=repo) == repo / "spec" / "universes"


# ─── BR-G12: declared-but-absent fails loudly ────────────────────────────────
# The heart of the rule. Every case here MUST raise. A silent fallback to the
# default, or a successful run over zero universes, is the defect.

def test_declared_root_that_does_not_exist_raises(tmp_path):
    repo = _repo(tmp_path, toml='universes_root = "universe"\n', universe_dirs=())
    with pytest.raises(UniverseRootError, match="does not exist"):
        resolve_universes_dir(start=repo)


def test_declared_root_that_is_missing_does_not_fall_back_to_default(tmp_path):
    """The trap: `universes/` exists, but the repo declared `universe/` and got it wrong.

    Falling back here would validate a directory the author did not name, and report
    success. The typo must surface, not be papered over.
    """
    repo = _repo(tmp_path, toml='universes_root = "universe"\n', universe_dirs=("universes",))
    with pytest.raises(UniverseRootError):
        resolve_universes_dir(start=repo)


def test_declared_root_that_is_a_file_raises(tmp_path):
    repo = _repo(tmp_path, toml='universes_root = "universe"\n', universe_dirs=())
    (repo / "universe").write_text("not a directory")
    with pytest.raises(UniverseRootError, match="not a directory"):
        resolve_universes_dir(start=repo)


def test_declared_root_escaping_the_repo_raises(tmp_path):
    """`../` out of the repo is never a legitimate universe root."""
    repo = _repo(tmp_path / "repo", toml='universes_root = "../elsewhere"\n')
    (tmp_path / "elsewhere").mkdir()
    with pytest.raises(UniverseRootError, match="outside"):
        resolve_universes_dir(start=repo)


def test_absolute_root_raises(tmp_path):
    """An absolute path is not portable across the machines that must agree."""
    repo = _repo(tmp_path, toml=f'universes_root = "{tmp_path.as_posix()}"\n')
    with pytest.raises(UniverseRootError, match="relative"):
        resolve_universes_dir(start=repo)


def test_malformed_config_raises_rather_than_being_ignored(tmp_path):
    repo = _repo(tmp_path, toml="universes_root = \n", universe_dirs=("universes",))
    with pytest.raises(UniverseRootError, match="could not be parsed"):
        resolve_universes_dir(start=repo)


def test_non_string_root_raises(tmp_path):
    repo = _repo(tmp_path, toml="universes_root = 42\n", universe_dirs=("universes",))
    with pytest.raises(UniverseRootError, match="string"):
        resolve_universes_dir(start=repo)


def test_empty_root_raises(tmp_path):
    repo = _repo(tmp_path, toml='universes_root = ""\n', universe_dirs=("universes",))
    with pytest.raises(UniverseRootError):
        resolve_universes_dir(start=repo)


# ─── The hooks must share the resolution, not re-derive it ───────────────────
# The original defect lived in the hooks, not the engine: each one independently
# hardcoded `universes/`, so each one independently no-opped. If they keep their
# own copy of the convention, this whole change fixes the CLI and leaves the
# silent failure exactly where it was.

_TEMPLATES = Path(__file__).resolve().parent.parent / "templates" / "spec-repo"


def _code_lines(body: str) -> str:
    """Executable lines only. A comment may legitimately quote the old hardcoded
    pattern to explain why it is gone; that must not read as the defect itself."""
    return "\n".join(
        line for line in body.splitlines() if not line.lstrip().startswith("#")
    )


def test_pre_commit_hook_does_not_hardcode_the_universes_path():
    body = _code_lines((_TEMPLATES / "pre-commit").read_text())
    assert "^universes/" not in body, (
        "pre-commit still filters staged files against a hardcoded `universes/` prefix; "
        "under a declared root it would match nothing and exit green having checked nothing"
    )
    assert "nsm-context root" in body, "the hook must ask the engine where the universe root is"


def test_editor_hook_main_runs_end_to_end(tmp_path, monkeypatch, capsys):
    """Drive main() for real, not just its helpers.

    Added because it caught a live NameError the helper-level tests could not: main()
    still referenced a variable the refactor had renamed away, so the hook would have
    crashed on the first node edit. A hook is the one place a crash is invisible —
    Claude Code swallows the traceback and the author sees nothing at all.
    """
    import importlib.util

    hook_path = _TEMPLATES / ".claude" / "hooks" / "validate_node.py"
    spec = importlib.util.spec_from_file_location("validate_node_e2e", hook_path)
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)

    repo = _repo(tmp_path, toml='universes_root = "universe"\n', universe_dirs=("universe",))
    node = repo / "universe" / "demo" / "scenes" / "scene.x.md"
    node.write_text("x", encoding="utf-8")

    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(
        {"tool_input": {"file_path": str(node)}}
    )))
    monkeypatch.setattr(hook, "universe_root", lambda _p: repo / "universe")
    monkeypatch.setattr(hook, "engine_command", lambda _root: ["nsm-validate"])

    # Intercept the validator call rather than stubbing it out earlier. Everything
    # between resolving the root and invoking the engine has to actually execute —
    # that stretch is where the NameError lived, and a test that short-circuits
    # before it (by making engine_command return None, say) sails straight past.
    seen = {}

    class _Done:
        stdout = json.dumps({"universes": [{"overall": "pass", "issues": []}]})

    def _fake_run(cmd, **kwargs):
        seen["cmd"] = cmd
        seen["cwd"] = kwargs.get("cwd")
        return _Done()

    monkeypatch.setattr(hook.subprocess, "run", _fake_run)

    with pytest.raises(SystemExit) as exit_info:
        hook.main()

    assert exit_info.value.code == 0
    assert seen["cmd"] == ["nsm-validate", "--universe", "demo", "--format", "json"]
    assert Path(seen["cwd"]) == repo, "the validator must run where the root can be resolved again"


def test_editor_hook_does_not_hardcode_the_universes_path():
    body = _code_lines((_TEMPLATES / ".claude" / "hooks" / "validate_node.py").read_text())
    assert '== "universes"' not in body, (
        "validate_node.py still derives the universe name by looking for a path component "
        "literally named `universes`; under a declared root it returns None and never validates"
    )
