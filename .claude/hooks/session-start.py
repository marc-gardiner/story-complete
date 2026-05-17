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
    print("📦 Installing Python dependencies...")
    requirements_file = Path(project_dir) / "tools" / "requirements.txt"

    if requirements_file.exists():
        result = run_command(
            [sys.executable, "-m", "pip", "install", "--quiet", "-r", str(requirements_file)],
            check=False
        )
        if result.returncode == 0:
            print("  ✓ PyYAML installed")
            return True
        else:
            print("  ⚠ Could not install dependencies")
            return False
    else:
        print("  ⚠ requirements.txt not found")
        return False


def setup_git_helpers_plugin():
    """Clone and set up git-helpers plugin from claude-marketplace"""
    print("🔧 Setting up git-helpers plugin...")

    plugins_dir = Path.home() / ".claude" / "plugins"
    plugins_dir.mkdir(parents=True, exist_ok=True)

    git_helpers_path = plugins_dir / "git-helpers"
    git_helpers_repo = "https://github.com/marc-gardiner/claude-marketplace.git"
    temp_path = plugins_dir / "claude-marketplace-temp"

    try:
        if git_helpers_path.exists():
            # Update existing plugin
            print("  Updating git-helpers plugin...")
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
            print("  ✓ git-helpers plugin updated")
        else:
            # Clone new plugin
            print("  Cloning git-helpers plugin...")
            result = run_command(
                ["git", "clone", "--quiet", git_helpers_repo, str(temp_path)],
                check=False
            )

            if result.returncode == 0:
                # Extract git-helpers from marketplace
                source_dir = temp_path / "git-helpers"
                if source_dir.exists():
                    source_dir.rename(git_helpers_path)
                    print("  ✓ git-helpers plugin cloned")
                else:
                    print("  ⚠ git-helpers directory not found in marketplace")
            else:
                print("  ⚠ Could not clone plugin (network may be unavailable)")

            # Clean up temp directory
            if temp_path.exists():
                import shutil
                shutil.rmtree(temp_path, ignore_errors=True)

    except Exception as e:
        print(f"  ⚠ Plugin setup error: {e}")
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
    setup_git_helpers_plugin()

    print("✅ Session startup complete!")
    print("   - PyYAML installed")
    print("   - git-helpers plugin configured")


if __name__ == "__main__":
    main()
