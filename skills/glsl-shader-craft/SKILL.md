---
name: glsl-shader-craft
description: >-
  Write custom GLSL vertex/fragment shaders, procedural noise/SDF materials,
  holographic/iridescent/glass shaders, GPU particle fields, and post-processing
  passes for Three.js, R3F, and WebGL/WebGPU. Use when the user asks for custom
  shaders, liquid metal, aurora/plasma backgrounds, raymarching, dissolve/scanline
  effects, or shader optimization.
---

# GLSL Shader Craft

Design and write clean, mathematically sound, artifact-free GLSL shaders for Three.js (`ShaderMaterial`, `RawShaderMaterial`, `material.onBeforeCompile`) and custom post-processing passes.

## Core Shader Craft Rules

1. **Precision & Color Space Discipline**
   - Always output linear colors in `ShaderMaterial` and include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at the end of `main()` so shaders integrate seamlessly with Three.js `ACESFilmicToneMapping` and `SRGBColorSpace`.
   - Use `highp float` for vertex positions and world coordinates; avoid `uTime` precision drift on mobile by wrapping time in JS (`uTime = elapsed % 1000.0`) or using periodic trig inputs.
2. **Smoothness & Anti-Aliasing**
   - Never use raw `step()` for visible edges—it creates harsh jagged aliasing. Use `fwidth()`-aware anti-aliased steps (`smoothstep(edge - w, edge + w, val)` where `w = fwidth(val) * 1.5`) for procedural grids, rings, and SDF shapes.
   - Always normalize interpolated `vNormal` inside the fragment shader (`vec3 N = normalize(vNormal);`) because rasterizer interpolation shrinks vector length.
3. **Avoid Branching & Heavy Loops**
   - Replace `if/else` in hot fragment loops with `mix()`, `step()`, `smoothstep()`, `clamp()`.
   - Keep FBM octaves to `3–5` (not 8+) and raymarching steps bounded (`<= 64` with early exit on `d < 0.001` or `t > maxDist`).
4. **Extend PBR Before Rewriting It**
   - When an effect needs real shadows, environment reflections, and roughness (e.g., vertex wind, animated ripples, triplanar mapping, dissolve), patch `MeshStandardMaterial` / `MeshPhysicalMaterial` via `onBeforeCompile` (or `three-custom-shader-material`) instead of writing lighting from scratch.

## Shader Design Workflow

1. **Define Visual Intent & Uniform Contract**
   - Specify exact uniforms up front: `uTime`, `uResolution`, `uPointer`, `uColorA`, `uColorB`, `uIntensity`, `uProgress`.
   - Use `drei`'s `shaderMaterial(...)` helper in R3F or memoized `THREE.ShaderMaterial` in vanilla Three.js so uniforms mutate in-place without recompiling the GPU program.
2. **Build Core Math Layer**
   - Pick the right building block from [glsl-snippets.md](./references/glsl-snippets.md):
     - **Organic motion / terrain / clouds**: Simplex 3D noise + domain-warped FBM.
     - **Glass / energy / sci-fi rim**: View-dependent Fresnel (`pow(1.0 - max(dot(N, V), 0.0), power)`) + cosine iridescent palette (Inigo Quilez formula).
     - **Crisp geometric UI / grids / contours**: Screen-space derivative anti-aliased grid (`fwidth`).
     - **Volumetric / liquid blobs**: Raymarched SDF with polynomial smooth-min (`smin`).
3. **Recompute Normals When Displacing Vertices**
   - If the vertex shader displaces `position` along `normal`, approximate perturbed normals via finite differences (sample displacement at `pos + tangent * eps` and `pos + bitangent * eps`) so lighting and Fresnel match the deformed surface.
4. **Integrate Post-Processing Restraint**
   - For emissive shaders paired with selective `<Bloom luminanceThreshold={1.1} />`, push only highlight accents above `1.0` (e.g., `color * 1.6`) while keeping base tones under `0.85`.

## Verification Checklist

Before finishing any shader:
- [ ] Zero WebGL `SHADER_INFO_LOG` compile or link errors in browser console.
- [ ] No Moiré shimmering or jagged edges on procedural lines/grids when the camera moves.
- [ ] No banding in dark gradients (add subtle blue-noise or hash dithering `+/- 0.5 / 255.0` on full-screen gradients).
- [ ] Stable frame time (`< 4ms` GPU budget for background/hero shaders at `dpr` up to 2).
