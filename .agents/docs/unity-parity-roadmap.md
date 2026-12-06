# Mazed Unity-Parity Architecture & Roadmap

This document maps Mazed's current prototype architecture to its target **Unity-style 3D runtime engine** (with an optional ImGui editor/inspector in later phases) and tracks what is missing.

---

## 1. Current Prototype vs. Target Unity Architecture

| Unity Concept | Current Mazed State | Gaps & Required Evolution |
| :--- | :--- | :--- |
| **Application / Engine Loop** | `MazedEngine.mazed.MazedEngine` (`MazedEngine/mazed.py`) | Hardcodes the maze level in `start()`, calls `clock.tick()` twice per frame, and couples `win()` (`exit()`) to `BoxCollider`. Needs clean engine/game separation and fixed-timestep physics loop. |
| **Scene & SceneManager** | `MazedEngine.scene.Scene` (`MazedEngine/scene.py`) | Holds a flat `gameObjects` list with `update(dt)` and `render(proj, view)`. Missing `SceneManager`, multi-scene load/unload, object lookup (`find`, tags/layers), deferred destruction, and JSON/YAML scene serialization. |
| **GameObject** | `mesh.game_object.GameObject` (`mesh/game_object.py`) | Lives in `mesh/` instead of `MazedEngine/`. Stores `components` in `{type(c): c}` (only 1 component per exact class; no subclass matching in `getComponent`), calls `start()` inside `addComponent()`, and lacks `destroy()`, `activeSelf`, tags, layers, and hierarchy. |
| **Component & MonoBehaviour** | `MazedEngine.component.Component` & `MazedEngine.mscript.MScript` | `Component` lacks default lifecycle hooks; `GameObject.update()` ignores `Enabled`; `MScript` lacks `abc.ABC` and `super().__init__`. Target lifecycle: `awake()`, `onEnable()`, `start()`, `fixedUpdate(fixed_dt)`, `update(dt)`, `lateUpdate(dt)`, `onDisable()`, `onDestroy()`. |
| **Transform & Hierarchy** | `MazedEngine.transform.Transform` | Flat world TRS only; mixes `pyrr.Quaternion`/`Matrix44` with `glm`; `scale()` overwrites `scaleMat` without tracking `localScale`; `rotateQ(..., fps=True)` builds an unused `rotationMat`. Needs `parent`/`children`, `localPosition`/`localRotation`/`localScale`, world-space getters/setters, and unified math library (`pyglm`). |
| **Camera** | `MazedEngine.camera.Camera` | Perspective only, single `mainCamera` passed manually from `MazedEngine`. Missing orthographic projection, `Camera.main`, multi-camera / clear flags / viewport rects. |
| **Rendering Pipeline** | `mesh/{mesh,mesh_filter,mesh_renderer,material,shader,texture}.py` + `MazedEngine/opengl_*.py` | `Mesh` inherits from `GameObject`; `MeshFilter.concatData()` mutates `mesh.vertices[i]` in place; built-in shapes pass `normals=None`; `basic_shader` has no lighting (only flat color or 50/50 `texture0`/`texture1` mix). Needs non-mutating mesh vertex layouts, normal/tangent attributes, Phong/PBR lighting (`Light` component), skybox, frustum culling, and asset caching. |
| **Physics & Colliders** | `MazedEngine.box_collider.BoxCollider` | Overwrites `isTrigger = False` in `__init__`; `checkAllCollisions` only checks a single collider named `'activeCollider'` and breaks on first hit; `glm.normalize(0)` risks `NaN`. Needs general pair-wise broad/narrow phase, trigger vs solid callbacks (`onCollisionEnter/Stay/Exit`, `onTriggerEnter/Stay/Exit`), `Rigidbody`, `SphereCollider`/`CapsuleCollider`, and `Physics.raycast`. |
| **Input** | `MazedEngine.input.Input` | Polls Pygame events into smoothed axes; `keyDown`/`keyUp` never clear between frames; no held-key query or mouse buttons. Needs `getKey(key)`, per-frame `getKeyDown(key)`/`getKeyUp(key)`, mouse buttons, scroll wheel, and cursor lock/visibility controls. |
| **Time** | Inline `dt` in `MazedEngine.start()` | No central `Time` service (`deltaTime`, `fixedDeltaTime`, `time`, `timeScale`, `frameCount`). |
| **Asset & Prefab System** | Hardcoded arrays in `cube.py`, `plane.py`, `wall.py`; broken `importMesh()` path | `importMesh()` points to missing `mazedgame/meshes/{name}.obj` and doesn't flatten/index `trimesh` buffers cleanly; textures reload per `Material`. Needs an `AssetManager` cache for meshes, textures, shaders, materials, and reusable JSON prefabs. |
| **Audio, UI, & Editor** | *Not implemented* | Missing `AudioSource`/`AudioListener` (`pygame.mixer`), `Canvas`/HUD UI, and an optional ImGui-based Scene/Hierarchy/Inspector editor in later phases. |

---

## 2. Phased Implementation Roadmap

### Phase 0 — Stabilization & Bug Cleanup
- Fix verified prototype bugs without breaking the maze demo:
  - Stop in-place vertex mutation in `MeshFilter.concatData()` and inherit `Component` properly in `MeshFilter` and `MScript`.
  - Fix `BoxCollider` `isTrigger` initialization and zero-length normal normalization guard.
  - Fix `MazedEngine.createCube(name, ...)` name forwarding, single `clock.tick(fps)` per frame, explicit `Transform` import, and `Input` per-frame `keyDown`/`keyUp` clearing.
  - Add a headless unit test suite (`pytest`) covering math, transforms, components, scene lifecycle, and AABB colliders without requiring an OpenGL window.

### Phase 1 — Core Unity Runtime Model (ECS, Lifecycle, Hierarchy, Time)
- Relocate `GameObject` to `MazedEngine/game_object.py` (keep temporary compatibility re-export in `mesh/game_object.py` during migration).
- Allow multiple components of the same/base type (`addComponent`, `getComponent`, `getComponents`, `removeComponent`) with subclass lookup (`isinstance`) and `Enabled` / `activeSelf` checks.
- Introduce `Time` service and ordered `Scene` lifecycle phases (`awake` -> `start` -> `fixedUpdate` -> `update` -> `lateUpdate` -> deferred `destroy`).
- Upgrade `Transform` to support `parent`/`children` hierarchy, dirty-flagged local/world matrices, and standardized `pyglm` math.

### Phase 2 — Scene Serialization, Prefabs & Game Decoupling
- Define JSON scene and prefab schemas (`MazedGame/Scenes/`).
- Decouple `MazedEngine` from the maze demo so `MazedGame/` owns maze generation, win triggers, and scripts (`camera_movement.py`, `treasure.py`, `rotation_script.py`).
- Add `SceneManager` for loading/switching scenes cleanly.

### Phase 3 — Rendering, Lighting & Asset Pipeline
- Make `Mesh` a pure data resource (remove `GameObject` inheritance) with explicit vertex attribute descriptors (positions, UVs, normals).
- Fix `trimesh` `.obj`/`.gltf` loading and implement `AssetManager` caching for meshes, shaders, and textures.
- Add `Light` components (Directional, Point, Spot) and lit Blinn-Phong / PBR shaders plus skybox support.
- Update `Camera` for `Camera.main`, orthographic mode, and clean resize/aspect handling.

### Phase 4 — Physics, Input, Audio & HUD
- Generalize `BoxCollider` into a collision solver supporting multiple dynamic/static colliders, triggers, layers, and `onCollision*` / `onTrigger*` events.
- Add `Rigidbody` (velocity, gravity, mass, drag) and `Physics.raycast`.
- Expand `Input` (`getKey`, `getKeyDown`, `getKeyUp`, mouse buttons, cursor lock).
- Add `AudioSource` / `AudioListener` and basic 2D overlay UI (`Canvas` / text / sprites).

### Phase 5 — Optional ImGui Editor & Inspector
- Add an editor mode shell (e.g., `imgui` / `imgui-bundle` over Pygame + OpenGL) providing Hierarchy, Inspector (transform/component editing), Scene/Game viewports, and Play/Pause/Stop controls serialized via Phase 2 scenes.
