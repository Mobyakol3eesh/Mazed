# Mazed — Project Context (`agy` CLI)

Mazed is a Python 3D game engine prototype built with **PyOpenGL** (OpenGL 3.3 Core), **Pygame**, **PyGLM**, **Pyrr**, **NumPy**, **Pillow**, and **Trimesh**, including a playable 3D maze demo. The long-term goal is a **Unity-style 3D runtime engine** with an optional **ImGui editor/inspector** in later phases.

## Repository Layout

- `MazedEngine/` — Core engine runtime modules:
  - `mazed.py`: `MazedEngine` bootstrap, main loop, factory helpers, and currently hardcoded maze level setup.
  - `scene.py`: `Scene` object container (`update`, `render`, `createGameObject`).
  - `component.py`, `mscript.py`: `Component` base class and `MScript` (`MonoBehaviour`-style script base with `start` and `update`).
  - `transform.py`: `Transform` component (position, orientation quaternion via `pyrr`, `glm` matrices/vectors).
  - `camera.py`: `Camera` component (perspective projection and `glm.lookAt` view matrix).
  - `input.py`: `Input` handler (Pygame polling, smoothed `"Horizontal"`/`"Vertical"`/`"MouseX"`/`"MouseY"` axes).
  - `box_collider.py`: `BoxCollider` AABB collider component.
  - `opengl_buffers.py`, `opengl_utilities.py`: OpenGL VAO/VBO/IBO and GLSL 330 shader/program helpers.
- `mesh/` — Rendering primitives, `GameObject`, and assets (prototype location):
  - `game_object.py`: `GameObject` component host (`addComponent`, `getComponent`, `update`, `render`).
  - `mesh.py`, `mesh_filter.py`, `mesh_renderer.py`, `material.py`, `shader.py`, `texture.py`.
  - `cube.py`, `plane.py`, `wall.py` (vertex/index/UV geometry arrays).
  - `rotation_script.py`, `objects_movment.py` (example scripts currently living in `mesh/`).
  - `shader/`: GLSL vertex (`*v.glsl`) and fragment (`*f.glsl`) shaders (`basic_shaderv.glsl`, `basic_shaderf.glsl`).
  - `textures/`: Texture assets loaded relative to `mesh/textures/`.
- `MazedGame/` — Game-specific code:
  - `Scripts/`: `camera_movment.py` (`cameraMovement`), `treasure.py`.

## Environment & Commands (Windows / PowerShell 5.1)

- **Python & Dependencies**: See `requirements.txt` (`pygame`, `PyOpenGL`, `pyglm`, `pyrr`, `numpy`, `pillow`, `trimesh`, `networkx`, `multipledispatch`).
- **Virtualenv**: Activate `env\Scripts\activate` if present, or verify imports before running code.
- **Worktree Import Safety**: When working inside a git worktree, always set `PYTHONPATH` to `.` (or run `python -m` from the worktree root) so `MazedEngine`, `mesh`, and `MazedGame` resolve to the active worktree rather than any globally editable-installed main clone.
- **Shell Syntax**: Windows PowerShell 5.1 uses `;` instead of `&&` for command chaining.
- **Interactive Window Guardrail**: Never run `python MazedEngine/mazed.py` unattended in automated checks—`MazedEngine.start()` opens a blocking Pygame/OpenGL window loop and calls `exit()` on quit/win.
- **AI Environment Verification**:
  ```powershell
  python .agents/skills/mazed-verification/scripts/check_repo.py
  ```

## Where Customizations Live

- **Architecture & Unity Gap Roadmap**: `.agents/docs/unity-parity-roadmap.md`
- **Scoped Rules**: `.agents/rules/` (`always_on`, `glob`, and `model_decision` rules covering architecture, OpenGL/shaders, gameplay scripts, and known prototype bugs)
- **Workflow Skills**: `.agents/skills/` (`mazed-team-workflow`, `mazed-component-authoring`, `mazed-shader-material`, `mazed-scene-authoring`, `mazed-unity-feature-builder`, `mazed-verification`)
- **Team Role Agents** (`.agents/agents/`, `model: inherit` for Gemini 4 Hydrogen):
  - `engineering-manager` (`agy --agent engineering-manager --effort xhigh`) — Intake/sizing dispatcher spawning separate CLI sessions via `spawn_cli_team.py`
  - `team-lead` (`agy --agent team-lead --effort xhigh`) — Roadmap alignment, task breakdown, PR merge gate
  - `senior-engineer` (`agy --agent senior-engineer --effort high`) — Core engine, PyOpenGL/shaders, physics, complex refactors
  - `code-reviewer` (`agy --agent code-reviewer --effort medium`) — Read-only PR diff & architecture reviewer
  - `test-engineer` (`agy --agent test-engineer --effort medium`) — Automated headless `pytest` & mock author
  - `junior-engineer` (`agy --agent junior-engineer --effort low`) — Scoped `MScript`s, scene wiring, localized fixes (lowest effort)
  - `tester` (`agy --agent tester --effort low`) — Read-and-run test executor posting structured PR QA feedback (lowest effort)
- **Team Communication Protocol**: Cross-tier handoffs use Pull Requests (`gh pr` or `.agents/runtime/<task-id>/prs/`); same-tier peers (e.g., multiple juniors) coordinate via shared peer rooms (`.agents/skills/mazed-team-workflow/scripts/peer_chat.py`) or `send_message`/`/swarm` board.
- **Lifecycle Hooks**: `.agents/hooks.json` and `.agents/hooks/`
