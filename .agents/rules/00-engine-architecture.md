---
trigger: always_on
---

# Mazed Engine Architecture Rules

Follow these architectural invariants whenever planning or writing code for Mazed:

1. **Unity-Aligned Design Direction**: Follow `.agents/docs/unity-parity-roadmap.md`. New engine features should converge toward Unity semantics (`GameObject`, `Component`, `MScript`/`MonoBehaviour`, `Transform` hierarchy, `Scene`/`SceneManager`, `Time`, `AssetManager`, physics/collision, lighting, audio, UI, and optional future ImGui editor).
2. **Engine vs. Game Separation**:
   - `MazedEngine/` owns reusable engine runtime systems (loop, scene, ECS/components, transform, camera, input, physics/colliders, GL utilities).
   - `MazedGame/` owns game-specific scripts, levels/scenes, and gameplay rules.
   - Do **not** add new hardcoded level geometry or game win/loss rules into `MazedEngine/mazed.py`.
3. **Preserve Prototype Compatibility During Incremental Refactors**:
   - Until Phase 1/2 refactors land, keep existing public names (`MazedEngine`, `Scene`, `GameObject`, `Component`, `MScript`, `Transform`, `Camera`, `Input`, `BoxCollider`, `MeshFilter`, `MeshRenderer`, `Material`, `Shader`) working or provide clean compatibility aliases when relocating classes (such as moving `GameObject` out of `mesh/`).
4. **Before Fixing or Refactoring Prototype Code**: Consult `.agents/rules/40-known-bugs-and-quirks.md` so known prototype bugs are fixed cleanly rather than copied.
