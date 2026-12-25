#!/usr/bin/env python3
"""
Imperial Golden Sunflower Bouquet — Ultra-Smooth OpenGL 3.3 GPU Edition (Silent).

Unified Architecture:
- Every converging particle in the scene IS a crisp "I love you / Aku cinta kamu"
  word across 64 world languages (`WORLD_LOVE_PHRASES`).
- 0.0s .. 8.8s: Laminar streams of glowing 64-language words glide smoothly down from
  outer dark space into the bouquet collar, origami kraft-gold wrap, emerald leaves,
  Fibonacci spiral sunflower cores, golden ray petals, satin bow, and morpho wings.
- Smooth anti-aliased 3D sculpted silk meshes (4x MSAA) materialize organically inside
  the arriving word streams so the finished flowers have silky continuous petals
  visibly woven with multi-language love typography on a matte dark-flat background.
- t >= 9.0s: Zero scattered stray text remains on screen — only the finished bouquet
  woven from words and its 3D butterflies gently swaying at rock-solid 60 FPS VSync.

Controls:
    Left Drag   : Orbit 360 deg
    Scroll      : Zoom in / out
    Left Click  : Soft golden shimmer wave across bouquet
    Space       : Pause / Resume
    R           : Replay convergence from t=0
    1 - 4       : Camera presets (Full Bouquet, Close-up Petals/Words, Crown, Side)
    F           : Fullscreen
    Esc         : Exit Fullscreen / Quit
"""

from __future__ import annotations

import argparse
import math
import os
import time
from typing import Optional

import glfw
import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

try:
    import cv2
except Exception:
    cv2 = None


# ---------------------------------------------------------------------------
# 64 "Aku Cinta Kamu" / "I Love You" Expressions Across All Continents
# ---------------------------------------------------------------------------
WORLD_LOVE_PHRASES: list[tuple[str, str]] = [
    ("Aku cinta kamu", "latin"),         # 0  Indonesia
    ("I love you", "latin"),             # 1  English
    ("Te amo", "latin"),                 # 2  Spanish
    ("Je t'aime", "latin"),              # 3  French
    ("Ti amo", "latin"),                 # 4  Italian
    ("Ich liebe dich", "latin"),         # 5  German
    ("Eu te amo", "latin"),              # 6  Portuguese
    ("Ik hou van jou", "latin"),         # 7  Dutch
    ("我爱你", "zh"),                     # 8  Mandarin Chinese
    ("愛してる", "ja"),                   # 9  Japanese
    ("사랑해", "ko"),                     # 10 Korean
    ("Я люблю тебя", "ui"),              # 11 Russian
    ("Σ' αγαπώ", "ui"),                  # 12 Greek
    ("Ana uhibbuka", "latin"),           # 13 Arabic
    ("Seni seviyorum", "latin"),         # 14 Turkish
    ("Anh yêu em", "ui"),                # 15 Vietnamese
    ("Phom rak khun", "latin"),          # 16 Thai
    ("Mahal kita", "latin"),             # 17 Filipino
    ("Kulo tresno", "latin"),            # 18 Javanese
    ("Abdi bogoh", "latin"),             # 19 Sundanese
    ("Saya cinta awak", "latin"),        # 20 Malay
    ("Jag älskar dig", "ui"),            # 21 Swedish
    ("Jeg elsker dig", "latin"),         # 22 Danish
    ("Jeg elsker deg", "latin"),         # 23 Norwegian
    ("Minä rakastan", "ui"),             # 24 Finnish
    ("Ég elska þig", "ui"),              # 25 Icelandic
    ("Kocham cię", "ui"),                # 26 Polish
    ("Miluji tě", "ui"),                 # 27 Czech
    ("Ľúbim ťa", "ui"),                  # 28 Slovak
    ("Szeretlek", "latin"),              # 29 Hungarian
    ("Te iubesc", "latin"),              # 30 Romanian
    ("Volim te", "latin"),               # 31 Croatian / Serbian
    ("Я тебе кохаю", "ui"),              # 32 Ukrainian
    ("Обичам те", "ui"),                 # 33 Bulgarian
    ("Nakupenda", "latin"),              # 34 Swahili
    ("Ngiyakuthanda", "latin"),          # 35 Zulu
    ("Ke a go rata", "latin"),           # 36 Setswana
    ("Mo nifẹ rẹ", "ui"),                # 37 Yoruba
    ("Aloha wau ia oe", "latin"),        # 38 Hawaiian
    ("Aroha ahau", "latin"),             # 39 Maori
    ("Main tumse pyaar", "latin"),      # 40 Hindi / Urdu
    ("Ami tomay bhalobashi", "latin"),   # 41 Bengali
    ("Nan unnai kadhalen", "latin"),     # 42 Tamil
    ("Dooset daram", "latin"),           # 43 Persian
    ("Ani ohev otach", "latin"),         # 44 Hebrew
    ("T'estimo", "latin"),               # 45 Catalan
    ("Maite zaitut", "latin"),           # 46 Basque
    ("Grá agam duit", "ui"),             # 47 Irish
    ("Rwy'n dy garu di", "latin"),       # 48 Welsh
    ("Ma armastan sind", "latin"),       # 49 Estonian
    ("Es tevi mīlu", "ui"),              # 50 Latvian
    ("Aš tave myliu", "ui"),             # 51 Lithuanian
    ("Inħobbok", "ui"),                  # 52 Maltese
    ("Mwen renmen ou", "latin"),         # 53 Haitian Creole
    ("Ou te alofa", "latin"),            # 54 Samoan
    ("Mi amas vin", "latin"),            # 55 Esperanto
    ("Unë të dua", "ui"),                # 56 Albanian
    ("Miqvarxar", "latin"),              # 57 Georgian
    ("Yes qez sirum", "latin"),          # 58 Armenian
    ("Ina son ki", "latin"),             # 59 Hausa
    ("Te quiero", "latin"),              # 60 Spanish (affection)
    ("Ti voglio bene", "latin"),         # 61 Italian (affection)
    ("Ngo oi nei", "latin"),             # 62 Cantonese
    ("Tôi yêu bạn", "ui"),               # 63 Vietnamese (formal)
]


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = clamp((x - e0) / max(e1 - e0, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def normalize3(v: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-6 else np.array([0.0, 1.0, 0.0], dtype=np.float32)


def rot_x_mat(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, s], [0.0, -s, c]], dtype=np.float32)


def rot_y_mat(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0.0, -s], [0.0, 1.0, 0.0], [s, 0.0, c]], dtype=np.float32)


def rot_z_mat(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)


def fill_perspective(out: np.ndarray, fovy_rad: float, aspect: float, near: float, far: float) -> None:
    out.fill(0.0)
    f = 1.0 / math.tan(fovy_rad * 0.5)
    nf = 1.0 / (near - far)
    out[0, 0] = f / max(aspect, 1e-4)
    out[1, 1] = f
    out[2, 2] = (far + near) * nf
    out[2, 3] = -1.0
    out[3, 2] = (2.0 * far * near) * nf


def fill_look_at(out: np.ndarray, eye: np.ndarray, target: np.ndarray, up: np.ndarray) -> None:
    z = normalize3(eye - target)
    x = normalize3(np.cross(up, z))
    y = np.cross(z, x)
    out[:] = np.eye(4, dtype=np.float32)
    out[0, :3] = x
    out[1, :3] = y
    out[2, :3] = z
    out[0, 3] = -float(np.dot(x, eye))
    out[1, 3] = -float(np.dot(y, eye))
    out[2, 3] = -float(np.dot(z, eye))
    out[:] = out.T


# ---------------------------------------------------------------------------
# High-DPI 64-Language Love Typography Atlas (Pillow)
# ---------------------------------------------------------------------------
def _resolve_font_path(kind: str) -> Optional[str]:
    paths = {
        "latin": [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
        "ui": [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
        "zh": [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"],
        "ja": [r"C:\Windows\Fonts\YuGothB.ttc", r"C:\Windows\Fonts\YuGothM.ttc", r"C:\Windows\Fonts\msyhbd.ttc"],
        "ko": [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\malgun.ttf"],
    }
    for fp in paths.get(kind, paths["ui"]):
        if os.path.exists(fp):
            return fp
    return None


def _load_font(kind: str, px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fp = _resolve_font_path(kind)
    if fp:
        try:
            return ImageFont.truetype(fp, px)
        except Exception:
            pass
    return ImageFont.load_default()


def build_love_words_atlas() -> bytes:
    """2048x1024 RGBA crisp atlas (8x8 grid of 256x128 tiles) for all 64 languages."""
    cols, rows = 8, 8
    cw, ch = 256, 128
    w_tot, h_tot = cols * cw, rows * ch
    mask_l = Image.new("L", (w_tot, h_tot), 0)
    draw = ImageDraw.Draw(mask_l)
    font_cache: dict[tuple[str, int], ImageFont.ImageFont] = {}

    def get_f(kind: str, sz: int) -> ImageFont.ImageFont:
        key = (kind, sz)
        if key not in font_cache:
            font_cache[key] = _load_font(kind, sz)
        return font_cache[key]

    for i, (phrase, fkind) in enumerate(WORLD_LOVE_PHRASES[:64]):
        col, row = i % cols, i // cols
        px = 54 if fkind in ("zh", "ja", "ko") else 40
        fnt = get_f(fkind, px)
        bb = draw.textbbox((0, 0), phrase, font=fnt)
        while ((bb[2] - bb[0]) > cw * 0.88 or (bb[3] - bb[1]) > ch * 0.74) and px > 14:
            px -= 2
            fnt = get_f(fkind, px)
            bb = draw.textbbox((0, 0), phrase, font=fnt)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        cx = col * cw + cw * 0.5
        cy = row * ch + ch * 0.5
        draw.text((cx - tw * 0.5 - bb[0], cy - th * 0.5 - bb[1]), phrase, fill=255, font=fnt)

    halo = mask_l.filter(ImageFilter.GaussianBlur(radius=1.4))
    s_arr = np.asarray(mask_l, dtype=np.uint8)
    h_arr = np.asarray(halo, dtype=np.uint8)
    rgba = np.zeros((h_tot, w_tot, 4), dtype=np.uint8)
    rgba[..., 0] = s_arr
    rgba[..., 1] = h_arr
    rgba[..., 2] = s_arr
    rgba[..., 3] = np.maximum(s_arr, (h_arr * 0.50).astype(np.uint8))
    return rgba.tobytes()


# ---------------------------------------------------------------------------
# Smooth 3D Sculptural Silk Mesh & Word-Convergence Evaluators
# ---------------------------------------------------------------------------
def _eval_sunflower_petal(u: float, v: float, width: float, length: float, arch: float) -> tuple[np.ndarray, np.ndarray]:
    v_safe = clamp(v, 0.05, 0.95)

    def pt(uu: float, vv: float) -> np.ndarray:
        # Full organic lanceolate sunflower petal silhouette with gently rounded tapered tip
        w_prof = math.sin(math.pi * (max(vv, 1e-4) ** 0.44)) * ((1.0 - vv) ** 0.16 + 0.12)
        px = uu * width * w_prof
        py = vv * length
        # Silky center keel + subtle concave spoon curvature + gentle longitudinal groove
        rib = -abs(uu) * 0.020 * math.sin(math.pi * vv) + 0.004 * math.cos(uu * 9.0) * math.sin(math.pi * vv)
        pz = -(uu * uu) * 0.046 * math.sin(math.pi * vv) + rib + arch * (vv * vv) - 0.042 * math.sin(math.pi * vv)
        return np.array([px, py, pz], dtype=np.float32)

    p = pt(u, v)
    pr = pt(u, v_safe)
    eps = 0.022
    du = (pr - pt(u - eps, v_safe)) if u > 0.94 else (pt(u + eps, v_safe) - pr)
    dv = pt(u, min(0.99, v_safe + eps)) - pr
    cr = np.cross(du, dv)
    n = normalize3(cr) if float(np.linalg.norm(cr)) > 1e-6 else np.array([0.0, 0.0, 1.0], dtype=np.float32)
    return p, n


def _eval_leaf_point(u: float, v: float, width: float, length: float) -> tuple[np.ndarray, np.ndarray]:
    v_safe = clamp(v, 0.05, 0.95)

    def pt(uu: float, vv: float) -> np.ndarray:
        serration = 1.0 + 0.065 * math.sin(vv * math.pi * 8.0) * smoothstep(0.2, 0.85, vv)
        w_prof = (max(vv, 1e-4) ** 0.45) * math.sin(math.pi * (0.12 + 0.82 * vv)) * serration
        px = uu * width * w_prof
        py = vv * length
        pz = -(uu * uu) * 0.08 * math.sin(math.pi * vv) + 0.16 * (vv * vv) + 0.04 * math.sin(math.pi * vv)
        return np.array([px, py, pz], dtype=np.float32)

    p = pt(u, v)
    pr = pt(u, v_safe)
    eps = 0.024
    du = (pr - pt(u - eps, v_safe)) if u > 0.94 else (pt(u + eps, v_safe) - pr)
    dv = pt(u, min(0.99, v_safe + eps)) - pr
    cr = np.cross(du, dv)
    n = normalize3(cr) if float(np.linalg.norm(cr)) > 1e-6 else np.array([0.0, 0.0, 1.0], dtype=np.float32)
    return p, n


def _eval_wrap_pos_norm(v: float, a: float) -> tuple[np.ndarray, np.ndarray]:
    def wpt(vv: float, aa: float) -> np.ndarray:
        y = lerp(-0.55, 2.62, vv)
        if vv < 0.34:
            base_r = lerp(0.56, 0.20, smoothstep(0.0, 0.34, vv))
        else:
            t_up = (vv - 0.34) / 0.66
            base_r = lerp(0.20, 2.04, t_up ** 1.18)
        pleat = 0.092 * math.sin(aa * 14.0 + vv * 2.2) * smoothstep(0.28, 0.96, vv)
        back_lift = max(0.0, -math.sin(aa)) * 0.85 * smoothstep(0.32, 1.0, vv)
        front_dip = max(0.0, math.sin(aa)) * 0.32 * smoothstep(0.45, 1.0, vv)
        rr = base_r + pleat
        return np.array([math.cos(aa) * rr, y + back_lift - front_dip, math.sin(aa) * rr * 0.68], dtype=np.float32)

    p = wpt(v, a)
    ev, ea = 0.015, 0.025
    dv = wpt(min(1.0, v + ev), a) - wpt(max(0.0, v - ev), a)
    da = wpt(v, a + ea) - wpt(v, a - ea)
    cr = np.cross(da, dv)
    n = normalize3(cr) if float(np.linalg.norm(cr)) > 1e-6 else np.array([math.cos(a), 0.25, math.sin(a)], dtype=np.float32)
    return p, n


class UnifiedBouquetBuilder:
    def __init__(self, seed: int = 20261226) -> None:
        self.rng = np.random.default_rng(seed)
        # Mesh vertex format (20 floats):
        # pos(3), norm(3), center(3), meta[m0,m1,delay,v](4), col(3), extra[kind, headIdx, yaw, pitch](4)
        # kind: 0=sun_disc, 1=sun_petal, 2=wrap, 3=bow, 4=leaf, 5=butterfly
        self.mesh_verts: list[float] = []
        self.mesh_indices: list[int] = []
        # Unified Love-Word Instance format (20 floats):
        # startPos(3), targetPos(3), norm(3), meta[m0,m1,delay,v](4), col(3), extra[kind, headIdx, phraseId, lum](4)
        # + timing[tStart, tArrive, scaleStart, scaleEnd](4) -> Total 24 floats cleanly packed!
        self.words: list[tuple] = []

    def push_mesh_grid(
        self,
        rows: int,
        cols: int,
        eval_fn,
        center: tuple[float, float, float],
        meta_fn,
        col_fn,
        kind: float,
        head_idx: float,
        yaw: float,
        pitch: float,
    ) -> None:
        grid = []
        for r in range(rows + 1):
            v = r / rows
            row = []
            for c in range(cols + 1):
                u = (c / cols) * 2.0 - 1.0
                pos, nrm = eval_fn(u, v)
                m0, m1, delay, mv = meta_fn(u, v)
                cr, cg, cb = col_fn(u, v)
                vi = len(self.mesh_verts) // 20
                self.mesh_verts.extend([
                    float(pos[0]), float(pos[1]), float(pos[2]),
                    float(nrm[0]), float(nrm[1]), float(nrm[2]),
                    float(center[0]), float(center[1]), float(center[2]),
                    float(m0), float(m1), float(delay), float(mv),
                    float(cr), float(cg), float(cb),
                    float(kind), float(head_idx), float(yaw), float(pitch),
                ])
                row.append(vi)
            grid.append(row)
        for r in range(rows):
            for c in range(cols):
                a, b, d, e = grid[r][c], grid[r][c + 1], grid[r + 1][c], grid[r + 1][c + 1]
                self.mesh_indices.extend([a, b, d, b, e, d])

    def push_word(
        self,
        start_pos: tuple[float, float, float],
        tgt_pos: tuple[float, float, float],
        norm: tuple[float, float, float],
        meta: tuple[float, float, float, float],
        col: tuple[float, float, float],
        kind: float,
        head_idx: float,
        phrase_id: int,
        lum: float,
        t_start: float,
        t_arrive: float,
        scale_start: float,
        scale_end: float,
    ) -> None:
        self.words.append((
            float(start_pos[0]), float(start_pos[1]), float(start_pos[2]),
            float(tgt_pos[0]), float(tgt_pos[1]), float(tgt_pos[2]),
            float(norm[0]), float(norm[1]), float(norm[2]),
            float(meta[0]), float(meta[1]), float(meta[2]), float(meta[3]),
            float(col[0]), float(col[1]), float(col[2]),
            float(kind), float(head_idx), float(phrase_id), float(lum),
            float(t_start), float(t_arrive), float(scale_start), float(scale_end),
        ))


def _laminar_spawn(rng: np.random.Generator, theta: float, radius: float, height: float) -> tuple[float, float, float]:
    """Coherent spiral river spawn position framed inside the dark stage so words cascade like liquid silk."""
    r = clamp(radius * 0.84, 2.2, 5.2)
    h = clamp(height * 0.90, 2.0, 6.1)
    return (
        math.cos(theta) * r + float(rng.uniform(-0.35, 0.35)),
        h + float(rng.uniform(-0.35, 0.35)),
        math.sin(theta) * r * 0.62 - 0.5 + float(rng.uniform(-0.30, 0.30)),
    )


def build_smooth_bouquet() -> dict:
    ub = UnifiedBouquetBuilder(seed=20261226)
    phrase_counter = 0
    leaf_anchors: list[tuple[float, float, float]] = []

    def next_phrase() -> int:
        nonlocal phrase_counter
        pid = phrase_counter % 64
        phrase_counter += 1
        return pid

    # 7 Royal Golden Sunflowers (Sculpted Silky Petals + Fibonacci Cores + Woven Love-Words!)
    sunflower_heads = [
        {"pos": (0.00, 3.55, 0.38), "yaw":  0.00, "pitch": 0.14, "scale": 1.12, "delay": 0.00},
        {"pos": (-1.58, 4.38, -0.18), "yaw": -0.32, "pitch": 0.10, "scale": 0.88, "delay": 0.28},
        {"pos": ( 1.60, 4.34, -0.16), "yaw":  0.32, "pitch": 0.10, "scale": 0.88, "delay": 0.36},
        {"pos": ( 0.02, 5.12, -0.62), "yaw":  0.02, "pitch": 0.04, "scale": 0.84, "delay": 0.46},
        {"pos": (-1.96, 2.94, 0.34), "yaw": -0.46, "pitch": 0.24, "scale": 0.78, "delay": 0.58},
        {"pos": ( 2.00, 2.98, 0.32), "yaw":  0.46, "pitch": 0.24, "scale": 0.78, "delay": 0.66},
        {"pos": ( 0.04, 2.40, 1.04), "yaw":  0.02, "pitch": 0.36, "scale": 0.64, "delay": 0.78},
    ]

    for h_idx, fh in enumerate(sunflower_heads):
        cpos = fh["pos"]
        sc = fh["scale"]
        delay = fh["delay"]

        # A. Velvety Deep Espresso-Roast Receptacle Dome Mesh with Amber Corona Edge
        r_rings, r_segs = 9, 32
        dome_grid = []
        for r_i in range(r_rings + 1):
            rn = r_i / r_rings
            row = []
            for s_i in range(r_segs + 1):
                a = (s_i / r_segs) * math.pi * 2.0
                rad = rn * 0.50 * sc
                px, py = math.cos(a) * rad, math.sin(a) * rad
                pz = 0.21 * sc * (1.0 - rn * rn * 0.90)
                nrm = normalize3(np.array([px * 0.45, py * 0.45, 0.42 * sc], dtype=np.float32))
                if rn > 0.86:
                    t_c = (rn - 0.86) / 0.14
                    cr = lerp(0.16, 0.56, t_c)
                    cg = lerp(0.08, 0.30, t_c)
                    cb = lerp(0.02, 0.05, t_c)
                else:
                    cr = lerp(0.045, 0.16, rn * rn)
                    cg = lerp(0.020, 0.08, rn * rn)
                    cb = lerp(0.008, 0.02, rn * rn)
                vi = len(ub.mesh_verts) // 20
                ub.mesh_verts.extend([
                    px, py, pz, float(nrm[0]), float(nrm[1]), float(nrm[2]),
                    cpos[0], cpos[1], cpos[2], a, rn, delay, 1.0,
                    cr, cg, cb, 0.0, float(h_idx), fh["yaw"], fh["pitch"],
                ])
                row.append(vi)
            dome_grid.append(row)
        for r_i in range(r_rings):
            for s_i in range(r_segs):
                a, b, d, e = dome_grid[r_i][s_i], dome_grid[r_i][s_i + 1], dome_grid[r_i + 1][s_i], dome_grid[r_i + 1][s_i + 1]
                ub.mesh_indices.extend([a, b, d, b, e, d])

        # B. Converging Love-Words Forming the Fibonacci Spiral Pollen Seeds (~105 crisp words/core)
        n_seed_words = 105
        for i in range(n_seed_words):
            rn = math.sqrt((i + 0.5) / n_seed_words)
            ang = i * 2.3999632
            rad = rn * 0.46 * sc
            local_p = np.array([math.cos(ang) * rad, math.sin(ang) * rad, 0.225 * sc * (1.0 - rn * rn * 0.90)], dtype=np.float32)
            local_n = normalize3(np.array([local_p[0] * 0.45, local_p[1] * 0.45, 0.42 * sc], dtype=np.float32))
            col = (1.00, 0.80, 0.22) if rn > 0.68 else (lerp(0.84, 0.98, rn), lerp(0.50, 0.72, rn), 0.14)
            sp = _laminar_spawn(ub.rng, ang + delay * 2.0, lerp(3.4, 5.2, rn), lerp(4.2, 6.2, rn))
            ub.push_word(
                sp, tuple(local_p), tuple(local_n),
                (ang, rn, delay, 1.0), col,
                0.0, float(h_idx), next_phrase(), 0.34,
                1.4 + delay * 0.8 + rn * 0.6, 5.0 + delay * 1.1 + rn * 0.9,
                float(ub.rng.uniform(0.22, 0.30)), 0.056 * sc,
            )

        # C. 2 Lush Staggered Tiers of Silky Imperial Saffron-Gold Ray Petals (28 + 24 = 52 petals/flower)
        petal_tiers = [
            {"count": 28, "len": 0.86, "wid": 0.20, "arch": -0.09, "c_in": (0.70, 0.22, 0.02), "c_mid": (0.98, 0.64, 0.04), "c_out": (1.00, 0.85, 0.14)},
            {"count": 24, "len": 0.70, "wid": 0.17, "arch":  0.03, "c_in": (0.58, 0.16, 0.01), "c_mid": (0.95, 0.56, 0.03), "c_out": (1.00, 0.88, 0.20)},
        ]
        for t_idx, pt_cfg in enumerate(petal_tiers):
            cnt = pt_cfg["count"]
            for p in range(cnt):
                az = (p / cnt) * math.pi * 2.0 + t_idx * (math.pi / cnt)
                wobble = math.sin(p * 1.7 + t_idx) * 0.045
                p_len = pt_cfg["len"] * sc * (1.0 + 0.04 * math.sin(p * 2.3))
                p_wid = pt_cfg["wid"] * sc
                p_arch = (pt_cfg["arch"] + wobble) * sc
                p_delay = delay + 0.08 * t_idx

                def eval_p(uu: float, vv: float, _w=p_wid, _l=p_len, _a=p_arch, _ti=t_idx, _s=sc):
                    pos, nrm = _eval_sunflower_petal(uu, vv, _w, _l, _a)
                    pos[1] += (0.39 - _ti * 0.02) * _s
                    pos[2] += (0.04 - _ti * 0.03) * _s
                    return pos, nrm

                def col_p(uu: float, vv: float, _ci=pt_cfg["c_in"], _cm=pt_cfg["c_mid"], _co=pt_cfg["c_out"]):
                    if vv < 0.45:
                        g = smoothstep(0.0, 0.45, vv)
                        return (lerp(_ci[0], _cm[0], g), lerp(_ci[1], _cm[1], g), lerp(_ci[2], _cm[2], g))
                    g = smoothstep(0.45, 0.96, vv) * 0.85 + abs(uu) * 0.15
                    return (lerp(_cm[0], _co[0], g), lerp(_cm[1], _co[1], g), lerp(_cm[2], _co[2], g))

                ub.push_mesh_grid(
                    10, 5, eval_p, cpos,
                    lambda uu, vv, _az=az, _tl=t_idx, _d=p_delay: (_az, float(_tl), _d, vv),
                    col_p, 1.0, float(h_idx), 0.0, 0.0,
                )

                # Rich woven 64-language calligraphy along each petal
                for step_i, v_spot in enumerate((0.34, 0.62, 0.86) if t_idx == 0 else (0.48, 0.78)):
                    pos, nrm = eval_p(0.0, v_spot)
                    pos = pos + nrm * 0.024
                    sp = _laminar_spawn(ub.rng, az + t_idx * 1.1 + step_i * 0.5, 4.0 + step_i * 1.1, 4.6 + step_i * 1.0)
                    ub.push_word(
                        sp, tuple(pos), tuple(nrm),
                        (az, float(t_idx), p_delay, v_spot),
                        (1.00, 0.95, 0.58), 1.0, float(h_idx), next_phrase(), 0.45,
                        1.8 + p_delay + v_spot * 0.7, 5.6 + p_delay * 1.1 + v_spot * 1.0,
                        float(ub.rng.uniform(0.22, 0.30)), (0.068 if step_i < 2 else 0.056) * sc,
                    )

    # -----------------------------------------------------------------------
    # 2. Origami Pleated Kraft-Gold Silk Bouquet Wrap Mesh + Woven Love-Words
    # -----------------------------------------------------------------------
    w_rows, w_cols = 32, 96
    w_grid = []
    for r in range(w_rows + 1):
        v = r / w_rows
        row = []
        for c in range(w_cols + 1):
            a = (c / w_cols) * math.pi * 2.0
            pos, nrm = _eval_wrap_pos_norm(v, a)
            pleat_val = 0.5 + 0.5 * math.sin(a * 14.0 + v * 2.2)
            is_edge = v > 0.94 or v < 0.04
            if is_edge:
                cr, cg, cb = 0.86, 0.64, 0.24
            else:
                cr = lerp(0.14, 0.38, pleat_val)
                cg = lerp(0.08, 0.23, pleat_val)
                cb = lerp(0.04, 0.11, pleat_val)
            vi = len(ub.mesh_verts) // 20
            ub.mesh_verts.extend([
                float(pos[0]), float(pos[1]), float(pos[2]),
                float(nrm[0]), float(nrm[1]), float(nrm[2]),
                0.0, 0.0, 0.0, v, a, 0.0, v,
                cr, cg, cb, 2.0, 0.0, 0.0, 0.0,
            ])
            row.append(vi)
        w_grid.append(row)
    for r in range(w_rows):
        for c in range(w_cols):
            a, b, d, e = w_grid[r][c], w_grid[r][c + 1], w_grid[r + 1][c], w_grid[r + 1][c + 1]
            ub.mesh_indices.extend([a, b, d, b, e, d])

    # Surface-area-proportional legible Love-Words weaving the kraft cone bottom-up
    for r_i in range(20):
        v = (r_i + 0.5) / 20.0
        base_r = lerp(0.56, 0.20, smoothstep(0.0, 0.34, v)) if v < 0.34 else lerp(0.20, 2.04, ((v - 0.34) / 0.66) ** 1.18)
        n_ring = int(max(14, min(46, round(base_r * 24.0))))
        for c_i in range(n_ring):
            a = (c_i / n_ring) * math.pi * 2.0 + (r_i % 2) * (math.pi / n_ring)
            pos, nrm = _eval_wrap_pos_norm(v, a)
            pos = pos + nrm * 0.062
            is_trim = r_i >= 18 or (c_i % 5 == 0)
            col = (0.98, 0.82, 0.42) if is_trim else (0.92, 0.76, 0.50)
            sp = _laminar_spawn(ub.rng, a + v * 2.8, 3.6 + v * 2.6, lerp(2.4, 6.2, v))
            ub.push_word(
                sp, tuple(pos), tuple(nrm),
                (v, a, 0.0, v), col, 2.0, 0.0, next_phrase(), 0.38 if is_trim else 0.20,
                0.2 + v * 1.1, 2.2 + v * 1.8,
                float(ub.rng.uniform(0.26, 0.38)), lerp(0.072, 0.112, v),
            )

    # -----------------------------------------------------------------------
    # 3. Sculpted Solid 3D Satin Gold Bow + Trailing Ribbons Mesh + Gold Words
    # -----------------------------------------------------------------------
    belt_c = (0.0, 0.53, 0.0)
    bow_c = (0.0, 0.53, 0.125)
    # Tight gold collar belt hugging the cinched waist (360 deg around cone!)
    belt_r, belt_c_segs = 5, 40
    bgrid = []
    for r in range(belt_r + 1):
        v = r / belt_r
        wy = (v - 0.5) * 0.16
        row = []
        for c in range(belt_c_segs + 1):
            a = (c / belt_c_segs) * math.pi * 2.0
            rx, rz = math.cos(a) * 0.175, math.sin(a) * 0.125
            nrm = normalize3(np.array([rx, 0.0, rz], dtype=np.float32))
            col = (0.95, 0.78, 0.34) if r in (0, belt_r) else (0.76, 0.52, 0.18)
            vi = len(ub.mesh_verts) // 20
            ub.mesh_verts.extend([rx, wy, rz, nrm[0], nrm[1], nrm[2], belt_c[0], belt_c[1], belt_c[2], 0.0, a, 0.0, v, col[0], col[1], col[2], 3.0, 0.0, 0.0, 0.0])
            row.append(vi)
        bgrid.append(row)
    for r in range(belt_r):
        for c in range(belt_c_segs):
            a, b, d, e = bgrid[r][c], bgrid[r][c + 1], bgrid[r + 1][c], bgrid[r + 1][c + 1]
            ub.mesh_indices.extend([a, b, d, b, e, d])

    # Central satin knot jewel
    kr, ks = 6, 12
    kgrid = []
    for r in range(kr + 1):
        phi = (r / kr) * math.pi
        row = []
        for s in range(ks + 1):
            th = (s / ks) * math.pi * 2.0
            kx = 0.105 * math.sin(phi) * math.cos(th)
            ky = 0.088 * math.cos(phi)
            kz = 0.068 * math.sin(phi) * math.sin(th)
            nrm = normalize3(np.array([kx, ky, max(0.02, kz)], dtype=np.float32))
            vi = len(ub.mesh_verts) // 20
            ub.mesh_verts.extend([kx, ky, kz, nrm[0], nrm[1], nrm[2], bow_c[0], bow_c[1], bow_c[2], 0.1, 0.0, 0.0, 0.5, 0.90, 0.68, 0.28, 3.0, 0.0, 0.0, 0.0])
            row.append(vi)
        kgrid.append(row)
    for r in range(kr):
        for s in range(ks):
            a, b, d, e = kgrid[r][s], kgrid[r][s + 1], kgrid[r + 1][s], kgrid[r + 1][s + 1]
            ub.mesh_indices.extend([a, b, d, b, e, d])

    # Smooth Plush Satin Bow Loops & Tails Meshes + Gold Word Weave
    for side in (-1.0, 1.0):
        # Twin satin ribbon loops
        l_segs, l_w = 28, 4
        lgrid = []
        for s_i in range(l_segs + 1):
            u = s_i / l_segs
            th = u * math.pi * 2.0
            cx = side * (0.08 + 0.52 * abs(math.sin(th * 0.5)))
            cy = 0.22 * math.sin(th) * (0.4 + 0.6 * abs(math.cos(th * 0.5)))
            cz = 0.04 + 0.13 * math.sin(th * 0.5)
            row = []
            for w_i in range(l_w + 1):
                wv = (w_i / l_w) * 2.0 - 1.0
                wy = cy + wv * (0.075 + 0.065 * abs(math.sin(th * 0.5)))
                wz = cz + wv * 0.02
                nrm = normalize3(np.array([side * 0.35, math.sin(th) * 0.45, 0.82], dtype=np.float32))
                cr = 0.94 if abs(wv) > 0.7 else 0.78
                cg = 0.74 if abs(wv) > 0.7 else 0.54
                cb = 0.32 if abs(wv) > 0.7 else 0.18
                vi = len(ub.mesh_verts) // 20
                ub.mesh_verts.extend([cx, wy, wz, nrm[0], nrm[1], nrm[2], bow_c[0], bow_c[1], bow_c[2], u, side, 0.2, abs(wv), cr, cg, cb, 3.0, 0.0, 0.0, 0.0])
                row.append(vi)
            lgrid.append(row)
        for s_i in range(l_segs):
            for w_i in range(l_w):
                a, b, d, e = lgrid[s_i][w_i], lgrid[s_i][w_i + 1], lgrid[s_i + 1][w_i], lgrid[s_i + 1][w_i + 1]
                ub.mesh_indices.extend([a, b, d, b, e, d])

        # Flowing satin tail ribbons
        t_segs, t_w = 20, 4
        tgrid = []
        for s_i in range(t_segs + 1):
            u = s_i / t_segs
            tx = side * (0.10 + u * 0.50 + 0.05 * math.sin(u * 4.2))
            ty = -u * 0.88
            tz = 0.05 + math.sin(u * 3.0) * 0.06
            row = []
            for w_i in range(t_w + 1):
                wv = (w_i / t_w) * 2.0 - 1.0
                wx = tx + wv * 0.072 * (1.0 + 0.25 * u)
                nrm = normalize3(np.array([side * 0.2, 0.2, 0.95], dtype=np.float32))
                cr = 0.92 if abs(wv) > 0.7 else 0.74
                cg = 0.70 if abs(wv) > 0.7 else 0.50
                cb = 0.28 if abs(wv) > 0.7 else 0.16
                vi = len(ub.mesh_verts) // 20
                ub.mesh_verts.extend([wx, ty, tz, nrm[0], nrm[1], nrm[2], bow_c[0], bow_c[1], bow_c[2], u, side, 0.4, abs(wv), cr, cg, cb, 3.0, 0.0, 0.0, 0.0])
                row.append(vi)
            tgrid.append(row)
        for s_i in range(t_segs):
            for w_i in range(t_w):
                a, b, d, e = tgrid[s_i][w_i], tgrid[s_i][w_i + 1], tgrid[s_i + 1][w_i], tgrid[s_i + 1][w_i + 1]
                ub.mesh_indices.extend([a, b, d, b, e, d])

        # Converging Gold Love-Words along bow loops & tails (~90 phrases)
        for k in range(45):
            u = k / 45.0
            if k < 30:
                th = (k / 30.0) * math.pi * 2.0
                px = side * (0.08 + 0.52 * abs(math.sin(th * 0.5)))
                py = 0.22 * math.sin(th) * (0.4 + 0.6 * abs(math.cos(th * 0.5)))
                pz = 0.06 + 0.13 * math.sin(th * 0.5)
            else:
                v_t = (k - 30) / 15.0
                px = side * (0.10 + v_t * 0.50 + 0.05 * math.sin(v_t * 4.2))
                py = -v_t * 0.88
                pz = 0.08 + math.sin(v_t * 3.0) * 0.06
            sp = _laminar_spawn(ub.rng, side * 1.4 + u * 4.0, 4.2, 2.8 + u * 2.5)
            ub.push_word(
                sp, (px, py, pz), (side * 0.2, 0.2, 0.95),
                (u, side, 0.0, u), (1.0, 0.88, 0.42), 3.0, 0.0, next_phrase(), 0.45,
                4.8 + u * 1.0, 7.8 + u * 0.8,
                float(ub.rng.uniform(0.24, 0.34)), 0.082,
            )

    # -----------------------------------------------------------------------
    # 4. 26 Serrated Emerald Foliage Leaf Meshes + Woven Love Words + Gypsophila Words
    # -----------------------------------------------------------------------
    for l_idx in range(26):
        az = (l_idx / 26.0) * math.pi * 2.0 + 0.12
        ring = l_idx % 2
        if ring == 0:
            anchor_y, anchor_r = 2.16, 1.84
            l_len, l_wid, tilt = 1.45, 0.48, 1.15
            lz_off = 0.0
        else:
            # Frame outer & back crown neatly without covering center hero sunflower
            az = ((l_idx // 2) / 13.0) * math.pi * 2.0 + 0.24
            if math.sin(az) > 0.35:
                az = -az
            anchor_y, anchor_r = 3.12, 2.18
            l_len, l_wid, tilt = 1.38, 0.42, 0.78
            lz_off = -0.45
        lx = math.cos(az) * anchor_r
        lz = math.sin(az) * anchor_r * 0.65 + lz_off
        leaf_yaw = math.pi * 0.5 - az
        delay = 0.25 + (l_idx % 5) * 0.12
        leaf_anchors.append((lx, anchor_y, lz))

        ub.push_mesh_grid(
            8, 4, lambda uu, vv, _w=l_wid, _l=l_len: _eval_leaf_point(uu, vv, _w, _l),
            (lx, anchor_y, lz),
            lambda uu, vv, _yaw=leaf_yaw, _t=tilt, _d=delay: (_yaw, _t, _d, vv),
            lambda uu, vv: (
                lerp(0.03, 0.14, vv) + 0.04 * (1.0 - abs(uu)),
                lerp(0.20, 0.48, vv) + 0.05 * (1.0 - abs(uu)),
                lerp(0.08, 0.20, vv),
            ),
            4.0, 0.0, 0.0, 0.0,
        )

        # Crisp jade-gold Love-Words riding exact rotated leaf veins
        for v_spot in (0.34, 0.64):
            pos, nrm = _eval_leaf_point(0.0, v_spot, l_wid, l_len)
            pos = pos + nrm * 0.036
            sp = _laminar_spawn(ub.rng, az + v_spot, 4.2 + v_spot, 4.2 + v_spot)
            ub.push_word(
                sp, tuple(pos), tuple(nrm),
                (leaf_yaw, tilt, delay, v_spot),
                (0.76, 0.96, 0.62), 4.0, float(l_idx), next_phrase(), 0.36,
                1.8 + delay + v_spot * 0.6, 5.2 + delay + v_spot * 0.8,
                float(ub.rng.uniform(0.22, 0.30)), 0.074,
            )

    # Delicate notched pearl Gypsophila (Baby's Breath) micro-florets inside foliage gaps
    for i_bb in range(130):
        az = (i_bb / 130.0) * math.pi * 2.0 + float(ub.rng.uniform(-0.14, 0.14))
        rad = float(ub.rng.uniform(1.30, 2.04))
        cy = float(ub.rng.uniform(2.15, 2.95))
        cx = math.cos(az) * rad
        cz = math.sin(az) * rad * 0.56 - 0.12
        if abs(cx) < 0.88 and cz > 0.20:
            cz = -0.32
        sp = _laminar_spawn(ub.rng, az * 1.4, rad + 2.0, cy + 1.8)
        delay = float(ub.rng.uniform(0.15, 1.05))
        # Dainty 5-lobed notched micro-blossom (10 outer contour vertices + pearl stamen center)
        f_sz = 0.044
        base_vi = len(ub.mesh_verts) // 20
        for p_k in range(10):
            pa = (p_k / 10.0) * math.pi * 2.0
            rad_k = f_sz if (p_k % 2 == 0) else f_sz * 0.36
            px = cx + math.cos(pa) * rad_k
            py = cy + math.sin(pa) * rad_k
            pz = cz + 0.015
            col_f = (0.94, 0.91, 0.84) if (p_k % 2 == 0) else (0.72, 0.70, 0.58)
            ub.mesh_verts.extend([px, py, pz, 0.0, 0.3, 0.95, 0.0, 0.0, 0.0, 0.0, 0.0, 3.2 + delay, 0.8, col_f[0], col_f[1], col_f[2], 6.0, 0.0, 0.0, 0.0])
        ub.mesh_verts.extend([cx, cy, cz + 0.025, 0.0, 0.3, 0.95, 0.0, 0.0, 0.0, 0.0, 0.0, 3.2 + delay, 0.8, 0.98, 0.82, 0.34, 6.0, 0.0, 0.0, 0.0])
        c_vi = base_vi + 10
        for p_k in range(10):
            ub.mesh_indices.extend([c_vi, base_vi + p_k, base_vi + ((p_k + 1) % 10)])

        ub.push_word(
            sp, (cx, cy, cz + 0.03), (0.0, 0.4, 0.9),
            (az, rad, delay, 1.0), (0.98, 0.95, 0.86),
            6.0, 0.0, next_phrase(), 0.46,
            2.6 + delay, 6.0 + delay * 0.8,
            float(ub.rng.uniform(0.18, 0.26)), 0.052,
        )

    # -----------------------------------------------------------------------
    # 5. 3 Articulated 3D Morpho Butterflies (Bodies + Smooth Jewel Wings + Scale Words)
    # -----------------------------------------------------------------------
    bf_specs = [
        {"scale": 0.70, "c1": (0.08, 0.56, 0.92), "c2": (0.20, 0.86, 0.78), "rim": (0.05, 0.09, 0.16), "role": 0.0},
        {"scale": 0.52, "c1": (0.92, 0.52, 0.08), "c2": (1.00, 0.80, 0.22), "rim": (0.14, 0.08, 0.04), "role": 1.0},
        {"scale": 0.46, "c1": (0.36, 0.44, 0.96), "c2": (0.68, 0.44, 0.96), "rim": (0.10, 0.08, 0.18), "role": 2.0},
    ]
    for bf in bf_specs:
        sc = bf["scale"]
        # Sleek metallic-bronze thorax & slender abdomen (side = 0.0)
        br, bs = 8, 8
        b_grid = []
        for r in range(br + 1):
            v = r / br
            z_b = lerp(-0.56 * sc, 0.48 * sc, v)
            rad = (0.045 * math.sin(math.pi * max(v, 1e-4) ** 0.7) + 0.022 * math.exp(-((v - 0.65) * 4.5) ** 2)) * sc
            row = []
            for s in range(bs + 1):
                th = (s / bs) * math.pi * 2.0
                bx, by = math.cos(th) * rad, math.sin(th) * rad
                nrm = normalize3(np.array([bx, by, 0.1 * sc], dtype=np.float32))
                vi = len(ub.mesh_verts) // 20
                ub.mesh_verts.extend([
                    bx, by, z_b, nrm[0], nrm[1], nrm[2],
                    0.0, 0.0, 0.0, bf["role"], 0.0, v, 0.5,
                    0.24, 0.16, 0.10, 5.0, 0.0, 0.0, 0.0,
                ])
                row.append(vi)
            b_grid.append(row)
        for r in range(br):
            for s in range(bs):
                a, b, d, e = b_grid[r][s], b_grid[r][s + 1], b_grid[r + 1][s], b_grid[r + 1][s + 1]
                ub.mesh_indices.extend([a, b, d, b, e, d])

        # Delicate bronze antennae filaments (side = 0.0 so stationary relative to thorax)
        for ant_s in (-1.0, 1.0):
            base_vi = len(ub.mesh_verts) // 20
            pts = [
                (ant_s * 0.015 * sc, 0.02 * sc, 0.44 * sc),
                (ant_s * 0.025 * sc, 0.02 * sc, 0.44 * sc),
                (ant_s * 0.14 * sc,  0.14 * sc, 0.72 * sc),
                (ant_s * 0.155 * sc, 0.14 * sc, 0.72 * sc),
            ]
            for px, py, pz in pts:
                ub.mesh_verts.extend([px, py, pz, 0.0, 0.9, 0.3, 0.0, 0.0, 0.0, bf["role"], 0.0, 1.0, 0.5, 0.42, 0.28, 0.16, 5.0, 0.0, 0.0, 0.0])
            ub.mesh_indices.extend([base_vi, base_vi + 1, base_vi + 2, base_vi + 1, base_vi + 3, base_vi + 2])

        for side in (-1.0, 1.0):
            # Forewing & Hindwing high-subdivision biological 3D curves (18x10)
            for is_fore in (True, False):
                wr, wc = 18, 10
                w_grid = []
                for r in range(wr + 1):
                    u = r / wr
                    row = []
                    for c in range(wc + 1):
                        v = c / wc
                        if is_fore:
                            span = 1.12 * sc
                            chord = 0.82 * sc * math.sin((max(u, 1e-4) ** 0.56) * math.pi * 0.92)
                            wx = side * (0.04 + u * span)
                            wz = (v * 0.95 - 0.05) * chord + u * 0.36 * sc
                        else:
                            span = 0.82 * sc
                            chord = 0.74 * sc * math.sin((max(u, 1e-4) ** 0.62) * math.pi)
                            wx = side * (0.03 + u * span)
                            wz = -v * chord - 0.04 * sc
                        wy = math.sin(u * math.pi) * 0.05 * sc
                        tcol = u * 0.62 + v * 0.38
                        is_edge = u > 0.90 or v > 0.92
                        col = bf["rim"] if is_edge else (lerp(bf["c1"][0], bf["c2"][0], tcol), lerp(bf["c1"][1], bf["c2"][1], tcol), lerp(bf["c1"][2], bf["c2"][2], tcol))
                        vi = len(ub.mesh_verts) // 20
                        ub.mesh_verts.extend([
                            wx, wy, wz, 0.0, 1.0, 0.15,
                            0.0, 0.0, 0.0, bf["role"], side, u, v,
                            col[0], col[1], col[2], 5.0, 0.0, 0.0, 0.0,
                        ])
                        row.append(vi)
                    w_grid.append(row)
                for r in range(wr):
                    for c in range(wc):
                        a, b, d, e = w_grid[r][c], w_grid[r][c + 1], w_grid[r + 1][c], w_grid[r + 1][c + 1]
                        ub.mesh_indices.extend([a, b, d, b, e, d])

            # 24 glowing gold/iridescent Love-Words woven directly onto butterfly wings
            for k in range(24):
                u = 0.24 + 0.62 * (k / 23.0)
                v = 0.28 + 0.44 * ((k * 5 % 11) / 10.0)
                is_f = k % 3 != 0
                if is_f:
                    wx = side * (0.04 + u * 1.12 * sc)
                    wz = (v * 0.95 - 0.05) * 0.82 * sc * math.sin((u ** 0.56) * math.pi * 0.92) + u * 0.36 * sc
                else:
                    wx = side * (0.03 + u * 0.82 * sc)
                    wz = -v * 0.74 * sc * math.sin((u ** 0.62) * math.pi) - 0.04 * sc
                wy = math.sin(u * math.pi) * 0.05 * sc + 0.025
                col = (0.98, 0.90, 0.56) if k % 2 == 0 else bf["c2"]
                sp = _laminar_spawn(ub.rng, side * 1.1 + u * 2.5, 4.4, 5.2 + bf["role"] * 0.4)
                ub.push_word(
                    sp, (wx, wy, wz), (0.0, 1.0, 0.15),
                    (bf["role"], side, u, v), col, 5.0, 0.0, next_phrase(), 0.52,
                    1.6 + bf["role"] * 0.8, 4.4 + bf["role"] * 0.8,
                    0.18 * sc, 0.068 * sc,
                )

    return {
        "mesh_verts": np.array(ub.mesh_verts, dtype=np.float32),
        "mesh_indices": np.array(ub.mesh_indices, dtype=np.uint32),
        "word_instances": np.array(ub.words, dtype=np.float32),
        "sunflower_heads": sunflower_heads,
        "leaf_anchors": leaf_anchors,
    }


# ---------------------------------------------------------------------------
# OpenGL 3.3 Core GLSL Shaders
# ---------------------------------------------------------------------------
GLSL_SHARED = """
float sstep(float e0, float e1, float x) {
  float t = clamp((x - e0) / max(e1 - e0, 1e-5), 0.0, 1.0);
  return t * t * (3.0 - 2.0 * t);
}
float smootherstep(float e0, float e1, float x) {
  float t = clamp((x - e0) / max(e1 - e0, 1e-5), 0.0, 1.0);
  return t * t * t * (t * (t * 6.0 - 15.0) + 10.0);
}
float backOut(float t) {
  float c1 = 1.70158;
  float c3 = c1 + 1.0;
  float u = clamp(t, 0.0, 1.0) - 1.0;
  return 1.0 + c3 * u * u * u + c1 * u * u;
}
mat3 rotX(float a) {
  float c = cos(a), s = sin(a);
  return mat3(1.0, 0.0, 0.0,  0.0, c, s,  0.0, -s, c);
}
mat3 rotY(float a) {
  float c = cos(a), s = sin(a);
  return mat3(c, 0.0, -s,  0.0, 1.0, 0.0,  s, 0.0, c);
}
mat3 rotZ(float a) {
  float c = cos(a), s = sin(a);
  return mat3(c, s, 0.0,  -s, c, 0.0,  0.0, 0.0, 1.0);
}

vec3 studioLight(vec3 baseCol, vec3 N, vec3 V) {
  vec3 keyDir  = normalize(vec3(-0.46, 0.62, 0.63));
  vec3 fillDir = normalize(vec3(0.68, 0.22, 0.70));
  vec3 rimDir  = normalize(vec3(0.14, 0.76, -0.63));

  float ndlKey  = max(dot(N, keyDir), 0.0);
  float ndlFill = max(dot(N, fillDir), 0.0);
  float ndlRim  = max(dot(N, rimDir), 0.0);
  float ndv     = clamp(abs(dot(N, V)), 0.0, 1.0);
  float fresnel = pow(max(1.0 - ndv, 1e-4), 2.8);

  return baseCol * (0.28 + 0.74 * ndlKey)
       + baseCol * vec3(0.76, 0.86, 1.0) * (0.20 * ndlFill)
       + mix(baseCol, vec3(0.96, 0.84, 0.48), 0.48) * (0.28 * fresnel + 0.22 * ndlRim);
}
"""

GLSL_ANIM = """
vec3 orientSunHead(vec3 p, int hIdx, float t, out vec3 rotN, vec3 localN) {
  float sway = sin(t * 0.85 + float(hIdx) * 1.3) * 0.025 * smoothstep(5.0, 9.0, t);
  float hy = uHeadYaw[hIdx] + sway * 0.5;
  float hp = uHeadPitch[hIdx] + cos(t * 0.68 + float(hIdx)) * 0.015 * smoothstep(5.0, 9.0, t);
  mat3 m = rotY(hy) * rotX(hp);
  rotN = m * localN;
  return m * p;
}

void evalButterflyPose(float role, float side, float wingU, float t, vec3 aPos, vec3 aNorm, out vec3 outPos, out vec3 outNorm, out float appear) {
  appear = sstep(3.8 + role * 0.9, 5.2 + role * 0.9, t);
  float settleT = sstep(7.0, 9.4, t);
  float flapFreq = mix(8.6, 3.0, settleT);
  float flapAng = sin(t * flapFreq + role * 2.0) * mix(0.62, 0.32, settleT);
  vec3 lp = aPos;
  vec3 ln = aNorm;
  if (abs(side) > 0.5) {
    lp.y += sin(wingU * 1.2) * 0.04 * abs(lp.x);
    mat3 mf = rotZ(side * flapAng);
    lp = mf * lp;
    ln = mf * ln;
  }
  vec3 pathPos, fwd;
  float yaw, pitchB;
  if (role < 0.5) {
    float landT = smoothstep(5.8, 9.0, t);
    float orbA = t * 0.90 - 1.4;
    float rArc = mix(2.75, 0.0, landT);
    pathPos = vec3(
      mix(sin(orbA) * rArc, 2.24, landT),
      mix(3.8 + cos(orbA * 1.5) * 1.35, 5.06, landT) + sin(t * 1.8) * 0.025 * landT,
      mix(cos(orbA) * rArc * 0.85 + 0.6, 0.20, landT)
    );
    vec3 tanV = vec3(cos(orbA) * (1.0 - landT) - 0.35 * landT, 0.10, -sin(orbA) * (1.0 - landT) + 0.72 * landT);
    fwd = length(tanV) > 1e-4 ? normalize(tanV) : vec3(0.0, 0.0, 1.0);
    yaw = (abs(fwd.x) + abs(fwd.z)) > 1e-4 ? atan(fwd.x, fwd.z) : 0.0;
    pitchB = mix(-0.34, -0.76, landT);
  } else if (role < 1.5) {
    float landL = smoothstep(6.6, 9.4, t);
    float sp = t * 0.70 + 1.8;
    pathPos = vec3(
      mix(-2.8 + cos(sp) * 1.2, -2.38, landL),
      mix(3.4 + sin(sp * 1.4) * 1.1, 5.08, landL) + cos(t * 1.6) * 0.025 * landL,
      mix(sin(sp) * 1.4, 0.18, landL)
    );
    yaw = mix(atan(-sin(sp), cos(sp)), 0.44, landL);
    pitchB = mix(-0.42, -0.76, landL);
  } else {
    float landR = smoothstep(6.8, 9.5, t);
    float sp = t * 0.66 - 0.8;
    pathPos = vec3(
      mix(2.9 + sin(sp) * 1.1, 2.74, landR),
      mix(1.7 + cos(sp * 1.5) * 0.8, 2.68, landR) + sin(t * 1.5) * 0.02 * landR,
      mix(cos(sp) * 1.2 + 0.3, 0.38, landR)
    );
    yaw = mix(atan(cos(sp), -sin(sp)), -0.45, landR);
    pitchB = mix(-0.38, -0.72, landR);
  }
  mat3 mb = rotY(yaw) * rotX(pitchB);
  outPos = pathPos + mb * (lp * appear);
  outNorm = mb * ln;
}
"""

QUAD_VS = """#version 330 core
layout(location = 0) in vec2 aPos;
out vec2 vUv;
void main() {
  vUv = aPos * 0.5 + 0.5;
  gl_Position = vec4(aPos, 0.9999, 1.0);
}
"""

BG_FS = """#version 330 core
in vec2 vUv;
out vec4 fragColor;
void main() {
  vec2 c = vUv - 0.5;
  float vig = 1.0 - dot(c, c) * 0.18;
  vec3 flatDark = vec3(0.0036, 0.0039, 0.0050) * clamp(vig, 0.78, 1.0);
  fragColor = vec4(flatDark, 1.0);
}
"""

MESH_VS = """#version 330 core
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec3 aCenter;
layout(location = 3) in vec4 aMeta;
layout(location = 4) in vec3 aColor;
layout(location = 5) in vec4 aExtra;   // kind, headIdx, yaw, pitch

uniform mat4 uViewProj;
uniform float uTime;
uniform float uHeadYaw[7];
uniform float uHeadPitch[7];

out vec3 vWorldPos;
out vec3 vNormal;
out vec3 vColor;
out float vVis;
out float vKind;

""" + GLSL_SHARED + GLSL_ANIM + """

void main() {
  float kind = aExtra.x;
  int hIdx = clamp(int(aExtra.y + 0.5), 0, 6);
  vec3 wPos = aCenter + aPos;
  vec3 wNorm = aNormal;
  float vis = 1.0;

  if (kind < 0.5) {
    // Sunflower Velvet Espresso Dome
    float rn = aMeta.y;
    float delay = aMeta.z;
    float appear = smootherstep(3.9 + delay + rn * 0.6, 6.4 + delay + rn * 0.8, uTime);
    vec3 rnrm;
    wPos = aCenter + orientSunHead(aPos * backOut(appear), hIdx, uTime, rnrm, aNormal);
    wNorm = rnrm;
    vis = smootherstep(4.0 + delay, 5.6 + delay, uTime);
  }
  else if (kind < 1.5) {
    // Sunflower Smooth Ray Petals
    float az = aMeta.x;
    float delay = aMeta.z;
    float v = aMeta.w;
    float unfold = backOut(smootherstep(4.5 + delay, 7.2 + delay, uTime));
    float flutter = sin(uTime * 1.2 + az * 3.0) * 0.025 * v * smootherstep(6.0, 9.0, uTime);
    mat3 mr = rotZ(az) * rotX(0.32 * (1.0 - clamp(unfold, 0.0, 1.0)) + flutter);
    vec3 rnrm;
    wPos = aCenter + orientSunHead(mr * (aPos * mix(0.25, 1.0, unfold)), hIdx, uTime, rnrm, mr * aNormal);
    wNorm = rnrm;
    vis = smootherstep(4.6 + delay + v * 0.5, 6.6 + delay + v * 0.8, uTime);
  }
  else if (kind < 2.5) {
    // Origami Kraft Wrap: solidifies smoothly right inside arriving Love-Words
    float v = aMeta.x;
    float cinch = 1.0 - 0.22 * smootherstep(5.4, 7.4, uTime) * exp(-pow((v - 0.26) * 4.5, 2.0));
    float grow = smootherstep(1.6 + v * 1.4, 3.4 + v * 1.6, uTime);
    wPos = vec3(aPos.x * mix(0.45, 1.0, grow) * cinch, mix(-0.4, aPos.y, grow), aPos.z * mix(0.45, 1.0, grow) * cinch);
    wNorm = aNormal;
    vis = smootherstep(1.8 + v * 1.4, 3.6 + v * 1.6, uTime);
  }
  else if (kind < 3.5) {
    // Satin Bow & Waist Collar
    float u = aMeta.x;
    float tie = backOut(smootherstep(5.6, 8.2, uTime));
    wPos = aCenter + rotY(sin(uTime * 0.75) * 0.02) * (aPos * tie);
    wNorm = aNormal;
    vis = smootherstep(5.8 + u * 0.5, 8.0 + u * 0.5, uTime);
  }
  else if (kind < 4.5) {
    // 26 Serrated Emerald Foliage Leaves
    float az = aMeta.x;
    float tilt = aMeta.y;
    float delay = aMeta.z;
    float v = aMeta.w;
    float grow = backOut(smootherstep(3.0 + delay, 5.6 + delay, uTime));
    mat3 ml = rotY(az) * rotX(mix(0.28, tilt, grow)) * rotZ(sin(uTime * 0.95 + az) * 0.02 * smootherstep(5.5, 9.0, uTime));
    wPos = aCenter + ml * (aPos * grow);
    wNorm = ml * aNormal;
    vis = smootherstep(3.2 + delay + v * 0.4, 5.6 + delay + v * 0.6, uTime);
  }
  else if (kind < 5.5) {
    // 3 Butterfly Curved Jewel Wing Meshes
    evalButterflyPose(aMeta.x, aMeta.y, aMeta.z, uTime, aPos, aNormal, wPos, wNorm, vis);
    vis = vis * 0.96;
  }
  else {
    // Ivory Baby's Breath Floret Petals
    float delay = aMeta.z;
    vis = smootherstep(4.2 + delay * 0.4, 6.2 + delay * 0.4, uTime);
  }

  vWorldPos = wPos;
  vNormal = length(wNorm) > 1e-5 ? normalize(wNorm) : vec3(0.0, 0.0, 1.0);
  vColor = aColor;
  vVis = vis;
  vKind = kind;
  gl_Position = uViewProj * vec4(wPos, 1.0);
}
"""

MESH_FS = """#version 330 core
in vec3 vWorldPos;
in vec3 vNormal;
in vec3 vColor;
in float vVis;
in float vKind;
out vec4 fragColor;
uniform vec3 uCamPos;

""" + GLSL_SHARED + """

void main() {
  if (vVis < 0.02) discard;
  vec3 N = length(vNormal) > 1e-5 ? normalize(vNormal) : vec3(0.0, 0.0, 1.0);
  if (!gl_FrontFacing) N = -N;
  vec3 V = normalize(uCamPos - vWorldPos);
  vec3 col = studioLight(vColor * 0.84, N, V);
  if (vKind < 0.5) {
    // Keep sunflower seed dome deep rich velvet espresso without milky fresnel wash
    float ndl = max(dot(N, normalize(vec3(-0.46, 0.62, 0.63))), 0.0);
    col = vColor * (0.55 + 0.55 * ndl);
  }
  fragColor = vec4(col, vVis);
}
"""

# Unified 64-Language Love-Word Shader:
# Words drift crisply in air then glide smoothly down along coherent bezier arcs right onto
# their exact flower mesh pixel, shrinking neatly to become the woven typography surface!
LOVE_VS = """#version 330 core
layout(location = 0) in vec2 aCorner;
layout(location = 1) in vec3 iStartPos;
layout(location = 2) in vec3 iTgtPos;
layout(location = 3) in vec3 iNorm;
layout(location = 4) in vec4 iMeta;
layout(location = 5) in vec3 iColor;
layout(location = 6) in vec4 iExtra;       // kind, headIdx/leafIdx, phraseId, lum
layout(location = 7) in vec4 iTiming;      // tStart, tArrive, scaleStart, scaleEnd

uniform mat4 uViewProj;
uniform vec3 uCamRight;
uniform vec3 uCamUp;
uniform vec3 uCamPos;
uniform float uTime;
uniform float uClickTime;
uniform vec3 uClickPos;
uniform vec3 uHeadPos[7];
uniform float uHeadYaw[7];
uniform float uHeadPitch[7];
uniform vec3 uLeafPos[26];

out vec2 vUv;
out vec3 vColor;
out float vAlpha;

""" + GLSL_SHARED + GLSL_ANIM + """

void main() {
  float kind = iExtra.x;
  int hIdx = clamp(int(iExtra.y + 0.5), 0, 6);
  int lIdx = clamp(int(iExtra.y + 0.5), 0, 25);
  float pid = iExtra.z;
  float lum = iExtra.w;

  float tStart = iTiming.x;
  float tArrive = iTiming.y;
  float sStart = iTiming.z;
  float sEnd = iTiming.w;

  vec3 tgtW = iTgtPos;
  vec3 tgtN = iNorm;
  float appear = 1.0;

  if (kind < 0.5) {
    float rn = iMeta.y;
    float delay = iMeta.z;
    float ap = smootherstep(3.6 + delay + rn * 0.6, 6.2 + delay + rn * 0.8, uTime);
    vec3 rnrm;
    tgtW = uHeadPos[hIdx] + orientSunHead(iTgtPos * backOut(ap), hIdx, uTime, rnrm, iNorm);
    tgtN = rnrm;
  }
  else if (kind < 1.5) {
    float az = iMeta.x;
    float delay = iMeta.z;
    float v = iMeta.w;
    float unfold = backOut(smootherstep(4.2 + delay, 7.0 + delay, uTime));
    float flutter = sin(uTime * 1.2 + az * 3.0) * 0.025 * v * smootherstep(6.0, 9.0, uTime);
    mat3 mr = rotZ(az) * rotX(0.32 * (1.0 - clamp(unfold, 0.0, 1.0)) + flutter);
    vec3 rnrm;
    tgtW = uHeadPos[hIdx] + orientSunHead(mr * (iTgtPos * mix(0.25, 1.0, unfold)), hIdx, uTime, rnrm, mr * iNorm);
    tgtN = rnrm;
  }
  else if (kind < 2.5) {
    float v = iMeta.x;
    float cinch = 1.0 - 0.22 * smootherstep(5.4, 7.4, uTime) * exp(-pow((v - 0.26) * 4.5, 2.0));
    float grow = smootherstep(1.2 + v * 1.4, 3.0 + v * 1.6, uTime);
    tgtW = vec3(iTgtPos.x * mix(0.45, 1.0, grow) * cinch, mix(-0.4, iTgtPos.y, grow), iTgtPos.z * mix(0.45, 1.0, grow) * cinch);
  }
  else if (kind < 3.5) {
    float tie = backOut(smootherstep(5.6, 8.2, uTime));
    tgtW = vec3(0.0, 0.53, 0.125) + rotY(sin(uTime * 0.75) * 0.02) * (iTgtPos * tie);
  }
  else if (kind < 4.5) {
    float az = iMeta.x;
    float tilt = iMeta.y;
    float delay = iMeta.z;
    float grow = backOut(smootherstep(2.8 + delay, 5.4 + delay, uTime));
    mat3 ml = rotY(az) * rotX(mix(0.28, tilt, grow)) * rotZ(sin(uTime * 0.95 + az) * 0.02 * smootherstep(5.5, 9.0, uTime));
    tgtW = uLeafPos[lIdx] + ml * (iTgtPos * grow);
    tgtN = ml * iNorm;
  }
  else if (kind < 5.5) {
    evalButterflyPose(iMeta.x, iMeta.y, iMeta.z, uTime, iTgtPos, iNorm, tgtW, tgtN, appear);
  }
  else {
    float swayB = sin(uTime * 0.9 + pid * 0.4) * 0.015 * smootherstep(6.2, 9.2, uTime);
    tgtW = iTgtPos + vec3(swayB, 0.0, swayB * 0.5);
  }

  float p = smootherstep(tStart, tArrive, uTime);
  vec3 hover = vec3(sin(uTime * 0.7 + pid) * 0.20 * (1.0 - p), cos(uTime * 0.6 + pid) * 0.14 * (1.0 - p), 0.0);
  vec3 startW = iStartPos + hover;
  vec3 midW = rotY((1.0 - p) * 1.15) * vec3(tgtW.x * 0.35, max(0.2, min(startW.y, tgtW.y) * 0.45), tgtW.z * 0.35);
  float omp = 1.0 - p;
  vec3 wPos = (omp * omp) * startW + (2.0 * omp * p) * midW + (p * p) * tgtW;

  float scale = mix(sStart, sEnd, p);
  float wakeAlpha = smootherstep(max(0.0, tStart * 0.4 - 0.15), tStart + 0.5, uTime) * appear;
  vec3 V = normalize(uCamPos - wPos);
  vec3 N = length(tgtN) > 1e-5 ? normalize(tgtN) : V;
  vec3 litCol = mix(iColor, studioLight(iColor, N, V), p * 0.72);

  if (uClickTime >= 0.0) {
    float ct = uTime - uClickTime;
    if (ct >= 0.0 && ct < 2.2) {
      float wave = exp(-pow(length(wPos - uClickPos) - ct * 3.8, 2.0) * 2.2) * exp(-ct * 1.4);
      litCol = mix(litCol, vec3(0.98, 0.90, 0.50), clamp(wave * 0.6, 0.0, 0.6));
    }
  }

  // Unit square [-0.5, 0.5] * (2.0, 1.0) matches 256x128 tile 2:1 native font aspect
  vec3 cornerPos = wPos + uCamRight * (aCorner.x * scale * 2.0) + uCamUp * (aCorner.y * scale * 1.0);
  gl_Position = uViewProj * vec4(cornerPos, 1.0);

  int colIdx = int(pid + 0.5) % 8;
  int rowIdx = int(pid + 0.5) / 8;
  vec2 localUv = vec2(aCorner.x + 0.5, 0.5 - aCorner.y);
  vUv = (vec2(float(colIdx), float(rowIdx)) + localUv) * (1.0 / 8.0);
  vColor = litCol;
  vAlpha = wakeAlpha * mix(0.92, 0.76 + 0.16 * lum, p);
}
"""

LOVE_FS = """#version 330 core
in vec2 vUv;
in vec3 vColor;
in float vAlpha;
out vec4 fragColor;
uniform sampler2D uWordAtlas;

void main() {
  vec4 tex = texture(uWordAtlas, vUv);
  float a = tex.a * vAlpha;
  if (a < 0.03) discard;
  vec3 col = vColor * (0.74 + 0.34 * tex.r);
  fragColor = vec4(col, a);
}
"""

BLUR_FS = """#version 330 core
in vec2 vUv;
out vec4 fragColor;
uniform sampler2D uSrc;
uniform vec2 uStep;
uniform float uThresh;

void main() {
  vec4 sum = vec4(0.0);
  float w[5] = float[](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);
  for (int i = -4; i <= 4; ++i) {
    vec3 s = texture(uSrc, clamp(vUv + uStep * float(i), vec2(0.002), vec2(0.998))).rgb;
    if (uThresh > 0.0) {
      float lum = max(s.r, max(s.g, s.b));
      s *= clamp((lum - uThresh) / max(lum, 1e-4), 0.0, 1.0);
    }
    sum.rgb += s * w[abs(i)];
  }
  fragColor = vec4(sum.rgb, 1.0);
}
"""

COMP_FS = """#version 330 core
in vec2 vUv;
out vec4 fragColor;
uniform sampler2D uScene;
uniform sampler2D uBloom;

vec3 acesFilm(vec3 x) {
  float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
  return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

void main() {
  vec3 hdr = texture(uScene, vUv).rgb;
  vec3 bloom = texture(uBloom, vUv).rgb;
  vec3 c = hdr + bloom * 0.22;
  c = c / (1.0 + c * 0.56);
  vec3 mapped = acesFilm(c * 1.04) * 0.65;
  mapped = pow(clamp(mapped, vec3(0.0), vec3(1.0)), vec3(1.0 / 2.2));
  fragColor = vec4(mapped, 1.0);
}
"""


# ---------------------------------------------------------------------------
# Zero-Allocation Real-Time OpenGL 3.3 Core Engine (Silent)
# ---------------------------------------------------------------------------
class GoldenSunflowerApp:
    PRESETS = [
        (0.04, 0.20, 10.8, (0.0, 2.95, 0.0)),   # 1: Royal Full Bouquet
        (-0.18, 0.14, 4.8, (0.0, 3.65, 0.25)),  # 2: Macro Petals & 64-Language Calligraphy
        (0.00, 0.68, 7.6, (0.0, 3.65, 0.0)),    # 3: Imperial Sun Crown Top-Down
        (0.72, 0.18, 9.2, (0.0, 2.95, 0.0)),    # 4: Sculpted Origami Side Profile
    ]

    def __init__(self, width: int = 1280, height: int = 720, headless: bool = False) -> None:
        self.width = int(width)
        self.height = int(height)
        self.headless = headless

        if not glfw.init():
            raise RuntimeError("GLFW failed to initialize")

        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, glfw.TRUE)
        glfw.window_hint(glfw.DOUBLEBUFFER, glfw.TRUE)
        glfw.window_hint(glfw.SAMPLES, 0)
        glfw.window_hint(glfw.VISIBLE, glfw.FALSE if headless else glfw.TRUE)

        if not headless:
            mon = glfw.get_primary_monitor()
            if mon:
                vm = glfw.get_video_mode(mon)
                self.width = min(int(vm.size.width * 0.88), 1920)
                self.height = min(int(vm.size.height * 0.88), 1080)

        self.window = glfw.create_window(self.width, self.height, "Golden Sunflower Bouquet", None, None)
        if not self.window:
            glfw.terminate()
            raise RuntimeError("Failed to create OpenGL 3.3 Core window")

        glfw.make_context_current(self.window)
        if not headless:
            glfw.swap_interval(1)

        self.ctx = moderngl.create_context(require=330)
        self.fb_w, self.fb_h = glfw.get_framebuffer_size(self.window)
        if headless:
            self.fb_w, self.fb_h = self.width, self.height

        self.prog_bg = self.ctx.program(vertex_shader=QUAD_VS, fragment_shader=BG_FS)
        self.prog_mesh = self.ctx.program(vertex_shader=MESH_VS, fragment_shader=MESH_FS)
        self.prog_love = self.ctx.program(vertex_shader=LOVE_VS, fragment_shader=LOVE_FS)
        self.prog_blur = self.ctx.program(vertex_shader=QUAD_VS, fragment_shader=BLUR_FS)
        self.prog_comp = self.ctx.program(vertex_shader=QUAD_VS, fragment_shader=COMP_FS)

        atlas_bytes = build_love_words_atlas()
        self.tex_atlas = self.ctx.texture((2048, 1024), 4, atlas_bytes)
        self.tex_atlas.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.tex_atlas.build_mipmaps()

        data = build_smooth_bouquet()
        heads = data["sunflower_heads"]
        leaves = data["leaf_anchors"]
        self._head_pos = np.array([h["pos"] for h in heads], dtype=np.float32)
        self._head_yaw = np.array([h["yaw"] for h in heads], dtype=np.float32)
        self._head_pitch = np.array([h["pitch"] for h in heads], dtype=np.float32)
        self._leaf_pos = np.array(leaves, dtype=np.float32)

        quad_tri = np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0], dtype=np.float32)
        self.vbo_fsq = self.ctx.buffer(quad_tri.tobytes())
        self.vao_bg = self.ctx.vertex_array(self.prog_bg, [(self.vbo_fsq, "2f", "aPos")])
        self.vao_blur = self.ctx.vertex_array(self.prog_blur, [(self.vbo_fsq, "2f", "aPos")])
        self.vao_comp = self.ctx.vertex_array(self.prog_comp, [(self.vbo_fsq, "2f", "aPos")])

        self.vbo_mesh = self.ctx.buffer(data["mesh_verts"].tobytes())
        self.ibo_mesh = self.ctx.buffer(data["mesh_indices"].tobytes())
        self.vao_mesh = self.ctx.vertex_array(
            self.prog_mesh,
            [(self.vbo_mesh, "3f 3f 3f 4f 3f 4f", "aPos", "aNormal", "aCenter", "aMeta", "aColor", "aExtra")],
            index_buffer=self.ibo_mesh,
        )

        corner_quad = np.array([-0.5, -0.5, 0.5, -0.5, -0.5, 0.5, 0.5, 0.5], dtype=np.float32)
        self.vbo_corner = self.ctx.buffer(corner_quad.tobytes())
        self.vbo_words = self.ctx.buffer(data["word_instances"].tobytes())
        self.word_count = len(data["word_instances"])
        self.vao_love = self.ctx.vertex_array(
            self.prog_love,
            [
                (self.vbo_corner, "2f", "aCorner"),
                (self.vbo_words, "3f 3f 3f 4f 3f 4f 4f /i", "iStartPos", "iTgtPos", "iNorm", "iMeta", "iColor", "iExtra", "iTiming"),
            ],
        )

        self.prog_mesh["uHeadYaw"].write(self._head_yaw.tobytes())
        self.prog_mesh["uHeadPitch"].write(self._head_pitch.tobytes())
        self.prog_love["uHeadPos"].write(self._head_pos.tobytes())
        self.prog_love["uHeadYaw"].write(self._head_yaw.tobytes())
        self.prog_love["uHeadPitch"].write(self._head_pitch.tobytes())
        self.prog_love["uLeafPos"].write(self._leaf_pos.tobytes())
        self.prog_love["uWordAtlas"] = 0
        self.prog_blur["uSrc"] = 1
        self.prog_comp["uScene"] = 1
        self.prog_comp["uBloom"] = 2

        self._proj = np.zeros((4, 4), dtype=np.float32)
        self._view = np.zeros((4, 4), dtype=np.float32)
        self._vp = np.zeros((4, 4), dtype=np.float32)
        self._eye = np.zeros(3, dtype=np.float32)
        self._target = np.array(self.PRESETS[0][3], dtype=np.float32)
        self._goal_target = np.array(self.PRESETS[0][3], dtype=np.float32)
        self._up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        self._right = np.zeros(3, dtype=np.float32)
        self._cam_up = np.zeros(3, dtype=np.float32)

        self.yaw, self.pitch, self.dist, _ = self.PRESETS[0]
        self.goal_yaw, self.goal_pitch, self.goal_dist = self.yaw, self.pitch, self.dist
        self.sim_time = 0.0
        self.paused = False
        self.dragging = False
        self.drag_moved = False
        self.last_mx = 0.0
        self.last_my = 0.0
        self.click_time = -10.0
        self.click_pos = np.array([0.0, 3.2, 0.4], dtype=np.float32)
        self.is_fullscreen = False
        self.win_pos = (80, 60)
        self.win_size = (self.width, self.height)

        self.fbo_msaa = None
        self.fbo_hdr = None
        self.tex_hdr = None
        self.fbo_b1 = None
        self.tex_b1 = None
        self.fbo_b2 = None
        self.tex_b2 = None
        self.fbo_out = None
        self.tex_out = None
        self._rebuild_fbos(self.fb_w, self.fb_h)

        if not headless:
            self._bind_callbacks()

    def _rebuild_fbos(self, w: int, h: int) -> None:
        self.fb_w = max(64, int(w))
        self.fb_h = max(64, int(h))
        for obj in (self.fbo_msaa, self.fbo_hdr, self.tex_hdr, self.fbo_b1, self.tex_b1, self.fbo_b2, self.tex_b2, self.fbo_out, self.tex_out):
            if obj is not None:
                try:
                    obj.release()
                except Exception:
                    pass

        c_msaa = self.ctx.renderbuffer((self.fb_w, self.fb_h), components=4, samples=4, dtype="f2")
        d_msaa = self.ctx.depth_renderbuffer((self.fb_w, self.fb_h), samples=4)
        self.fbo_msaa = self.ctx.framebuffer([c_msaa], depth_attachment=d_msaa)

        self.tex_hdr = self.ctx.texture((self.fb_w, self.fb_h), 4, dtype="f2")
        self.tex_hdr.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.fbo_hdr = self.ctx.framebuffer([self.tex_hdr])

        bw, bh = max(32, self.fb_w // 4), max(32, self.fb_h // 4)
        self.tex_b1 = self.ctx.texture((bw, bh), 4, dtype="f2")
        self.tex_b1.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.fbo_b1 = self.ctx.framebuffer([self.tex_b1])

        self.tex_b2 = self.ctx.texture((bw, bh), 4, dtype="f2")
        self.tex_b2.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.fbo_b2 = self.ctx.framebuffer([self.tex_b2])

        self.tex_out = self.ctx.texture((self.fb_w, self.fb_h), 4)
        self.fbo_out = self.ctx.framebuffer([self.tex_out])
        self.bloom_w, self.bloom_h = bw, bh

    def _bind_callbacks(self) -> None:
        glfw.set_framebuffer_size_callback(self.window, lambda _w, nw, nh: self._rebuild_fbos(nw, nh) if nw > 0 and nh > 0 else None)

        def on_mouse_btn(_w, btn: int, action: int, _mods: int) -> None:
            if btn == glfw.MOUSE_BUTTON_LEFT:
                if action == glfw.PRESS:
                    self.dragging = True
                    self.drag_moved = False
                    self.last_mx, self.last_my = glfw.get_cursor_pos(self.window)
                elif action == glfw.RELEASE:
                    if self.dragging and not self.drag_moved:
                        self.click_time = self.sim_time
                        self.click_pos[0] = self._target[0]
                        self.click_pos[1] = self._target[1]
                        self.click_pos[2] = self._target[2] + 0.5
                    self.dragging = False

        def on_cursor(_w, mx: float, my: float) -> None:
            if not self.dragging:
                return
            dx, dy = mx - self.last_mx, my - self.last_my
            if abs(dx) + abs(dy) > 2.0:
                self.drag_moved = True
            self.last_mx, self.last_my = mx, my
            self.goal_yaw -= dx * 0.0055
            self.goal_pitch = clamp(self.goal_pitch + dy * 0.0045, -0.35, 1.15)

        def on_scroll(_w, _dx: float, dy: float) -> None:
            self.goal_dist = clamp(self.goal_dist * (0.91 ** dy), 2.8, 19.0)

        def on_key(_w, key: int, _sc: int, action: int, _mods: int) -> None:
            if action != glfw.PRESS:
                return
            if key == glfw.KEY_ESCAPE:
                if self.is_fullscreen:
                    self._toggle_fullscreen()
                else:
                    glfw.set_window_should_close(self.window, True)
            elif key == glfw.KEY_SPACE:
                self.paused = not self.paused
            elif key == glfw.KEY_R:
                self.sim_time = 0.0
                self.paused = False
            elif key == glfw.KEY_F:
                self._toggle_fullscreen()
            elif key in (glfw.KEY_1, glfw.KEY_2, glfw.KEY_3, glfw.KEY_4):
                p = self.PRESETS[key - glfw.KEY_1]
                self.goal_yaw, self.goal_pitch, self.goal_dist = p[0], p[1], p[2]
                self._goal_target[:] = p[3]

        glfw.set_mouse_button_callback(self.window, on_mouse_btn)
        glfw.set_cursor_pos_callback(self.window, on_cursor)
        glfw.set_scroll_callback(self.window, on_scroll)
        glfw.set_key_callback(self.window, on_key)

    def _toggle_fullscreen(self) -> None:
        if self.headless:
            return
        if not self.is_fullscreen:
            self.win_pos = glfw.get_window_pos(self.window)
            self.win_size = glfw.get_window_size(self.window)
            mon = glfw.get_primary_monitor()
            vm = glfw.get_video_mode(mon)
            glfw.set_window_monitor(self.window, mon, 0, 0, vm.size.width, vm.size.height, vm.refresh_rate)
            self.is_fullscreen = True
        else:
            glfw.set_window_monitor(self.window, None, self.win_pos[0], self.win_pos[1], self.win_size[0], self.win_size[1], 0)
            self.is_fullscreen = False

    def render_frame(self, t: float, dt: float = 0.0166, to_screen: bool = True) -> None:
        k_cam = 1.0 - math.exp(-dt * 9.0)
        self.yaw = lerp(self.yaw, self.goal_yaw, k_cam)
        self.pitch = lerp(self.pitch, self.goal_pitch, k_cam)
        self.dist = lerp(self.dist, self.goal_dist, k_cam)
        self._target[:] = self._target + (self._goal_target - self._target) * k_cam

        auto_drift = math.sin(max(0.0, t - 7.5) * 0.22) * 0.08 * smoothstep(7.5, 11.0, t)
        cy = self.yaw + auto_drift
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        self._eye[0] = self._target[0] + self.dist * cp * math.sin(cy)
        self._eye[1] = self._target[1] + self.dist * sp
        self._eye[2] = self._target[2] + self.dist * cp * math.cos(cy)

        fill_perspective(self._proj, math.radians(40.0), self.fb_w / max(self.fb_h, 1), 0.15, 75.0)
        fill_look_at(self._view, self._eye, self._target, self._up)
        np.matmul(self._view, self._proj, out=self._vp)

        self._right[0], self._right[1], self._right[2] = self._view[0, 0], self._view[1, 0], self._view[2, 0]
        self._cam_up[0], self._cam_up[1], self._cam_up[2] = self._view[0, 1], self._view[1, 1], self._view[2, 1]

        vp_bytes = self._vp.tobytes()
        eye_bytes = self._eye.tobytes()

        self.fbo_msaa.use()
        self.ctx.viewport = (0, 0, self.fb_w, self.fb_h)
        self.ctx.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.BLEND)
        self.vao_bg.render(moderngl.TRIANGLE_STRIP)

        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.depth_func = "<="
        self.ctx.depth_mask = True
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)

        self.prog_mesh["uViewProj"].write(vp_bytes)
        self.prog_mesh["uTime"].value = float(t)
        self.prog_mesh["uCamPos"].write(eye_bytes)
        self.vao_mesh.render(moderngl.TRIANGLES)

        self.ctx.depth_mask = False
        self.tex_atlas.use(location=0)
        self.prog_love["uViewProj"].write(vp_bytes)
        self.prog_love["uCamRight"].write(self._right.tobytes())
        self.prog_love["uCamUp"].write(self._cam_up.tobytes())
        self.prog_love["uCamPos"].write(eye_bytes)
        self.prog_love["uTime"].value = float(t)
        self.prog_love["uClickTime"].value = float(self.click_time)
        self.prog_love["uClickPos"].write(self.click_pos.tobytes())
        self.vao_love.render(moderngl.TRIANGLE_STRIP, instances=self.word_count)
        self.ctx.depth_mask = True

        self.ctx.copy_framebuffer(self.fbo_hdr, self.fbo_msaa)

        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.BLEND)
        self.ctx.viewport = (0, 0, self.bloom_w, self.bloom_h)

        self.fbo_b2.use()
        self.tex_hdr.use(location=1)
        self.prog_blur["uStep"].value = (1.15 / self.bloom_w, 0.0)
        self.prog_blur["uThresh"].value = 0.24
        self.vao_blur.render(moderngl.TRIANGLE_STRIP)

        self.fbo_b1.use()
        self.tex_b2.use(location=1)
        self.prog_blur["uStep"].value = (0.0, 1.15 / self.bloom_h)
        self.prog_blur["uThresh"].value = 0.0
        self.vao_blur.render(moderngl.TRIANGLE_STRIP)

        if to_screen:
            self.ctx.screen.use()
        else:
            self.fbo_out.use()
        self.ctx.viewport = (0, 0, self.fb_w, self.fb_h)
        self.tex_hdr.use(location=1)
        self.tex_b1.use(location=2)
        self.vao_comp.render(moderngl.TRIANGLE_STRIP)

    def snapshot_bgr(self, t: float, preset: int = 0) -> np.ndarray:
        p = self.PRESETS[preset]
        self.yaw = self.goal_yaw = p[0]
        self.pitch = self.goal_pitch = p[1]
        self.dist = self.goal_dist = p[2]
        self._target[:] = p[3]
        self._goal_target[:] = p[3]
        self.sim_time = float(t)
        self.render_frame(float(t), dt=0.0, to_screen=False)
        raw = self.fbo_out.read(components=3, alignment=1)
        rgb = np.frombuffer(raw, dtype=np.uint8).reshape((self.fb_h, self.fb_w, 3))
        rgb = np.flipud(rgb)
        return rgb[:, :, ::-1].copy()

    def run(self) -> None:
        last = time.perf_counter()
        while not glfw.window_should_close(self.window):
            glfw.poll_events()
            now = time.perf_counter()
            dt = min(now - last, 0.05)
            last = now
            if not self.paused:
                self.sim_time += dt
            self.render_frame(self.sim_time, dt=dt, to_screen=True)
            glfw.swap_buffers(self.window)
        glfw.terminate()


def main() -> None:
    parser = argparse.ArgumentParser(description="Golden Sunflower Bouquet — OpenGL 3.3 Core Edition")
    parser.add_argument("--snapshot", action="store_true", help="Render PNG frames offscreen and exit")
    parser.add_argument("--out-dir", type=str, default=os.path.dirname(os.path.abspath(__file__)), help="Snapshot directory")
    parser.add_argument("--time", type=float, default=10.5, help="Single snapshot time in seconds")
    parser.add_argument("--preset", type=int, default=0, help="Camera preset 0..3")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    args = parser.parse_args()

    if args.snapshot:
        app = GoldenSunflowerApp(width=args.width, height=args.height, headless=True)
        bgr = app.snapshot_bgr(args.time, preset=args.preset)
        out_path = os.path.join(args.out_dir, f"sunflower_t{args.time:.1f}.png")
        Image.fromarray(bgr[:, :, ::-1]).save(out_path)
        print(f"Saved snapshot -> {out_path}")
        glfw.terminate()
    else:
        app = GoldenSunflowerApp(headless=False)
        app.run()


if __name__ == "__main__":
    main()
