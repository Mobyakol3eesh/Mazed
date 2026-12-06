---
name: mazed-unity-feature-builder
description: >-
  Use this skill when implementing missing Unity-style engine features in Mazed
  (e.g., Transform hierarchy, multi-component ECS, Time, Input improvements,
  physics/Rigidbody, lighting, audio, UI, or ImGui editor).
---

# Mazed Unity-Feature Builder

Use this procedure when upgrading Mazed toward Unity parity in clean, incremental steps.

## Steps

1. **Locate the Feature in the Roadmap**:
   - Read `../../docs/unity-parity-roadmap.md` and `.agents/rules/40-known-bugs-and-quirks.md` to confirm which phase the feature belongs to and which prerequisite bugs affect it.
2. **Design Backward-Compatible Interfaces**:
   - Keep `MazedEngine/mazed.py` runnable until the demo is formally migrated in Phase 2 (for instance, keep compatibility imports/wrappers when moving `GameObject` from `mesh/` to `MazedEngine/`).
   - Standardize new math code on `pyglm` (`glm`).
3. **Keep Runtime & GL Context Decoupled**:
   - Pure logic modules (`Time`, `Transform`, `Scene`, `Component`, `MScript`, `Input` state model, AABB/physics math, JSON serializers) must remain importable and unit-testable without creating a Pygame display or OpenGL context.
4. **Implement Small, Focused Changes**:
   - Keep helper functions modular; add clear docstrings explaining public Unity-equivalent semantics (`deltaTime`, `parent`, `localPosition`, `onTriggerEnter`, etc.).
5. **Verify Before Finishing**:
   - Write headless `pytest` tests covering the new subsystem (including edge cases like zero vectors, empty scenes, or disabled components).
   - Run `python .agents/skills/mazed-verification/scripts/check_repo.py` and `PYTHONPATH=. python -m pytest`.
