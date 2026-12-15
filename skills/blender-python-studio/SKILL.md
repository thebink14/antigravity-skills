---
name: blender-python-studio
description: >-
  Automate 3D scene creation, procedural modeling, PBR shader node trees, studio
  three-point/cyclorama lighting, camera framing, turntable animation, and
  headless Cycles/EEVEE rendering or GLB/FBX export using Blender Python (bpy).
  Use when the user asks for Blender scripts, headless 3D renders, procedural
  assets, batch product renders, or automated 3D-to-GLB pipelines.
---

# Blender Python Studio (`bpy`)

Build reproducible, version-safe Blender Python scripts that produce studio-grade renders and clean web-ready `.glb` exports headlessly via CLI.

## Core `bpy` Engineering Rules

1. **Always Check Blender Version & Compatibility (3.6 vs 4.x)**
   - In Blender 4.0+:
     - Principled BSDF uses `'Specular IOR Level'` (not `'Specular'`), `'Coat Weight'` (not `'Clearcoat'`), `'Transmission Weight'` (not `'Transmission'`), and `'Subsurface Weight'`.
     - EEVEE engine identifier is `'BLENDER_EEVEE_NEXT'` (Blender 4.2+) vs `'BLENDER_EEVEE'` (<= 4.1). Guard with `bpy.app.version`.
     - Use `mesh.polygons.foreach_set('use_smooth', ...)` or `bpy.ops.object.shade_smooth()` instead of removed `use_auto_smooth` (use `EDGE_SPLIT` or `WeightedNormal` modifier if sharp edges are needed).
2. **Data API Over `bpy.ops` Where Possible**
   - Prefer `bpy.data.objects.new`, `bmesh`, and direct property assignment over `bpy.ops` inside loops—`bpy.ops` triggers full scene dependency-graph updates and fails silently if context/selection is wrong.
   - When `bpy.ops` is unavoidable (e.g., `export_scene.gltf`, `shade_smooth`), explicitly set active object and selection, and prefer `with bpy.context.temp_override(...):`.
3. **Real-World Scale & Clean Transforms**
   - Model in meters (`1 BU = 1m`) with origin at the bottom center of the object (`Z = 0` resting on the floor) so lighting, depth of field, and web GLB placement behave predictably.
   - Apply transforms (`bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`) before beveling, UV unwrapping, or exporting `.glb`.
4. **Studio Lighting & Color Management**
   - Always set `scene.view_settings.view_transform = 'AgX'` (fallback `'Filmic'` on 3.x) and `look = 'AgX - Medium High Contrast'` (or `'None'` for neutral product shots).
   - Build a clean 3-point area-light studio (large soft key, cool/neutral fill, tight rim light) + seamless cyclorama backdrop or transparent film (`scene.render.film_transparent = True`) for compositing.
   - Use Cycles with OpenImageDenoise (`scene.cycles.use_denoising = True`, `denoiser = 'OPENIMAGEDENOISE'`) and adaptive sampling (`use_adaptive_sampling = True`, `adaptive_threshold = 0.02`, `samples = 64–128` for stills, `32–48` for drafts).

## Headless Execution Workflow

1. **Detect Blender Binary**
   - Locate Blender on PATH or standard install dirs (e.g., `C:\Program Files\Blender Foundation\Blender *\blender.exe` on Windows).
   - Run headlessly:
     `blender --background --factory-startup --python script.py -- --output render.png`
2. **Structure Every Script Cleanly**
   - Start from [bpy-studio-template.py](./references/bpy-studio-template.py):
     1. Parse CLI args after `--`.
     2. Reset scene cleanly (`clear_scene()`).
     3. Build geometry (`bmesh` / modifiers: Bevel, Subdivision Surface) with smooth shading and clean bevels—never leave razor-sharp 90-degree CG edges.
     4. Build procedural Principled BSDF materials (base color, roughness noise variation, subtle bump).
     5. Add camera with `Track To` constraint targeting an Empty at the subject's visual center, focal length `50mm–85mm`, optional subtle DoF (`f-stop 2.8–5.6`).
     6. Configure studio lighting + Cycles/EEVEE + AgX color management.
     7. Render still/turntable AND/OR export `.glb` (`export_format='GLB'`, `export_draco_mesh_compression_enable=True`, `export_apply=True`).
3. **Iterate Visually**
   - Render a fast low-sample preview first (`resolution 960x540`, `24 samples`), inspect the output image via `read_file`, fix framing/exposure/materials, then render the final high-resolution asset.

## Verification Checklist

- [ ] Script exits with code `0` under `--background --factory-startup` with zero Python tracebacks.
- [ ] Output image exists, is non-blank, properly framed (subject occupies ~55–75% of frame), and has readable highlights/shadows without clipped whites.
- [ ] If exporting `.glb`: transforms applied, normals outward, materials PBR-compatible (Principled BSDF without Cycles-only nodes baked if needed), file size checked.
