---
name: 3d-product-showcase
description: >-
  Build interactive 3D product showcases, configurators, and studio turntables
  with material/color variant switching, exploded-view animations, 3D hotspot
  callouts, camera presets, and GLB/glTF compression & optimization pipelines.
  Use when creating e-commerce 3D viewers, hardware/gadget landing pages,
  interactive product demos, or optimizing heavy .glb/.gltf models for the web.
---

# 3D Product Showcase & Configurator

Turn raw `.glb` / `.gltf` product models (or procedural hardware assemblies) into Apple/Teenage-Engineering-grade interactive 3D product viewers with fast load times and tactile controls.

## Core Product Showcase Rules

1. **Asset Budget First (Never Ship Unoptimized GLBs)**
   - Target `<= 3 MB` per hero `.glb` (ideally `< 1.5 MB`), `<= 100k` triangles, textures resized to `<= 2048px` (or `1024px` for secondary maps), WebP/KTX2 compressed, and Draco or Meshopt geometry compressed.
   - Always inspect and optimize incoming models using the pipeline in [glb-optimization.md](./references/glb-optimization.md) before wiring them into the UI.
2. **Physical Studio Staging**
   - Auto-normalize the loaded model via `THREE.Box3`: center X/Z at `0`, rest bottom at `Y = 0`, and scale the largest dimension to a consistent reference unit (e.g., `2.0` units) so camera presets and shadows never break across models.
   - Use softbox `<Lightformer>` reflections + `<ContactShadows>` (baked `frames={1}` when static for zero per-frame shadow cost).
   - Constrain `OrbitControls` thoughtfully: `enablePan={false}`, `enableDamping`, `minDistance` / `maxDistance` bounded tightly around the product, and `maxPolarAngle={Math.PI * 0.49}` so users never clip under the studio floor.
3. **Tactile Configurator UX**
   - **Camera Presets**: Smoothly interpolate both camera `position` and `controls.target` (via damped lerp or GSAP timeline) when switching views (e.g., *Hero*, *Side Profile*, *Detail Close-Up*, *Exploded View*). Immediately cancel camera tween if the user grabs the canvas (`OrbitControls` `onStart`).
   - **Variant / Material Swaps**: Mutate material properties (`color`, `roughness`, `metalness`, `clearcoat`, texture maps) on named mesh parts instead of remounting the entire `<primitive>`. Clone shared materials if two parts need independent colors.
   - **3D Callouts / Hotspots**: Keep to 3–5 concise pins max; fade out pins facing away from the camera (dot product of pin normal vs view vector) so back-side labels never clutter the front silhouette.
4. **Exploded View & Part Animation**
   - Compute each sub-mesh's rest position once on load (`userData.restPosition`), then drive explosion offsets from a single scalar `explodeFactor` (`0 -> 1`) along radial/axis vectors so toggling between assembled and exploded is silky and reversible.

## Build Workflow

1. **Audit & Compress Model**: Run `gltf-transform inspect` and optimize (`dedup`, `prune`, `resize`, `webp`, `draco`/`meshopt`).
2. **Generate Typed Scene Graph (R3F)**: Run `npx gltfjsx model.glb --types --transform` (or traverse `scene.traverse` in vanilla Three.js) to map exact mesh/material names.
3. **Stage Studio & Controls**: Set up normalized bounding box, softbox environment, calibrated `ACESFilmicToneMapping`, and clamped `OrbitControls`.
4. **Wire Configurator State**: Use lightweight external state (`zustand` or refs) for active colorway, camera preset, exploded toggle, and active hotspot—avoid re-rendering the entire `<Canvas>` tree on every UI click.
5. **Add Loading & Shareability**: Show a real progress bar (`useProgress` / `LoadingManager`) with instant studio backdrop, plus optional screenshot capture (`canvas.toDataURL('image/png')` with `preserveDrawingBuffer: true` or on-demand render-then-capture).

## Verification Checklist

- [ ] `.glb` payload is compressed and loads quickly with zero missing texture/decoder 404s (Draco/KTX2 decoders bundled or CDN-verified).
- [ ] User dragging `OrbitControls` immediately overrides any active camera preset transition without fighting the user.
- [ ] All material/colorway swaps preserve realistic PBR highlights (no flat unlit plastic unless intended).
- [ ] Layout works cleanly on desktop (split canvas + control rail) and mobile (top 3D canvas + bottom compact swatch bar) without blocking page scroll unintentionally.
