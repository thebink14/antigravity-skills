# Production Three.js & R3F Patterns

## 1. Studio Canvas + Procedural Lightformer Rig

```tsx
import { Canvas } from '@react-three/fiber'
import { Environment, Lightformer, ContactShadows } from '@react-three/drei'
import * as THREE from 'three'

export function StudioCanvas({ children }: { children: React.ReactNode }) {
  return (
    <Canvas
      shadows
      dpr={[1, 2]}
      camera={{ position: [0, 1.4, 5.2], fov: 36, near: 0.1, far: 100 }}
      gl={{
        antialias: true,
        powerPreference: 'high-performance',
        toneMapping: THREE.ACESFilmicToneMapping,
        toneMappingExposure: 1.05,
      }}
    >
      <color attach="background" args={['#0d0f12']} />
      <fog attach="fog" args={['#0d0f12', 10, 26]} />

      <directionalLight
        position={[5, 8, 5]}
        intensity={1.8}
        castShadow
        shadow-mapSize={[1024, 1024]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
      />

      <Environment resolution={256} frames={1}>
        <Lightformer form="rect" intensity={2.5} position={[0, 5, -3]} scale={[10, 4, 1]} />
        <Lightformer form="circle" intensity={3} position={[-5, 2, 2]} scale={3} color="#a8c7ff" />
        <Lightformer form="ring" intensity={1.5} position={[5, 1, 3]} scale={4} color="#ffd8b5" />
      </Environment>

      {children}

      <ContactShadows position={[0, -0.8, 0]} opacity={0.45} scale={10} blur={2.4} far={3} />
    </Canvas>
  )
}
```

## 2. Frame-Rate-Independent Camera Parallax (Zero GC)

```tsx
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

const targetPos = new THREE.Vector3()

export function CameraRig() {
  useFrame((state, delta) => {
    const dt = Math.min(delta, 0.05)
    const k = 1 - Math.exp(-4 * dt)
    targetPos.set(state.pointer.x * 0.6, 1.4 + state.pointer.y * 0.3, 5.2)
    state.camera.position.lerp(targetPos, k)
    state.camera.lookAt(0, 0.2, 0)
  })
  return null
}
```

## 3. High-Performance InstancedMesh Pattern

```tsx
import { useMemo, useRef, useLayoutEffect } from 'react'
import * as THREE from 'three'

const dummy = new THREE.Object3D()

export function InstancedField({ count = 400 }: { count?: number }) {
  const meshRef = useRef<THREE.InstancedMesh>(null!)
  const seeds = useMemo(
    () => Array.from({ length: count }, (_, i) => ({
      x: ((i % 20) - 10) * 0.65,
      z: (Math.floor(i / 20) - 10) * 0.65,
      s: 0.4 + ((i * 37) % 10) * 0.08,
    })),
    [count]
  )

  useLayoutEffect(() => {
    seeds.forEach((p, i) => {
      dummy.position.set(p.x, 0, p.z)
      dummy.scale.set(0.3, p.s, 0.3)
      dummy.updateMatrix()
      meshRef.current.setMatrixAt(i, dummy.matrix)
    })
    meshRef.current.instanceMatrix.needsUpdate = true
  }, [seeds])

  return (
    <instancedMesh ref={meshRef} args={[undefined, undefined, count]} castShadow receiveShadow>
      <boxGeometry args={[1, 1, 1]} />
      <meshStandardMaterial color="#2a313c" roughness={0.35} metalness={0.6} />
    </instancedMesh>
  )
}
```

## 4. Scroll-Driven 3D Without React Re-Renders

Drive 3D state from a mutable ref updated by scroll listeners or GSAP `ScrollTrigger`:
- Store `scrollProgressRef.current = progress` (0 to 1) in a plain object/ref.
- Inside `useFrame`, interpolate camera path (`THREE.CatmullRomCurve3.getPointAt(t)`), mesh rotations, or shader uniforms from `scrollProgressRef.current`.
- Never call `setState` inside `onScroll` or `useFrame`.

## 5. Common Pitfalls & Fixes

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| Shadow acne / striping | Default `shadow.bias = 0` | Set `shadow.bias = -0.0004` and `shadow.normalBias = 0.02` |
| Washed-out / flat colors | Double gamma or missing tone mapping | Set `SRGBColorSpace` on albedo textures, `NoColorSpace` on normal/roughness/AO maps |
| Stutter on first scroll | Uncompiled shaders / lazy textures | Call `gl.compile(scene, camera)` or use `<Preload all />` |
| Mobile crash / white screen | Oversized textures or high MSAA + postprocessing | Cap `dpr={[1, 1.5]}`, compress textures (`<= 2K`), disable heavy AO on mobile |
