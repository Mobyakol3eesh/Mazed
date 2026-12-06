"""SessionStart lifecycle hook for Mazed workspace environment diagnostics."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


def build_session_notes(workspace: Path) -> list[str]:
    """Return concise live environment reminders when worktree or venv caveats apply."""
    notes: list[str] = []
    git_marker = workspace / ".git"
    if git_marker.is_file():
        notes.append(
            "Active workspace is a git worktree: set PYTHONPATH=. when running Python checks so MazedEngine/mesh resolve locally."
        )

    missing = [pkg for pkg in ("glm", "pyrr", "trimesh", "OpenGL", "pygame") if importlib.util.find_spec(pkg) is None]
    if missing:
        env_python = workspace / "env" / "Scripts" / "python.exe"
        hint = "use env\\Scripts\\python.exe" if env_python.is_file() else "activate project venv / install requirements.txt"
        notes.append(f"Current interpreter lacks {', '.join(missing)}; {hint} before running engine imports.")
    return notes


def main() -> int:
    try:
        raw = sys.stdin.read().strip()
        payload = json.loads(raw) if raw else {}
    except Exception:
        print("{}")
        return 0

    cwd_str = payload.get("cwd") or (payload.get("workspacePaths") or [None])[0]
    workspace = Path(cwd_str).resolve() if cwd_str else Path(__file__).resolve().parents[2]
    notes = build_session_notes(workspace)
    if not notes:
        print("{}")
        return 0

    output = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": " ".join(notes),
                }
            }
        ]
    }
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
