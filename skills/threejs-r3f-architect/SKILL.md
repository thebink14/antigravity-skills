---
name: threejs-r3f-architect
description: >-
  Architect and build high-craft, 60fps interactive 3D web experiences using Three.js,
  React Three Fiber (R3F), Drei, and Postprocessing. Use when creating 3D hero scenes,
  interactive web worlds, scroll-driven 3D storytelling, WebGL/WebGPU canvases, or
  debugging Three.js lighting, shadows, memory leaks, and frame-rate bottlenecks.
---

# Three.js & React Three Fiber Architect

Build production-grade, 60fps interactive Web 3D that looks like an Awwwards studio piece—not a default floating cube on a black background.

## Core Design & Engineering Rules

1. **Lighting First, Geometry Second**
   - Never rely on raw `AmbientLight` alone (it flattens form). Always pair an HDRI/procedural `<Environment>` (from `@react-three/drei`) with a directional key light, subtle rim/back light, and grounded shadows (`<ContactShadows>` or calibrated `PCFSoftShadowMap`).
   - Always configure renderer tone mapping explicitly: `THREE.ACESFilmicToneMapping` (or `AgXToneMapping` for richer highlights) with `toneMappingExposure` tuned between `0.9` and `1.25`, and `SRGBColorSpace`.
2. **Real Materials & Micro-Detail**
   - Avoid pure `#ffffff` or `#000000` albedos (clamp albedo luminance to `0.04–0.88` so highlights and shadows preserve depth).
   - Never leave `MeshStandardMaterial` at default `roughness: 1, metalness: 0`. Use `MeshPhysicalMaterial` for glass (`transmission`, `ior: 1.45–1.52`, `thickness`), coated paint (`clearcoat`, `clearcoatRoughness`), or velvet/fabric (`sheen`).
   - Add roughness variation (noise map or subtle procedural texture) so specular highlights break up organically.
3. **Zero-Allocation Frame Loop**
   - Never instantiate `new THREE.Vector3()`, `new THREE.Euler()`, `new THREE.Color()`, or `new THREE.Matrix4()` inside `useFrame` / `requestAnimationFrame`. Hoist scratch objects outside the component or in `useMemo`.
   - Always clamp frame delta: `const dt = Math.min(delta, 0.05)` to prevent physics/damping explosions when the user switches tabs.
   - Use frame-rate-independent exponential damping (`1 - Math.exp(-lambda * dt)` or `maath/easing` `damp3`/`dampE`) instead of raw `lerp(a, b, 0.1)`.
4. **Performance Budget (60 FPS Target)**
   - Keep draw calls `< 100` (use `<InstancedMesh>` or `mergeGeometries` for repeated objects).
   - Cap pixel ratio: `dpr={[1, 2]}` (or `[1, 1.5]` on heavy shader scenes).
   - Always enable `frameloop="demand"` for static/idle-heavy scenes and call `invalidate()` on interaction.
   - Dispose GPU resources (`geometry.dispose()`, `material.dispose()`, `texture.dispose()`) on unmount when creating manual Three.js objects.

## Step-by-Step Build Workflow

1. **Choose Stack & Canvas Setup**
   - React app: `@react-three/fiber`, `@react-three/drei`, `@react-three/postprocessing`, `maath`.
   - Vanilla / lightweight page: `three` + `OrbitControls` / `RoomEnvironment` / `PMREMGenerator`.
   - See [r3f-patterns.md](./references/r3f-patterns.md) for production boilerplate, lighting rigs, scroll rigs, and instancing patterns.
2. **Establish Camera & Framing**
   - Prefer narrow cinematic FOV (`32°–45°`) over default `75°` (which distorts perspective).
   - Set tight `near`/`far` planes (e.g., `near: 0.1, far: 120`) to maximize depth-buffer precision and avoid Z-fighting.
   - Frame the hero subject using the rule of thirds or intentional negative space so UI typography stays legible.
3. **Build Lighting & Atmosphere**
   - Add `<Environment resolution={256} frames={1}>` with `<Lightformer>` panels for crisp studio reflections without heavy `.hdr` downloads.
   - Match scene background color and subtle `<fog>` / `<fogExp2>` to blend the horizon seamlessly into the page.
4. **Add Interaction & Polish**
   - Add subtle parallax cursor follow (clamped, damped) or scroll choreography (`ScrollControls` or GSAP `ScrollTrigger` driving a shared ref, never React `setState` per frame).
   - Use selective post-processing only when purposeful: `Bloom` with `mipmapBlur` and `luminanceThreshold={1.1}` (so only emissive HDR surfaces glow), subtle `Vignette`, or `N8AO` for contact occlusion.
5. **Responsive & Graceful Fallback**
   - Adjust camera distance/FOV by viewport aspect ratio (`aspect < 1` pulls camera back on mobile).
   - Wrap `<Canvas>` in an ErrorBoundary and `<Suspense>` with a clean non-blocking loader; respect `prefers-reduced-motion`.

## Verification Checklist

Before finishing any 3D web scene, verify in a live browser:
- [ ] No console errors, WebGL context lost warnings, or shader compile errors.
- [ ] `renderer.info.render.calls` stays lean (`< 100` for typical hero scenes) and `renderer.info.memory.geometries` does not grow on re-renders.
- [ ] Smooth 60fps interaction on desktop and usable layout on narrow/mobile viewports without canvas overflow.
- [ ] Clear silhouette, legible contrast against HTML overlay text, and intentional lighting (highlights + contact shadows).
