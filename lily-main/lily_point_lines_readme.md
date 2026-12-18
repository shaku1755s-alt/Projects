# Lily Point-Lines (WebGL & Python)

An interactive 3D lily plant rendered from hundreds of thousands of procedural points and thin lines against a black background.

This project includes the original single-file **WebGL** animation along with **Python** ports using **ModernGL** (GPU-accelerated, 60 FPS) and **Matplotlib** (static snapshot).

## What's in the Scene

- **Three fully bloomed lilies:** Six curved petals per flower arranged in two layers, with crimson-to-pink gradients, pale edges, dark speckles, and golden stamens.
- **One wilted lily:** Drooping petals with faded yellow-pink tones.
- **One flower bud:** A ribbed, closed bud transitioning from green to yellow.
- **Leaves & stems:** Procedurally curved stems connecting all flowers, the bud, and the leaves into a single plant.
- **Connecting lines & hairs:** Delicate horizontal depth lines and shimmering edge hairs around the petals.
- **Organic motion (WebGL & ModernGL):** Continuous breathing wobble, surface ripples, and fine grain shimmer via GLSL vertex shaders.

## Project Files

| File | Description |
| --- | --- |
| `lily.html` | Original self-contained WebGL animation (HTML/CSS/JS). |
| `lily_gl.py` | Python GPU port using **ModernGL + Pygame** (real-time 60 FPS animation). |
| `lily.py` | Python **Matplotlib** port (generates a static image `lily_python.png`). |
| `preview.png` | Preview render of the lily scene. |

## How to Run

### Option 1: Browser / WebGL (No setup required)
Double-click `lily.html` to open it in any modern browser with WebGL support.

If your browser restricts local files, start a local server in this folder:
```bash
python -m http.server 8000
```
Then visit `http://localhost:8000/lily.html`.

### Option 2: Python GPU Version (Animated 60 FPS)
1. Install the required libraries:
   ```bash
   pip install moderngl pygame numpy
   ```
2. Run the script:
   ```bash
   python lily_gl.py
   ```

### Option 3: Python Static Image (Matplotlib)
1. Install the required libraries:
   ```bash
   pip install numpy matplotlib
   ```
2. Run the script:
   ```bash
   python lily.py
   ```
This opens a figure window and saves `lily_python.png` in the project folder.

## Controls (WebGL & `lily_gl.py`)

| Input | Effect |
| --- | --- |
| Move the mouse | Gently rotates the 3D plant |
| `Space` | Pause / resume the animation |

## Customization

You can tweak the generated plant in `lily.html`, `lily_gl.py`, or `lily.py`:

- **Random seed:** Change `_s = 20261110` for a different petal and spot arrangement.
- **Colors:** Edit the RGB values (from `0.0` to `1.0`) in the `C` palette.
- **Flower positions & sizes:** Adjust the `F` / `flowers`, `wilt`, and `bud` entries in `buildScene()` / `build_scene()`.
- **Point density:** Change the point count `n` inside `addLily()` / `add_lily()`.
- **Motion & shimmer:** Edit the `flow()` function inside the vertex shader (`VS`).