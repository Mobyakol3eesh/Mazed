---
trigger: model_decision
description: "Read when modifying existing MazedEngine or mesh classes, debugging rendering/collision/input issues, or refactoring prototype code toward Unity parity."
---

# Known Prototype Bugs & Quirks (Do Not Copy)

Observed issues in the existing prototype codebase (`MazedEngine/`, `mesh/`, `MazedGame/`) that agents must account for when editing or debugging:

1. **`GameObject` (`mesh/game_object.py`)**:
   - Keys `self.components` by exact `type(component)`: adding two scripts or two colliders of the same class overwrites the first, and `getComponent(MScript)` will not find a subclass instance.
   - Calls `component.start()` immediately inside `addComponent()`, before sibling components added later exist.
   - Lacks a `destroy()` method even though `MazedEngine.destroyObject()` calls `gameObject.destroy()`.
2. **`BoxCollider` (`MazedEngine/box_collider.py`)**:
   - Constructor takes `isTrigger=False` then unconditionally overwrites `self.isTrigger = False` (line 15).
   - `onCollisionEnter` exists as both an instance attribute (`None` in `__init__`) and a method definition (`def onCollisionEnter(self)`).
   - `checkAllCollisions` hardcodes lookup for `c.name == 'activeCollider'` and breaks after the first collision.
   - `glm.normalize(self.position - other.position)` produces `NaN` if two colliders share the exact same center.
3. **`MeshFilter` & `Mesh` (`mesh/mesh_filter.py`, `mesh/mesh.py`, `mesh/mesh_renderer.py`)**:
   - `Mesh` subclasses `GameObject` instead of being a plain geometry asset.
   - `MeshFilter.__init__` omits `super().__init__(...)`.
   - `MeshFilter.concatData()` mutates `self.mesh.vertices[i]` in place via `.append(...)`, and `MeshRenderer.start()` computes `stride` from `self.meshFilter.mesh.vertices[0].__len__()` after that mutation.
   - Built-in geometry modules (`cube.py`, `plane.py`, `wall.py`) pass `normals=None`, causing `checkMesh()` to catch and print `"Mesh normals not assigned"`.
4. **`MScript` & `Component` (`MazedEngine/mscript.py`, `MazedEngine/component.py`)**:
   - `MScript` uses `@abstractmethod` without inheriting from `abc.ABC`, and `MScript.__init__` omits `super().__init__(name)` (leaving `self.Enabled` unset).
   - `GameObject.update()` does not check `component.isEnabled()`.
5. **`MazedEngine` (`MazedEngine/mazed.py`)**:
   - `createCube(name, position)` ignores `name` and hardcodes `"treasure"`.
   - Main loop calls `self.clock.tick(self.fps)` twice per frame (lines 248 and 252).
   - Relies on `from mesh.cube import *` to pull `Transform` into scope.
   - `importMesh` builds path `f"mazedgame/meshes/{meshName}.obj"` (lowercase folder not present in repo) and passes raw `trimesh` `vertices`/`faces` without converting to flat float vertex arrays and 1D index arrays.
   - Several hardcoded maze wall colliders around lines 148, 208, and 223 use mismatched Z coordinates (`400`) relative to the visual walls (`-380` / `-290`).
6. **`Transform` (`MazedEngine/transform.py`) & `Camera` (`MazedEngine/camera.py`)**:
   - `Transform.rotateQ(..., fps=True)` calls `rotMatfromDir()` to set `self.rotationMat`, but `applyTransform()` reads `self.matFromQ()` instead.
   - `Camera` spells `self.orietation` without the second `t`.
7. **`Input` (`MazedEngine/input.py`) & `Texture` (`mesh/texture.py`)**:
   - `Input.keyDown` and `Input.keyUp` are never reset per frame after `pg.event.get()`.
   - `Texture` has a dead typo method `def __ininit__(self):` above `__init__`.
