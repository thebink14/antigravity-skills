# GLB / glTF Inspection & Optimization Pipeline

## 1. Quick Audit (Node CLI)

```bash
# Inspect mesh count, triangles, materials, texture sizes, and extensions
npx @gltf-transform/cli inspect input.glb
```

## 2. Production Web Optimization (One-Pass Pipeline)

```bash
# Standard Draco + WebP pipeline (best universal size reduction)
npx @gltf-transform/cli optimize input.glb output.glb \
  --compress draco \
  --texture-compress webp \
  --texture-size 1024

# Meshopt alternative (faster decompression, ideal for animated/skinned meshes)
npx @gltf-transform/cli optimize input.glb output-meshopt.glb \
  --compress meshopt \
  --texture-compress webp \
  --texture-size 1024
```

## 3. Auto-Center & Ground Normalization (Three.js)

```ts
import * as THREE from 'three'

export function normalizeProductModel(root: THREE.Object3D, targetSize = 2.0) {
  const box = new THREE.Box3().setFromObject(root)
  const size = new THREE.Vector3()
  const center = new THREE.Vector3()
  box.getSize(size)
  box.getCenter(center)

  const maxDim = Math.max(size.x, size.y, size.z) || 1
  const scale = targetSize / maxDim
  root.scale.setScalar(scale)

  // Recompute after scaling so bottom sits cleanly at Y = 0
  root.updateMatrixWorld(true)
  const scaledBox = new THREE.Box3().setFromObject(root)
  const scaledCenter = new THREE.Vector3()
  scaledBox.getCenter(scaledCenter)

  root.position.x -= scaledCenter.x
  root.position.z -= scaledCenter.z
  root.position.y -= scaledBox.min.y
}
```

## 4. Material Preset Recipes (`MeshPhysicalMaterial`)

| Finish | `roughness` | `metalness` | Extra Properties |
| :--- | :--- | :--- | :--- |
| Anodized Aluminum | `0.28` | `0.88` | subtle roughness map |
| Matte Soft-Touch Polymer | `0.62` | `0.0` | `clearcoat: 0.05` |
| Automotive Gloss Paint | `0.18` | `0.35` | `clearcoat: 1.0`, `clearcoatRoughness: 0.06` |
| Brushed Titanium | `0.34` | `0.92` | `anisotropy: 0.6` |
| Optical Glass | `0.04` | `0.0` | `transmission: 0.95`, `ior: 1.5`, `thickness: 0.4` |
