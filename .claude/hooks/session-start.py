#!/usr/bin/env python3
"""
SessionStart hook for Story Complete (async mode)
Installs Python dependencies and sets up git-helpers plugin in background
"""

import os
import sys
import subprocess
import json
from pathlib import Path

# Signal async mode to Claude Code — hook runs in background
print(json.dumps({"async": True, "asyncTimeout": 300000}))
sys.stdout.flush()

# Set up logging to file for async visibility
log_file = Path.home() / ".claude" / "hooks" / "session-start.log"
log_file.parent.mkdir(parents=True, exist_ok=True)
log = open(log_file, "a")

def log_print(msg):
    """Print to both stdout and log file"""
    print(msg)
    print(msg, file=log, flush=True)


def run_command(cmd, check=True, capture_output=False):
    """Run a command and return the result"""
    try:
        result = subprocess.run(
            cmd,
            check=check,
            capture_output=capture_output,
            text=True,
            shell=isinstance(cmd, str)
        )
        return result
    except subprocess.CalledProcessError as e:
        if check:
            raise
        return e


def setup_python_dependencies(project_dir):
    """Install Python dependencies from tools/requirements.txt"""
    log_print("📦 Installing Python dependencies...")
    requirements_file = Path(project_dir) / "tools" / "requirements.txt"

    if requirements_file.exists():
        result = run_command(
            [sys.executable, "-m", "pip", "install", "--quiet", "-r", str(requirements_file)],
            check=False
        )
        if result.returncode == 0:
            log_print("  ✓ PyYAML installed")
            return True
        else:
            log_print("  ⚠ Could not install dependencies")
            return False
    else:
        log_print("  ⚠ requirements.txt not found")
        return False


def setup_git_helpers_plugin():
    """Clone and set up git-helpers plugin from claude-marketplace"""
    log_print("🔧 Setting up git-helpers plugin...")

    plugins_dir = Path.home() / ".claude" / "plugins"
    plugins_dir.mkdir(parents=True, exist_ok=True)

    git_helpers_path = plugins_dir / "git-helpers"
    git_helpers_repo = "https://github.com/marc-gardiner/claude-marketplace.git"
    temp_path = plugins_dir / "claude-marketplace-temp"

    try:
        if git_helpers_path.exists():
            # Update existing plugin
            log_print("  Updating git-helpers plugin...")
            result = run_command(
                ["git", "-C", str(git_helpers_path), "pull", "--quiet", "origin", "main"],
                check=False
            )
            if result.returncode != 0:
                # Try master branch if main doesn't exist
                run_command(
                    ["git", "-C", str(git_helpers_path), "pull", "--quiet", "origin", "master"],
                    check=False
                )
            log_print("  ✓ git-helpers plugin updated")
        else:
            # Clone new plugin
            log_print("  Cloning git-helpers plugin...")
            result = run_command(
                ["git", "clone", "--quiet", git_helpers_repo, str(temp_path)],
                check=False
            )

            if result.returncode == 0:
                # Extract git-helpers from marketplace
                source_dir = temp_path / "git-helpers"
                if source_dir.exists():
                    source_dir.rename(git_helpers_path)
                    log_print("  ✓ git-helpers plugin cloned")
                else:
                    log_print("  ⚠ git-helpers directory not found in marketplace")
            else:
                log_print("  ⚠ Could not clone plugin (network may be unavailable)")

            # Clean up temp directory
            if temp_path.exists():
                import shutil
                shutil.rmtree(temp_path, ignore_errors=True)

    except Exception as e:
        log_print(f"  ⚠ Plugin setup error: {e}")
        return False

    return True


def main():
    """Main entry point"""
    # Only run in remote Claude Code on the web environment
    if os.getenv("CLAUDE_CODE_REMOTE") != "true":
        sys.exit(0)

    project_dir = os.getenv("CLAUDE_PROJECT_DIR", ".")

    # Set up dependencies and plugin
    deps_ok = setup_python_dependencies(project_dir)
    plugin_ok = setup_git_helpers_plugin()

    log_print("✅ Session startup complete!")
    if deps_ok:
        log_print("   - PyYAML installed")
    if plugin_ok:
        log_print("   - git-helpers plugin configured")

    log.close()


if __name__ == "__main__":
    main()
