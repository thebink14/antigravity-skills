---
name: remotion
description: >-
  Create programmatic, React-based video compositions, animated graphics, and dynamic motion
  using Remotion. Use this skill when the user asks to build videos with React, manage frame-based
  timelines, compose sequences, animate components with spring/interpolate, and render videos via
  the Remotion CLI.
---

# Remotion: Programmatic Video in React

Remotion allows developers to write videos programmatically using standard React components, CSS/Tailwind, WebGL, Canvas, and browser APIs, rendered frame-by-frame via headless Chromium.

## Core Concepts & Structure

A standard Remotion project consists of:
1. **Root (`src/Root.tsx`)**: Declares `Composition` components specifying `id`, `component`, `durationInFrames`, `fps`, `width`, and `height`.
2. **Composition Component (`src/MyVideo.tsx`)**: React component representing the video frame at any given time.
3. **Timeline & Hooks**:
   - `useCurrentFrame()`: Returns the integer frame number being currently rendered.
   - `useVideoConfig()`: Returns `{ fps, durationInFrames, width, height }`.
   - `interpolate(frame, inputRange, outputRange, options)`: Maps linear frame progressions to values (opacity, transform, color).
   - `spring({ frame, fps, config })`: Realistic physics-based spring transitions.
   - `<Sequence from={f} durationInFrames={d}>`: Localizes child frames and isolates timeline segments.
   - `<AbsoluteFill>`: CSS utility container with `position: absolute; inset: 0`.

## Quick CLI Reference

```bash
# Render a composition to MP4
npx -p @remotion/cli remotion render src/index.ts <CompositionId> out/video.mp4

# Render a still image (PNG/JPEG)
npx -p @remotion/cli remotion still src/index.ts <CompositionId> out/still.png --frame=60

# Preview in interactive studio
npx -p @remotion/cli remotion studio src/index.ts
```

## Example Composition

```tsx
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export const IntroComposition = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleScale = spring({
    frame,
    fps,
    config: { damping: 12, mass: 0.5 },
  });

  const opacity = interpolate(frame, [0, 20], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0f172a',
        justifyContent: 'center',
        alignItems: 'center',
        color: '#f8fafc',
        fontFamily: 'sans-serif',
      }}
    >
      <div
        style={{
          transform: `scale(${titleScale})`,
          opacity,
          textAlign: 'center',
        }}
      >
        <h1 style={{ fontSize: 72, margin: 0, color: '#38bdf8' }}>Remotion Motion</h1>
        <p style={{ fontSize: 28, color: '#94a3b8' }}>Programmatic Video with React</p>
      </div>
    </AbsoluteFill>
  );
};
```

## Best Practices
- **Deterministic Rendering**: Never use `Date.now()`, `Math.random()` without a fixed seed, or asynchronous network requests during rendering frames.
- **Box Sizing**: Always ensure standard box sizing (`* { box-sizing: border-box; }`).
- **Assets**: Reference local assets relative to `public/` using `staticFile('asset.png')`.
