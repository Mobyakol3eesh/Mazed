---
name: mazed-scene-authoring
description: >-
  Use this skill when assembling game objects in a Scene, decoupling hardcoded
  level setup out of MazedEngine/mazed.py, or designing JSON scenes and prefabs.
---

# Mazed Scene & Prefab Authoring

Use this workflow when building scenes, spawning `GameObject`s, or migrating level definitions out of `MazedEngine.start()`.

## Steps

1. **Inspect Current Scene API (`MazedEngine/scene.py`)**:
   - `Scene.createGameObject(name, position=(0,0,0), *components)` creates and registers a `GameObject`.
   - Ensure a `Camera` object exists and is assigned so `Scene.render(projectionMatrix, viewMatrix)` receives valid matrices.
2. **Keep Engine & Game Separated**:
   - Put level builders, maze layouts, spawn tables, and game win/loss handlers under `MazedGame/` (for example `MazedGame/Scenes/`) rather than expanding `MazedEngine/mazed.py`.
3. **Avoid Hardcoded Prototype Traps**:
   - Note that `MazedEngine.createCube(name, position)` currently ignores `name` and hardcodes `"treasure"`; build `GameObject`s explicitly via `scene.createGameObject(...)` or fix `createCube` when refactoring.
   - Align `BoxCollider` `position` and `scale` with the object's `Transform` coordinates (do not copy mismatched hardcoded coordinates from `MazedEngine/mazed.py`).
   - Attach `BoxCollider` to `scene` / collider lists explicitly and double-check `isTrigger` (currently overwritten to `False` in `BoxCollider.__init__` unless fixed).
4. **When Implementing Phase 2 Scene Serialization**:
   - Represent scenes as declarative JSON (`entities`, `transform`, `components`, `material`, `scripts`) and resolve `GameObject` creation through a clean `SceneManager` + `AssetManager`.
5. **Verify**:
   - Run `python .agents/skills/mazed-verification/scripts/check_repo.py`.
   - Test scene construction headlessly (mocking `MeshRenderer`/GL or testing scene graph creation logic with `pytest`).
