---
trigger: always_on
---

# Python & Windows Environment Conventions

1. **Runtime & Dependencies**:
   - Target Python 3.12+ and dependencies declared in `requirements.txt` (`pygame`, `PyOpenGL`, `PyOpenGL-accelerate`, `pyglm`, `pyrr`, `numpy`, `pillow`, `trimesh`, `networkx`, `multipledispatch`).
   - Prefer `pyglm` (`glm`) for new vector/matrix/quaternion code rather than mixing `pyrr` and `glm` unnecessarily.
2. **Windows PowerShell 5.1 Hygiene**:
   - Use `;` (never `&&` or `||`) when chaining commands in Windows PowerShell 5.1.
   - Quote paths carefully and keep scripts cross-platform (Python stdlib over `.sh` scripts).
3. **Git Worktree `PYTHONPATH` Rule**:
   - Global Python environments may have `Mazed` editable-installed pointing to the main repository clone rather than the active worktree.
   - Always run Python/pytest commands from the worktree root with `PYTHONPATH=.` (or `env\Scripts\python.exe` after verifying package location) so imports load from the active workspace.
4. **No Unattended Interactive Window Runs**:
   - `MazedEngine.start()` creates a Pygame/OpenGL display (`pg.display.set_mode`), enters `while self.running:`, and calls `exit()` on win/quit. Never execute `python MazedEngine/mazed.py` directly in automated checks.
   - Write headless unit tests that mock or bypass GL/display initialization when testing math, transforms, components, scenes, and colliders.
