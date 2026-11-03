"""The protected-file fence, run as Claude Code runs it (BUG-D07, BUG-D15).

The hook is a PreToolUse command: JSON on stdin, exit 2 to block, and the reason on
stderr — the only stream Claude sees for an exit-2 block. These drive the real script
as a subprocess with the payload shape Claude Code sends.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
_HOOK = _ROOT / ".claude" / "hooks" / "protect_files.py"


def _run(payload: dict) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(_HOOK)], input=json.dumps(payload),
                          capture_output=True, text=True, encoding="utf-8")


def _shell(command: str, tool: str = "Bash") -> subprocess.CompletedProcess:
    return _run({"tool_name": tool, "tool_input": {"command": command}})


_ABS = _ROOT.as_posix()


@pytest.mark.parametrize("command", [
    "sed -i 's/a/b/' nsm/meta.schema.yaml",
    "echo x >> docs/BUSINESS-RULES.md",
    "cat > docs/PRINCIPLES.md <<'EOF'\nx\nEOF",
    "printf x | tee .claude/hooks/protect_files.py",
    f"sed -i 's/a/b/' {_ABS}/nsm/meta.schema.yaml",
    f'sed -i "s/a/b/" "$CLAUDE_PROJECT_DIR/docs/BUSINESS-RULES.md"',
    "python -c \"open('docs/BUSINESS-RULES.md','w').write('')\"",
    "git checkout -- nsm/meta.genre-profiles.yaml",
    "rm .claude/hooks/validate_node.py",
    "python - <<'EOF'\nfrom pathlib import Path\nPath('docs/BUSINESS-RULES.md').write_text('')\nEOF",
], ids=["sed-i", "append", "heredoc", "tee", "absolute", "project-dir-var",
        "python-open", "git-checkout", "rm", "interpreter-heredoc"])
def test_a_shell_write_to_a_protected_file_is_blocked(command):
    proc = _shell(command)
    assert proc.returncode == 2, f"not blocked: {command!r}\n{proc.stderr}"
    assert "PROTECTED FILE" in proc.stderr, "the reason must be on stderr, where Claude sees it"


def test_powershell_writes_are_fenced_too():
    proc = _shell("Set-Content -Path nsm\\meta.schema.yaml -Value x", tool="PowerShell")
    assert proc.returncode == 2, proc.stderr


@pytest.mark.parametrize("command", [
    "cat docs/BUSINESS-RULES.md",
    "grep -n BR-I8 docs/BUSINESS-RULES.md > /tmp/out.txt",
    "git diff docs/BUSINESS-RULES.md",
    "sed -n 1,20p nsm/meta.schema.yaml",
    "sed -i 's/a/b/' templates/spec-repo/.claude/hooks/validate_node.py",
    "echo x > notes/meta.schema.yaml.bak",
    "rm -rf build/",
    "git add docs/BUSINESS-RULES.md tests/test_protect_files.py && git commit -q -F - <<'EOF'\n"
    "fix: the fence now catches `sed -i` and `rm` on a protected file\nEOF",
], ids=["cat", "grep-redirect-elsewhere", "git-diff", "sed-print", "template-copy",
        "longer-name", "unrelated-rm", "commit-message-heredoc"])
def test_reading_or_writing_elsewhere_is_allowed(command):
    proc = _shell(command)
    assert proc.returncode == 0, f"over-blocked: {command!r}\n{proc.stderr}"


def test_an_edit_tool_block_explains_itself_on_stderr():
    proc = _run({"tool_name": "Edit",
                 "tool_input": {"file_path": str(_ROOT / "nsm" / "meta.schema.yaml")}})
    assert proc.returncode == 2
    assert "meta.schema.yaml" in proc.stderr and proc.stdout == ""


def test_an_unprotected_edit_passes_silently():
    proc = _run({"tool_name": "Edit",
                 "tool_input": {"file_path": str(_ROOT / "docs" / "ROADMAP.md")}})
    assert (proc.returncode, proc.stdout, proc.stderr) == (0, "", "")


def test_settings_route_every_editing_tool_through_the_fence():
    settings = json.loads((_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    fence = [m["matcher"] for m in settings["hooks"]["PreToolUse"]
             if any("protect_files.py" in h["command"] for h in m["hooks"])]
    assert fence, "protect_files.py is not registered as a PreToolUse hook"
    tools = set(fence[0].split("|"))
    assert {"Edit", "Write", "Bash", "PowerShell"} <= tools, (
        f"the fence watches {sorted(tools)}; a shell edit walks past it (BUG-D15)")
