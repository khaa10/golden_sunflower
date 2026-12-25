# Imperial Golden Sunflower Bouquet (OpenGL 3.3 Core — Silent Real-Time 3D)

Interactive 3D generative botanical sculpture in Python using hardware-accelerated **OpenGL 3.3 Core (`moderngl` + `glfw`)**.  
2,518 calligraphic phrases meaning **"I love you" / "Aku cinta kamu"** across **64 world languages** cascade smoothly along laminar Bézier streams from obsidian space to construct an origami bronze-gold bouquet of 7 multi-tiered golden sunflowers, satin bow ribbons, 26 emerald leaves, baby's breath micro-florets, and 3 articulated butterflies—leaving zero stray background text once assembled.

---

## 1. Environment & Stack Verified

- **Language**: Python `3.12.10` (compatible with Python `3.10+`)
- **Graphics API**: OpenGL `3.3 Core Profile` (4x MSAA HDR `RGBA16F` offscreen pipeline + quarter-res separable Gaussian bloom + ACES soft-shoulder camera anti-glare tone mapping)
- **Audio**: Completely silent (zero audio dependencies)
- **Tested Hardware**: NVIDIA GeForce MX230 (`1920x1080` at ~94 FPS unthrottled / 60 FPS VSync)

### Python Dependencies (`requirements.txt`)

| Package | Verified Version | Purpose |
| :--- | :--- | :--- |
| `moderngl` | `5.13.0` | OpenGL 3.3 Core shaders, VAOs, 4x MSAA FBOs, bloom & tone mapping |
| `glfw` | `2.11.1` | Native OS desktop window, VSync timing, mouse orbit/zoom & hotkeys |
| `glcontext` | `3.3.0` | OpenGL context backend required by `moderngl` |
| `numpy` | `1.26.4` | Zero-allocation `float32` matrix math and geometry buffer packing |
| `pillow` | `12.3.0` | Procedural `2048x1024` 64-language typography atlas generation & PNG snapshots |
| `opencv-python` | `4.11.0.86` | Optional (`try/except` guarded; not required for interactive playback) |

### System Fonts (Windows & Cross-Platform Fallback)

`golden_sunflower.py` builds the 64-language glyph atlas dynamically from system TrueType/Collection fonts:
- **Latin / Cyrillic / Greek / Diacritics**: `segoeuib.ttf`, `consolab.ttf`, `arialbd.ttf` (`C:\Windows\Fonts\`)
- **Chinese (Simplified)**: `msyhbd.ttc` / `msyh.ttc`
- **Japanese**: `YuGothB.ttc` / `YuGothM.ttc`
- **Korean**: `malgunbd.ttf` / `malgun.ttf`
- On Linux/macOS (if those Windows font paths are absent), it gracefully falls back to Pillow's default font—for best CJK/Unicode rendering on non-Windows OS, add paths such as `NotoSansCJK` inside `_resolve_font_path()`.

---

## 2. Quick Setup & Run

```powershell
# 1. Create and activate a virtual environment (recommended)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install exact dependencies
pip install -r requirements.txt

# 3. Launch the interactive 3D OpenGL window
python golden_sunflower.py
```

### Headless / CLI PNG Snapshot Mode

Render a high-resolution PNG frame offscreen without showing a desktop window:

```powershell
python golden_sunflower.py --snapshot --time 10.5 --preset 0 --width 1920 --height 1080 --out-dir .
```

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--snapshot` | `False` | Render offscreen to `sunflower_t<time>.png` and exit |
| `--time` | `10.5` | Simulation timestamp in seconds (`0.0..8.8` converges, `>=9.0` settled) |
| `--preset` | `0` | Camera preset index (`0` = Full Bouquet, `1` = Macro Closeup, `2` = Crown, `3` = Side) |
| `--width` / `--height` | `1920` / `1080` | Output resolution in `--snapshot` mode |
| `--out-dir` | Script directory | Output directory for saved PNG |

---

## 3. Interactive Controls

- **Left Mouse Drag**: Orbit camera 360° smoothly
- **Mouse Scroll Wheel**: Zoom in / out
- **Left Mouse Click**: Trigger soft golden shimmer wave across words
- **`Space`**: Pause / Resume animation
- **`R`**: Replay word convergence animation from `t = 0.0s`
- **`1` – `4`**: Camera presets (1: Full Bouquet, 2: Macro Petals & 64-Language Calligraphy, 3: Crown Top-Down, 4: Origami Side Profile)
- **`F`**: Toggle borderless fullscreen
- **`Esc`**: Exit fullscreen or close window

---

## 4. Architecture Notes (For AI Assistants / Contributors)

- **Single-file self-contained engine**: Everything lives in `golden_sunflower.py`.
- **`WORLD_LOVE_PHRASES` & `build_love_words_atlas()`**: Generates an `8x8` tile atlas (`256x128` px per phrase) containing all 64 languages.
- **`build_smooth_bouquet()`**: Procedurally generates indexed triangle meshes (`vbo_mesh` / `ibo_mesh` — 55,568 triangles across sunflower Fibonacci domes, 2-tier sculpted ray petals, origami pleated cone wrap, belt/knot/ribbon bow, 26 serrated emerald leaves, gypsophila florets, and 3 articulated butterfly bodies/wings) alongside 2,518 instanced word billboards (`vbo_words`).
- **4-Pass GPU Pipeline (`GoldenSunflowerApp.render_frame`)**:
  1. **4x MSAA HDR Scene (`fbo_msaa`)**: Matte dark vignette background (`BG_FS`), sculpted 3D silk meshes (`MESH_VS`/`MESH_FS`), and converged 64-language typography (`LOVE_VS`/`LOVE_FS`).
  2. **MSAA Resolve (`fbo_hdr`)**: Resolves multisample HDR buffer.
  3. **Quarter-Res Velvet Bloom (`BLUR_FS` -> `fbo_b2`/`fbo_b1`)**: Two-pass separable 9-tap Gaussian bloom.
  4. **Anti-Glare Tone Map (`COMP_FS`)**: Combines HDR + bloom with soft-shoulder shoulder compression + ACES filmic curve (`* 0.65`) and gamma `1/2.2`, preserving obsidian black `[9, 9, 11]` and capping peak brightness `<= 210/255` for glare-free camera filming.

### Troubleshooting

- **`Failed to create OpenGL 3.3 Core window`**: Update GPU drivers (Intel/AMD/NVIDIA) or verify desktop session supports OpenGL 3.3+.
- **Headless Linux server without display**: `glfw` requires an X11/Wayland/Xvfb or EGL context; interactive mode requires a display server.
