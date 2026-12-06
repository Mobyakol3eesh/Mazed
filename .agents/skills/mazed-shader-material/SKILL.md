---
name: mazed-shader-material
description: >-
  Use this skill when creating or modifying GLSL shaders under mesh/shader/,
  Materials, Textures, MeshFilter/MeshRenderer rendering logic, or OpenGL
  VAO/VBO buffer layouts.
---

# Mazed Shader, Material & Rendering Workflow

Use this runbook whenever touching GLSL shaders, `Material`, `Shader`, `Texture`, `MeshFilter`, `MeshRenderer`, or `openGLBuffer`.

## Steps

1. **Create Shader Pair Under `mesh/shader/`**:
   - Name files `<shaderName>v.glsl` and `<shaderName>f.glsl` to match `Shader.__load(ShaderName)` in `mesh/shader.py`.
   - Omit `#version 330 core` at the top of the `.glsl` files because `OpenGLUtilities.createShader` prepends `"#version 330 core\n"` automatically (unless you update `createShader` to check first).
2. **Align Vertex Attribute Locations**:
   - `openGLBuffer.createVertexBuff` binds:
     - `layout(location = 0) in vec3 position;`
     - `layout(location = 1) in vec2 tCoord;` (when `isTextured=True`)
   - Adding normals (`location = 2`) or tangents requires updating both `openGLBuffer.createVertexBuff`, `MeshFilter` non-mutating vertex packing, and vertex stride calculation.
3. **Align Uniforms With `MeshRenderer`**:
   - `Shader.useUniform` raises an exception if a requested uniform is missing or compiled out by GLSL.
   - Until `MeshRenderer.render` / `Shader.useUniform` supports optional uniforms, ensure shaders driven by `MeshRenderer` declare (and actively use) `model`, `view`, `projection`, `isTextured`, `glColor`, and `texture0` (if textured), or refactor uniform binding safely in the same change.
4. **Configure Textures & Materials**:
   - Place textures in `mesh/textures/` and reference them by filename (e.g., `textures=["wall.jpg"]`).
   - Do not instantiate `Shader`, `Material`, or `Texture` at Python module import time; keep creation inside scene/engine setup when an OpenGL context is active.
5. **Verify**:
   - Run `python .agents/skills/mazed-verification/scripts/check_repo.py`.
   - Confirm shader file naming pairs (`*v.glsl` + `*f.glsl`) and headless module imports with `PYTHONPATH=.`.
