---
name: mazed-component-authoring
description: >-
  Use this skill when creating a new Component or MScript (MonoBehaviour-style)
  behavior in Mazed, attaching components to GameObjects, or migrating gameplay
  scripts into MazedGame/Scripts/.
---

# Mazed Component & MScript Authoring

Use this workflow to add clean Unity-style components or gameplay scripts without tripping over current prototype lifecycle quirks.

## Procedure

1. **Choose the Target Type & Location**:
   - **Reusable engine component**: Place under `MazedEngine/` and subclass `MazedEngine.component.Component`.
   - **Game behavior script**: Place under `MazedGame/Scripts/` (using clear spelling, e.g., `player_controller.py`) and subclass `MazedEngine.mscript.MScript`.
2. **Consult the Lifecycle Contract**:
   - Read [lifecycle-contract.md](./references/lifecycle-contract.md) before writing `start()` / `update()` lookups so component initialization ordering and current single-instance-per-class constraints are respected.
3. **Implement Required Methods**:
   - Call `super().__init__(name)` so `self.Enabled` and `self.name` are properly initialized.
   - Implement `start(self)` (for caching sibling component references like `Transform`, `Camera`, `BoxCollider`) and `update(self, deltaTime)` (scaling motion/rotation by `deltaTime`).
   - Guard optional sibling lookups (`if self.transform is None: return`).
4. **Attach in Order**:
   - Because `GameObject.addComponent()` currently invokes `component.start()` immediately upon attachment, attach data/engine components (`Transform` is automatic, then `Camera`, `MeshFilter`, `MeshRenderer`, `BoxCollider`) **before** attaching `MScript` behaviors that read them in `start()`.
5. **Verify Without Launching Blocking GUI**:
   - Run `python .agents/skills/mazed-verification/scripts/check_repo.py`.
   - Run a headless syntax/import check with `PYTHONPATH=.` using `python -c "import ..."`.
