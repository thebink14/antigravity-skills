# 3D Camera Choreography & Deterministic Motion Reference

## 1. Shot Grammar for 15s Product / Brand Reveal

| Shot | Time | Camera Move | Lens (FOV) | Lighting Beat |
| :--- | :--- | :--- | :--- | :--- |
| 1. Macro Hook | `0.0s – 2.5s` | Slow dolly-right across bevel edge | `28°` (telephoto) | Strip light sweeps left-to-right |
| 2. Hero Reveal | `2.5s – 6.0s` | Crane up + pull-back to 3/4 hero | `36°` | Key ramps `0.4 -> 1.8`, rim holds |
| 3. Feature Beat | `6.0s – 10.5s` | Tight orbit (`-25° -> +20°`) + part explode | `34°` | Soft cool fill lifts inner detail |
| 4. End Lock-Up | `10.5s – 15.0s` | Gentle damped drift-in (2% push) | `38°` | Stable studio balance + title fade |

## 2. Deterministic Easing & Segment Helpers

```ts
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v))

export const range01 = (t: number, start: number, end: number) =>
  clamp01((t - start) / Math.max(end - start, 1e-6))

// Smooth filmic ease-out (snappy start, weighted settle)
export const easeOutExpo = (x: number) => (x === 1 ? 1 : 1 - Math.pow(2, -10 * x))

// Smooth S-curve for camera orbits & cranes
export const easeInOutCubic = (x: number) =>
  x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2

// Seeded PRNG (Mulberry32) for deterministic particles/scatter
export function mulberry32(seed: number) {
  let a = seed >>> 0
  return () => {
    a |= 0
    a = (a + 0x6d2b79f5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}
```

## 3. Dual-Spline Camera Rig (Position + LookAt)

```ts
import * as THREE from 'three'

export function createCameraShot(
  posPoints: THREE.Vector3[],
  targetPoints: THREE.Vector3[]
) {
  const posCurve = new THREE.CatmullRomCurve3(posPoints, false, 'centripetal', 0.5)
  const targetCurve = new THREE.CatmullRomCurve3(targetPoints, false, 'centripetal', 0.5)
  const tmpPos = new THREE.Vector3()
  const tmpTarget = new THREE.Vector3()

  return (camera: THREE.PerspectiveCamera, progress: number) => {
    const p = clamp01(progress)
    posCurve.getPointAt(p, tmpPos)
    targetCurve.getPointAt(p, tmpTarget)
    camera.position.copy(tmpPos)
    camera.lookAt(tmpTarget)
  }
}
```

## 4. Animated Studio Light-Sweep

```ts
// Drive a traveling highlight strip across metallic/glossy surfaces from timeline time `t`
export function updateLightSweep(light: THREE.Object3D, t: number, start: number, end: number) {
  const p = easeInOutCubic(range01(t, start, end))
  light.position.set(THREE.MathUtils.lerp(-5.5, 5.5, p), 3.2, 3.8)
  light.lookAt(0, 0.5, 0)
}
```
