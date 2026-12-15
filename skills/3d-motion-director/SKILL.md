---
name: 3d-motion-director
description: >-
  Direct and build cinematic 3D motion graphics and product reveal videos using
  Three.js, React Three Fiber, Remotion, or HyperFrames. Covers deterministic
  seek-safe timelines, spline camera choreography, 3D extruded kinetic typography,
  light-sweep reveals, match cuts, and frame-accurate MP4 rendering. Use when
  making 3D launch videos, 3D logo stings, 3D product reveal animations, or
  3D explainers rendered to video.
---

# 3D Motion Director

Direct real 3D cinema in code—motivated camera moves, physical light sweeps, crisp easing curves, and deterministic frame-accurate rendering for MP4 delivery (Remotion, HyperFrames, or headless Playwright/FFmpeg capture).

## Core 3D Directing Rules

1. **100% Deterministic, Seek-Safe Time**
   - When rendering to video, **never** drive motion with `Date.now()`, `performance.now()`, `Math.random()`, or cumulative `mesh.rotation.y += 0.01`.
   - Every transform, camera position, light intensity, particle coordinate, and shader `uTime` MUST be a pure function of normalized timeline time `t` (seconds) or `frame / fps`. Seeking to frame 120 directly must produce the exact same pixel as playing from frame 0 to 120.
   - Use seeded deterministic PRNG (e.g., Mulberry32) for all procedural scatter and particle initializations.
2. **Motivated Camera Choreography (No Robot Pans)**
   - Never use linear easing on camera moves. Use smooth S-curves (`cubic-bezier(0.22, 1, 0.36, 1)` for snappy reveals, `power3.inOut` for orbits, `expo.out` for hero lock-ins).
   - Separate camera **position** path and **lookAt target** path (`CatmullRomCurve3` or keyframed rigs) so the camera leads slightly into turns and settles with subtle weight.
   - Cut cleanly between shots (`Macro Detail -> Hero Orbit -> Wide Lock-up`) instead of one long, dizzying continuous flythrough. See [camera-choreography.md](./references/camera-choreography.md) for shot grammar and timing beats.
3. **Lighting as Storytelling**
   - Animate a traveling rim/strip `Lightformer` or moving area light across glossy bevels during hero reveals—moving light across static sculpted form reads 10x more cinematic than spinning the object in flat light.
   - Keep backgrounds rich and controlled (deep charcoal `#090b10` or warm studio off-white `#f3f1ec` with soft floor falloff) so silhouette edges pop cleanly.
4. **3D Kinetic Typography & Logo Stings**
   - Extrude 3D type (`Text3D` / `ExtrudeGeometry`) with crisp micro-bevels (`bevelThickness: 0.02, bevelSize: 0.015, bevelSegments: 4`) so specular rim highlights catch every letter edge.
   - Pair 3D hero subjects with razor-sharp 2D HUD/title layers on top when readability matters; reserve extruded 3D text for bold 1–3 word hero headlines or logos.

## Production Workflow

1. **Shot List & Beat Sheet (Before Coding)**
   - Break the film into 3–6 crisp shots totaling the target duration (e.g., 10s–30s at 30fps or 60fps):
     - **Beat 1 (Hook, 0–2s)**: Macro detail + traveling light sweep.
     - **Beat 2 (Reveal, 2–5s)**: Pull-back / crane reveal exposing full 3D silhouette.
     - **Beat 3 (Feature / Explode, 5–9s)**: Cut to side profile or exploded assembly + callout.
     - **Beat 4 (Lock-Up, 9–12s)**: Hero three-quarter settle + brand mark.
2. **Build Pure-Function Scene `renderAtTime(t)`**
   - In **Remotion**: read `const frame = useCurrentFrame(); const { fps } = useVideoConfig();` inside `<ThreeCanvas>` (`@remotion/three`) and compute all poses deterministically.
   - In **HyperFrames / HTML+GSAP**: attach all 3D updates to a paused master GSAP timeline (`master.seek(t)`) or expose `window.__seekTo(t)` that updates camera, lights, meshes, shaders, and calls `renderer.render(scene, camera)` synchronously.
3. **Preview Keyframes Before Full Render**
   - Capture 5–8 representative still frames (start, mid-transition, peak reveal, lock-up) and inspect them visually to verify framing, motion blur/pacing, lighting contrast, and text legibility before encoding the full MP4.
4. **Render Clean Delivery MP4**
   - Standard delivery: `1920x1080` (16:9) or `1080x1920` (9:16), `30fps` or `60fps`, H.264 (`-c:v libx264 -pix_fmt yuv420p -crf 18`), AAC audio if scored.

## Verification Checklist

- [ ] Seeking directly to any frame `N` yields identical output to sequential playback (verified deterministic).
- [ ] No camera clipping through geometry, no abrupt velocity snaps on cut-in/cut-out, and clean rule-of-thirds hero framing.
- [ ] Highlight bevels catch light cleanly without blown-out white clipping or muddy dark silhouettes.
- [ ] Final MP4 plays smoothly in standard players (`yuv420p`), matches target duration/FPS, and has zero dropped/blank frames.
