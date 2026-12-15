---
name: manim
description: >-
  Create mathematical animations, function plots, calculus explainers, geometry, and formula
  transitions using Manim Community Edition (Python). Use this skill whenever the user asks to
  generate math animations, visualize calculus, functions, limits, asymptotes, coordinate systems,
  geometry, or export mathematical video clips.
---

# Manim Mathematical Animation Engine

Manim (Mathematical Animation Engine) is an open-source animation engine designed for programmatic, precise mathematical video production (popularized by 3Blue1Brown and maintained by Manim Community).

## Quick Start & Execution

To render a scene:
```bash
python -m manim -ql <scene_file.py> <SceneClassName>
```

### Common Quality Flags:
- `-ql`: Low quality (480p, 15 fps) - fast rendering for iteration
- `-qm`: Medium quality (720p, 30 fps)
- `-qh`: High quality (1080p, 60 fps) - production quality
- `-qk`: 4K quality (2160p, 60 fps)
- `-s`: Output only the last frame as an image (PNG)
- `--format=mp4`: Force mp4 output
- `-o <output_filename.mp4>`: Specify output filename

## Key Building Blocks

### 1. Basic Scene Structure
```python
from manim import *

class MyMathScene(Scene):
    def construct(self):
        # 1. Setup coordinate systems, titles, or shapes
        title = Title("Calculus: Horizontal & Vertical Asymptotes")
        self.play(Write(title))
        
        # 2. Add axes and graphs
        axes = Axes(
            x_range=[-4, 4, 1],
            y_range=[-4, 4, 1],
            axis_config={"color": BLUE},
        )
        self.play(Create(axes))
        
        # 3. Animate functions and labels
        graph = axes.plot(lambda x: 1 / x, x_range=[0.25, 3.8], color=YELLOW)
        self.play(Create(graph), run_time=2)
        self.wait(1)
```

### 2. Plotting Functions and Asymptotes
- Use `axes.plot(f, x_range=[a, b], discontinuities=[d])` to plot smooth curves.
- For rational functions with asymptotes (e.g. $1/x$), separate the intervals or use `discontinuities` to avoid connecting vertical leaps.
- Draw dashed lines for asymptotes using `DashedLine`:
  ```python
  vert_asymptote = DashedLine(
      axes.c2p(x_val, y_min),
      axes.c2p(x_val, y_max),
      color=RED,
      stroke_width=3
  )
  ```
- Add LaTeX math labels using `MathTex(r"f(x) = \frac{1}{x}")` or `Text("Label")` when LaTeX compiler is not present. Note: `Text` with unicode symbols always renders safely without external TeX dependencies.

### 3. Core Animations
- `Write(text_or_tex)`: Handwriting or typewriter effect
- `FadeIn(mobject)`, `FadeOut(mobject)`: Smooth opacity transitions
- `Create(graph_or_shape)`: Tracing out a line, shape, or curve
- `Transform(mobj1, mobj2)`: Morphing one object into another
- `Indicate(mobj)`: Highlight with a brief pulse/glow
- `self.play(..., run_time=seconds)`: Controls animation pacing
- `self.wait(seconds)`: Pauses on screen for viewer comprehension

## Production Checklist
1. Keep text within safe title bounds (margin around 0.5 to 1 unit from edges).
2. Use high-contrast color palettes: `YELLOW`, `TEAL`, `BLUE_C`, `RED_C`, `WHITE`, `GOLD`.
3. Check for division by zero in lambdas.
4. Render first with `-ql` to verify layout and timing before high-resolution export.
