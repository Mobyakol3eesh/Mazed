---
trigger: glob
globs: "mesh/**/*.py, mesh/shader/*.glsl, MazedEngine/opengl_*.py, MazedEngine/camera.py"
description: "Rules for OpenGL 3.3 Core shaders, VAOs/VBOs, Materials, Textures, MeshFilter/MeshRenderer, and Camera."
---

# OpenGL, Shaders & Rendering Asset Rules

1. **Shader Loading & Version Header**:
   - `Shader.__load` (`mesh/shader.py`) resolves `mesh/shader/{ShaderName}v.glsl` and `{ShaderName}f.glsl`.
   - `OpenGLUtilities.createShader` (`MazedEngine/opengl_utilities.py`) automatically prepends `"#version 330 core\n"` before compiling. Do **not** include `#version` inside `.glsl` shader files unless `OpenGLUtilities.createShader` is updated to detect an existing `#version` directive.
2. **Uniform Contracts**:
   - `Shader.useUniform` raises an `Exception` if a uniform is not found or was optimized out by the GLSL compiler.
   - `MeshRenderer.render` currently sets `isTextured`, `glColor` (when `material.color is not None`), `texture{i}` samplers (when `material.isTextured`), `model`, `projection`, and `view`. Keep shader uniform declarations aligned with `MeshRenderer` or make uniform lookups optional before adding shaders with different uniforms.
3. **Vertex Attributes & Buffer Layout**:
   - `openGLBuffer.createVertexBuff` (`MazedEngine/opengl_buffers.py`) binds `location = 0` (`vec3` position) and, when `isTextured=True`, `location = 1` (`vec2` texCoord).
   - Never mutate `Mesh.vertices` lists in place when packing interleaved vertex buffers (`MeshFilter.concatData` currently mutates `vertices[i]`—do not repeat that pattern in new code).
4. **Textures & GL Context Ordering**:
   - `Texture` (`mesh/texture.py`) loads images relative to `mesh/textures/`, flips vertically (`Image.FLIP_TOP_BOTTOM`), uploads `GL_RGBA`, and generates mipmaps.
   - `Shader`, `Texture`, `Material`, and `openGLBuffer` require an active OpenGL context; defer GL calls out of module import time so headless unit tests can import modules safely.
