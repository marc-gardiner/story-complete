"""Drift fixture for the built plugin — BR-G18.

`plugin/` is derived from `templates/cowork-project-instructions.md` and the engine
version. A template change that is not followed by `python tools/build_plugin.py` leaves
the installed plugin teaching authors something the template no longer says — and the
plugin is the copy people actually use, so the stale one wins.

Same rule as BR-G10 one layer over: generated artifact, deterministic renderer, committed
copy, test that the two agree.
"""
from pathlib import Path

import pytest

from tools.build_plugin import (
    PLUGIN_DIR,
    SKILL_NAME,
    TEMPLATE,
    TemplateShapeError,
    build_files,
    check_files,
    _skill_body,
)

_ROOT = Path(__file__).resolve().parent.parent
_PLUGIN = _ROOT / PLUGIN_DIR


@pytest.fixture(scope="module")
def files() -> dict:
    return build_files(_ROOT)


# ─── The drift rule itself ────────────────────────────────────────────────────

def test_committed_plugin_matches_its_sources(files):
    """BR-G18 — the committed plugin is byte-identical to a fresh build."""
    problems = check_files(files, _PLUGIN)
    assert not problems, (
        "The committed plugin does not match its sources:\n  "
        + "\n  ".join(problems)
        + "\n\nRegenerate with: python tools/build_plugin.py"
    )


def test_build_is_deterministic():
    """No timestamps, no environment, no filesystem ordering — --check needs this."""
    assert build_files(_ROOT) == build_files(_ROOT)


def test_check_detects_a_hand_edit(tmp_path, files):
    """A drift check that cannot fail is not a check."""
    for rel, content in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    assert check_files(files, tmp_path) == []

    (tmp_path / ".mcp.json").write_text("{}\n", encoding="utf-8", newline="\n")
    assert any("stale" in p and ".mcp.json" in p for p in check_files(files, tmp_path))


def test_check_detects_an_orphan(tmp_path, files):
    """A file nobody generated is drift too — this is what catches a hand-added hooks/."""
    for rel, content in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    (tmp_path / "hooks").mkdir()
    (tmp_path / "hooks" / "hooks.json").write_text("{}\n", encoding="utf-8", newline="\n")

    problems = check_files(files, tmp_path)
    assert any("orphan" in p and "hooks/hooks.json" in p for p in problems), problems


# ─── The transform ────────────────────────────────────────────────────────────

def test_skill_drops_the_paste_preamble(files):
    """"Paste this into the project instructions" is false once it is installed."""
    skill = files[f"skills/{SKILL_NAME}/SKILL.md"]
    assert "Paste this into" not in skill
    assert "## Your Role in This Project" in skill


def test_skill_keeps_the_whole_body(files):
    """Dropping the preamble must not drop content — every section survives."""
    template = (_ROOT / TEMPLATE).read_text(encoding="utf-8")
    skill = files[f"skills/{SKILL_NAME}/SKILL.md"]
    headings = [ln for ln in template.splitlines() if ln.startswith("## ")]
    assert headings, "template has no sections; the fixture is testing nothing"
    for heading in headings:
        assert heading in skill, f"section lost in the transform: {heading}"


def test_unrecognised_template_raises_rather_than_guessing():
    """A silent fallback would ship the preamble as instructions."""
    with pytest.raises(TemplateShapeError):
        _skill_body("# Title only\n\nNo sections here.\n")


def test_skill_has_name_and_description_frontmatter(files):
    skill = files[f"skills/{SKILL_NAME}/SKILL.md"]
    assert skill.startswith("---\n")
    head = skill.split("---\n")[1]
    assert f"name: {SKILL_NAME}" in head
    assert "description:" in head


# ─── The decisions the plugin encodes ─────────────────────────────────────────

def test_no_hooks_are_shipped(files):
    """Plugin-scope hooks are not fired in Cowork, and are dropped silently.

    A validation hook here would appear to check every edit and check none. This
    assertion is the decision, held down: if someone adds one, they have to come here
    and delete this test, which is the conversation that needs to happen.
    """
    assert not any(rel.startswith("hooks/") for rel in files), (
        "the plugin ships a hook. Plugin hooks do not fire in Cowork and fail silently, "
        "so this one would claim enforcement it cannot deliver — see plugin/README.md"
    )


def test_mcp_server_is_named_not_pathed(files):
    """An absolute path is true on exactly one machine — the reason nsm-mcp exists."""
    import json

    mcp = json.loads(files[".mcp.json"])
    command = mcp["mcpServers"]["story-complete"]["command"]
    assert command == "nsm-mcp"
    assert "/" not in command and "\\" not in command


def test_plugin_version_tracks_the_engine(files):
    import json

    from nsm._version import engine_version

    manifest = json.loads(files[".claude-plugin/plugin.json"])
    assert manifest["version"] == engine_version()
    assert manifest["name"] == "story-complete"
