# Component & MScript Lifecycle Contract

## Current Prototype Contract (`MazedEngine/` + `mesh/game_object.py`)

- `GameObject.__init__(name, position=(0, 0, 0), *components)`:
  - Automatically attaches `Transform(*position)`.
  - Calls `self.addComponent(component)` for each remaining positional component.
- `GameObject.addComponent(component)`:
  - Stores `self.components[type(component)] = component` (one component per exact Python class; subclasses do not resolve via `getComponent(BaseClass)`).
  - Calls `component.setGameObject(self)` if present.
  - Immediately invokes `component.start()` if present.
- `GameObject.update(deltaTime)`:
  - Calls `component.update(deltaTime)` on every component having `update` (does **not** currently filter by `component.isEnabled()`).
- `MScript` (`MazedEngine/mscript.py`):
  - Currently overrides `__init__(self, name)` without calling `super().__init__(name)`. Always call `Component.__init__(self, name)` or set `self.Enabled = True` in subclasses until Phase 0/1 fixes `MScript`.

## Target Unity-Parity Lifecycle (Phase 1 Roadmap)

When Phase 1 refactors `GameObject` and `Scene`, lifecycle hooks will transition to:
1. `awake()` — runs on instantiation / component attach for internal state setup.
2. `onEnable()` — runs when `activeSelf` and `Enabled` become `True`.
3. `start()` — deferred until before the first frame update after all sibling components on the scene's objects exist.
4. `fixedUpdate(fixedDeltaTime)` — fixed-timestep physics/collision updates.
5. `update(deltaTime)` — per-frame gameplay logic.
6. `lateUpdate(deltaTime)` — post-update logic (e.g., camera follow).
7. `onDisable()` / `onDestroy()` — cleanup before object removal.
