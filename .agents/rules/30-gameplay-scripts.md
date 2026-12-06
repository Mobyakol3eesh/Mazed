---
trigger: glob
globs: "MazedGame/**/*.py, mesh/*script*.py, mesh/*movment*.py"
description: "Conventions for writing Unity-style MScript gameplay behaviors and placing game scripts."
---

# Gameplay Script Rules (`MScript`)

1. **Location**: Place all game-specific scripts inside `MazedGame/Scripts/` (using clear spelling, e.g., `camera_movement.py` for new scripts rather than placing gameplay scripts inside `mesh/`).
2. **Subclassing `MScript`**:
   - Inherit from `MazedEngine.mscript.MScript` and call `super().__init__(name)` (or initialize `self.Enabled = True`) so enable/disable state is defined.
   - Implement both `start(self)` and `update(self, deltaTime)` cleanly; keep all per-frame motion scaled by `deltaTime`.
3. **Component Access & Sibling Assumptions**:
   - Remember `GameObject.addComponent()` currently invokes `component.start()` immediately upon attachment (`mesh/game_object.py`). Attach prerequisite components (e.g., `Camera`, `BoxCollider`) **before** attaching scripts that look them up in `start()`, and guard against `None` from `getComponent(...)`.
   - Remember `GameObject.components` currently allows only one component per exact Python class (`type(component)`). Keep this constraint in mind until Phase 1 multi-component support is implemented.
4. **No Process Exit Inside Reusable Scripts**: Avoid `exit()` or `pg.quit()` inside `MScript` components; signal scene transitions or quit requests back to the engine/scene manager instead.
