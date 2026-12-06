---
name: mazed-verification
description: >-
  Use this skill whenever validating Mazed code changes, checking AI
  environment integrity, running headless Python/pytest checks on Windows, or
  verifying no OpenGL window loops hang automation.
---

# Mazed Verification Runbook

Run safe, non-blocking verification on Windows PowerShell 5.1 without hanging on Pygame/OpenGL display loops.

## Steps

1. **Validate AI Environment & Syntax**:
   ```powershell
   python .agents/skills/mazed-verification/scripts/check_repo.py
   ```
   Pass `--all-python` to also AST-check every `.py` file across `MazedEngine/`, `mesh/`, and `MazedGame/`.
2. **Verify Imports Using Worktree Isolation**:
   - Run Python from the repository/worktree root with `PYTHONPATH=.` so modules resolve to the active worktree rather than any editable install pointing elsewhere:
     ```powershell
     $env:PYTHONPATH="."; python -c "import MazedEngine.component, MazedEngine.scene; print('ok')"
     ```
   - Note that importing `MazedEngine.mazed` or `mesh.game_object` triggers imports of `trimesh`, `glm`, `pyrr`, and `OpenGL.GL`. If dependencies are inside a local `env/`, invoke `env\Scripts\python.exe` instead of system `python`.
3. **Run Headless Tests (When Present)**:
   ```powershell
   $env:PYTHONPATH="."; python -m pytest
   ```
   Never invoke `python MazedEngine/mazed.py` directly in automated checks (`MazedEngine.start()` opens a blocking window and calls `exit()`).
4. **Verify Hook Contracts (When Hooks Change)**:
   - Pipe synthetic `SessionStart` and `PostToolUse` JSON payloads via `stdin` to `.agents/hooks/session_start.py` and `.agents/hooks/post_edit_python_check.py` (with working directory `.agents/`) and verify valid JSON on `stdout`.
