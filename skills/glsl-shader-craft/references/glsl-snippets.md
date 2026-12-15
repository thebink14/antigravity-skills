# GLSL Reusable Building Blocks

## 1. Cosine Color Palette (Inigo Quilez)

```glsl
vec3 cosinePalette(float t, vec3 a, vec3 b, vec3 c, vec3 d) {
  return a + b * cos(6.2831853 * (c * t + d));
}
// Iridescent example:
// cosinePalette(fresnel + uTime * 0.15, vec3(0.5), vec3(0.5), vec3(1.0), vec3(0.0, 0.33, 0.67))
```

## 2. Physically-Inspired Fresnel + Rim Glow

```glsl
// Vertex:
// vWorldPos = (modelMatrix * vec4(position, 1.0)).xyz;
// vWorldNormal = normalize(mat3(modelMatrix) * normal);

vec3 N = normalize(vWorldNormal);
vec3 V = normalize(cameraPosition - vWorldPos);
float fresnel = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.0);
```

## 3. Anti-Aliased Procedural Grid (Zero Aliasing)

```glsl
float aaGrid(vec2 uv, float scale, float thickness) {
  vec2 coord = uv * scale;
  vec2 grid = abs(fract(coord - 0.5) - 0.5) / fwidth(coord);
  float line = min(grid.x, grid.y);
  return 1.0 - min(line / thickness, 1.0);
}
```

## 4. Fast 3D Value Noise & Domain-Warped FBM

```glsl
float hash31(vec3 p) {
  p = fract(p * 0.1031);
  p += dot(p, p.yzx + 33.33);
  return fract((p.x + p.y) * p.z);
}

float noise3D(vec3 p) {
  vec3 i = floor(p);
  vec3 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(mix(hash31(i), hash31(i + vec3(1,0,0)), f.x),
        mix(hash31(i + vec3(0,1,0)), hash31(i + vec3(1,1,0)), f.x), f.y),
    mix(mix(hash31(i + vec3(0,0,1)), hash31(i + vec3(1,0,1)), f.x),
        mix(hash31(i + vec3(0,1,1)), hash31(i + vec3(1,1,1)), f.x), f.y),
    f.z
  );
}

float fbm(vec3 p) {
  float v = 0.0;
  float amp = 0.5;
  for (int i = 0; i < 4; i++) {
    v += amp * noise3D(p);
    p = p * 2.03 + vec3(17.1, 31.7, 11.3);
    amp *= 0.5;
  }
  return v;
}
```

## 5. Smooth-Min for Organic SDF Blending

```glsl
float smin(float a, float b, float k) {
  float h = max(k - abs(a - b), 0.0) / k;
  return min(a, b) - h * h * k * 0.25;
}
```

## 6. Three.js Tone-Mapped Fragment Epilogue

```glsl
gl_FragColor = vec4(color, alpha);
#include <tonemapping_fragment>
#include <colorspace_fragment>
```

## 7. Gradient Dithering (Eliminate 8-bit Banding)

```glsl
float dither = (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
color += dither;
```
