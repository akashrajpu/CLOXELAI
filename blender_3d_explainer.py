"""
blender_3d_explainer.py — Pure Code-Driven 3D Blender-Style Motion Graphics Engine
==================================================================================
Zero stock photos, zero random web cutouts. 100% procedurally animated 3D visuals
rendered from code using true 3D perspective camera projection (`Camera3D`),
Z-sorted directional shaded 3D meshes & shadows, 3D studio floor grids, 2.5D
perspective-tilted tactical maps & shallow-DOF dossier sheets, 3D wireframe
terrain cutaways, orbiting neural networks, and smooth quintic camera curves.
"""

import os
import gc
import math
import random
import subprocess
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

from motion_ae_runtime import (
    FPS_DEFAULT,
    StreamingVideoDecoder,
    apply_color_filter,
    apply_vignette_and_burn,
    draw_kinetic_subtitle,
    ease_in_out_cubic,
    ease_in_out_quint,
    ease_out_cubic,
    has_devanagari,
    lerp,
    load_font,
    mix_scene_audio_with_sfx,
    release_memory,
    spring_overshoot,
)


# ---------------------------------------------------------------------------
# 1. TRUE 3D CAMERA & PERSPECTIVE PROJECTION + PERSPECTIVE WARP HELPERS
# ---------------------------------------------------------------------------

class Camera3D:
    """Right-handed 3D camera looking toward target with smooth perspective projection."""

    def __init__(
        self,
        pos: Tuple[float, float, float] = (0.0, 3.5, -9.5),
        target: Tuple[float, float, float] = (0.0, 1.0, 0.0),
        fov_deg: float = 48.0,
        width: int = 1280,
        height: int = 720,
    ):
        self.pos = np.array(pos, dtype=np.float64)
        self.target = np.array(target, dtype=np.float64)
        self.width = float(width)
        self.height = float(height)
        self.focal = (height * 0.5) / math.tan(math.radians(fov_deg * 0.5))

        fwd = self.target - self.pos
        fn = np.linalg.norm(fwd)
        self.fwd = fwd / max(1e-8, fn)

        up_ref = np.array([0.0, 1.0, 0.0], dtype=np.float64)
        right = np.cross(up_ref, self.fwd)
        rn = np.linalg.norm(right)
        if rn < 1e-6:
            right = np.array([1.0, 0.0, 0.0], dtype=np.float64)
        else:
            right /= rn
        self.right = right
        self.up = np.cross(self.fwd, self.right)

    def project(self, pts_xyz: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Projects Nx3 points -> (u_px, v_px, cam_z)."""
        pts = np.atleast_2d(pts_xyz).astype(np.float64)
        rel = pts - self.pos[None, :]
        cx = rel @ self.right
        cy = rel @ self.up
        cz = rel @ self.fwd
        cz_safe = np.maximum(0.15, cz)
        u = self.width * 0.5 + (cx / cz_safe) * self.focal
        v = self.height * 0.5 - (cy / cz_safe) * self.focal
        return u, v, cz

    def project_pt(self, x: float, y: float, z: float) -> Tuple[float, float, float]:
        rel = np.array([x, y, z], dtype=np.float64) - self.pos
        cx = float(rel @ self.right)
        cy = float(rel @ self.up)
        cz = float(rel @ self.fwd)
        cz_safe = max(0.15, cz)
        u = self.width * 0.5 + (cx / cz_safe) * self.focal
        v = self.height * 0.5 - (cy / cz_safe) * self.focal
        return u, v, cz


def _find_perspective_coeffs(src_pts: List[Tuple[float, float]], dst_pts: List[Tuple[float, float]]) -> Tuple[float, ...]:
    """Computes 8-coefficient PIL PERSPECTIVE inverse mapping from dst_pts -> src_pts."""
    matrix = []
    for p_dst, p_src in zip(dst_pts, src_pts):
        x, y = p_dst
        X, Y = p_src
        matrix.append([x, y, 1, 0, 0, 0, -X * x, -X * y])
        matrix.append([0, 0, 0, x, y, 1, -Y * x, -Y * y])
    A = np.array(matrix, dtype=np.float64)
    B = np.array(src_pts, dtype=np.float64).reshape(8)
    coeffs = np.linalg.solve(A, B)
    return tuple(float(c) for c in coeffs)


def warp_rgba_perspective(src_rgba: Image.Image, dst_quad: List[Tuple[float, float]], out_size: Tuple[int, int]) -> Image.Image:
    """Warps a 2D RGBA surface onto an arbitrary 3D-projected screen quad."""
    sw, sh = src_rgba.size
    src_quad = [(0.0, 0.0), (float(sw), 0.0), (float(sw), float(sh)), (0.0, float(sh))]
    coeffs = _find_perspective_coeffs(src_quad, dst_quad)
    return src_rgba.transform(out_size, Image.Transform.PERSPECTIVE, coeffs, resample=Image.Resampling.BILINEAR)


def _shade_color(rgb: Tuple[int, int, int], factor: float, glow_add: int = 0) -> Tuple[int, int, int]:
    return (
        max(0, min(255, int(rgb[0] * factor + glow_add))),
        max(0, min(255, int(rgb[1] * factor + glow_add))),
        max(0, min(255, int(rgb[2] * factor + glow_add))),
    )


# ---------------------------------------------------------------------------
# 2. 3D STUDIO LIGHTING BACKDROP & PERSPECTIVE FLOOR GRID
# ---------------------------------------------------------------------------

def render_blender_studio_bg(w: int, h: int, palette: str = "crimson_studio") -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w * 0.5) / max(1.0, w * 0.5)
    ny = (yy - h * 0.42) / max(1.0, h * 0.55)
    rad = np.sqrt(nx * nx + ny * ny)
    spot = np.clip(1.0 - rad * 0.85, 0.0, 1.0) ** 1.9

    rng = np.random.default_rng(77)
    grain = rng.normal(0.0, 2.2, size=(h, w, 1)).astype(np.float32)

    palettes = {
        "crimson_studio": ((12, 8, 16), (118, 22, 34)),
        "tactical_slate": ((9, 15, 22), (24, 68, 86)),
        "cyber_indigo": ((10, 8, 26), (56, 36, 128)),
        "warm_tungsten": ((14, 12, 14), (110, 68, 24)),
        "teal_obsidian": ((7, 16, 24), (18, 84, 108)),
        "archival_charcoal": ((18, 16, 15), (68, 58, 46)),
    }
    base_rgb, glow_rgb = palettes.get(palette, palettes["teal_obsidian"])
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for ch in range(3):
        arr[:, :, ch] = base_rgb[ch] + glow_rgb[ch] * spot
    # Dark horizon vignette gradient
    horizon_fade = np.clip((yy - h * 0.35) / max(1.0, h * 0.65), 0.0, 1.0)
    arr *= (1.0 - 0.32 * horizon_fade)[:, :, None]
    arr = np.clip(arr + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def draw_3d_ground_grid(
    canvas: Image.Image,
    cam: Camera3D,
    y_floor: float = 0.0,
    x_range: Tuple[float, float] = (-9.0, 9.0),
    z_range: Tuple[float, float] = (-3.0, 14.0),
    step: float = 1.0,
    grid_rgb: Tuple[int, int, int] = (75, 195, 255),
):
    d = ImageDraw.Draw(canvas, "RGBA")
    x0, x1 = x_range
    z0, z1 = z_range

    # Subtle glowing horizon line
    hl_l = cam.project_pt(x0 * 1.4, y_floor, z1)
    hl_r = cam.project_pt(x1 * 1.4, y_floor, z1)
    if hl_l[2] > 0.2 and hl_r[2] > 0.2:
        d.line([(hl_l[0], hl_l[1]), (hl_r[0], hl_r[1])], fill=(*grid_rgb, 65), width=2)

    # Lines along Z
    x = x0
    while x <= x1 + 1e-6:
        is_major = abs(round(x / 3.0) * 3.0 - x) < 0.05
        p_near = cam.project_pt(x, y_floor, z0)
        p_far = cam.project_pt(x, y_floor, z1)
        if p_near[2] > 0.2 and p_far[2] > 0.2:
            alpha = 68 if is_major else 28
            d.line([(p_near[0], p_near[1]), (p_far[0], p_far[1])], fill=(*grid_rgb, alpha), width=2 if is_major else 1)
        x += step

    # Lines along X (depth-faded)
    z = z0
    while z <= z1 + 1e-6:
        depth_norm = max(0.0, min(1.0, (z - z0) / max(0.1, z1 - z0)))
        fade = int((1.0 - depth_norm * 0.72) * 58)
        p_l = cam.project_pt(x0, y_floor, z)
        p_r = cam.project_pt(x1, y_floor, z)
        if p_l[2] > 0.2 and p_r[2] > 0.2 and fade > 6:
            d.line([(p_l[0], p_l[1]), (p_r[0], p_r[1])], fill=(*grid_rgb, fade), width=1)
        z += step


# ---------------------------------------------------------------------------
# 3. Z-SORTED 3D SHADED PRISMS / BARS + CAST FLOOR SHADOWS
# ---------------------------------------------------------------------------

def draw_3d_box(
    canvas: Image.Image,
    cam: Camera3D,
    center_xyz: Tuple[float, float, float],
    size_xyz: Tuple[float, float, float],
    base_rgb: Tuple[int, int, int],
    rim_rgb: Optional[Tuple[int, int, int]] = None,
    cast_shadow: bool = True,
    alpha: int = 248,
):
    """Renders a true 3D lit box with backface culling, directional diffuse shading, rim highlight & floor shadow."""
    cx, cy, cz = center_xyz
    sx, sy, sz = size_xyz[0] * 0.5, size_xyz[1] * 0.5, size_xyz[2] * 0.5
    if sy <= 0.01:
        return

    d = ImageDraw.Draw(canvas, "RGBA")

    # Floor contact shadow
    if cast_shadow:
        sh_pts = np.array([
            [cx - sx * 1.15, 0.01, cz - sz * 1.15],
            [cx + sx * 1.35, 0.01, cz - sz * 1.05],
            [cx + sx * 1.35, 0.01, cz + sz * 1.35],
            [cx - sx * 1.05, 0.01, cz + sz * 1.35],
        ], dtype=np.float64)
        su, sv, scz = cam.project(sh_pts)
        if np.all(scz > 0.2):
            d.polygon([(su[i], sv[i]) for i in range(4)], fill=(0, 0, 0, 95))

    verts = np.array([
        [cx - sx, cy - sy, cz - sz],
        [cx + sx, cy - sy, cz - sz],
        [cx + sx, cy + sy, cz - sz],
        [cx - sx, cy + sy, cz - sz],
        [cx - sx, cy - sy, cz + sz],
        [cx + sx, cy - sy, cz + sz],
        [cx + sx, cy + sy, cz + sz],
        [cx - sx, cy + sy, cz + sz],
    ], dtype=np.float64)
    u, v, zc = cam.project(verts)
    if np.any(zc < 0.2):
        return

    # Face definitions with outward normal vectors
    faces = [
        ((0, 1, 2, 3), np.array([0.0, 0.0, -1.0])),   # front
        ((5, 4, 7, 6), np.array([0.0, 0.0, 1.0])),    # back
        ((4, 0, 3, 7), np.array([-1.0, 0.0, 0.0])),   # left
        ((1, 5, 6, 2), np.array([1.0, 0.0, 0.0])),    # right
        ((3, 2, 6, 7), np.array([0.0, 1.0, 0.0])),    # top
        ((4, 5, 1, 0), np.array([0.0, -1.0, 0.0])),   # bottom
    ]
    light_dir = np.array([-0.42, 0.85, -0.52], dtype=np.float64)
    light_dir /= np.linalg.norm(light_dir)

    visible_faces = []
    for idxs, norm in faces:
        f_center = verts[list(idxs)].mean(axis=0)
        to_cam = cam.pos - f_center
        if float(np.dot(norm, to_cam)) > 0.0:
            diff = max(0.0, float(np.dot(norm, light_dir)))
            shade = 0.42 + 0.68 * diff
            avg_z = float(zc[list(idxs)].mean())
            visible_faces.append((avg_z, idxs, shade, norm))

    visible_faces.sort(key=lambda item: item[0], reverse=True)
    rim_col = rim_rgb or _shade_color(base_rgb, 1.35, 35)
    for _, idxs, shade, norm in visible_faces:
        col = _shade_color(base_rgb, shade)
        poly = [(u[i], v[i]) for i in idxs]
        d.polygon(poly, fill=(*col, alpha), outline=(*rim_col, 155 if norm[1] > 0.5 else 75))


# ---------------------------------------------------------------------------
# 4. PROCEDURAL VECTOR EXPLAINER PRIMITIVES (MAPS, DONUT, PEOPLE, ICONS)
# ---------------------------------------------------------------------------

# Clean simplified vector outline of India (normalized 0..1 coordinates)
INDIA_MAP_NORM: List[Tuple[float, float]] = [
    (0.41, 0.04), (0.48, 0.07), (0.50, 0.13), (0.46, 0.19), (0.54, 0.25),
    (0.64, 0.28), (0.71, 0.25), (0.76, 0.30), (0.88, 0.24), (0.95, 0.31),
    (0.90, 0.42), (0.85, 0.46), (0.81, 0.38), (0.74, 0.40), (0.72, 0.48),
    (0.64, 0.56), (0.54, 0.68), (0.47, 0.84), (0.42, 0.96), (0.37, 0.87),
    (0.32, 0.72), (0.28, 0.57), (0.19, 0.52), (0.14, 0.44), (0.22, 0.38),
    (0.24, 0.29), (0.33, 0.20), (0.31, 0.11),
]

UP_BIHAR_BELT_NORM: List[Tuple[float, float]] = [
    (0.44, 0.26), (0.56, 0.29), (0.70, 0.31), (0.73, 0.38),
    (0.64, 0.41), (0.52, 0.39), (0.43, 0.35),
]


def draw_human_glyph(d: ImageDraw.ImageDraw, cx: int, cy: int, scale: float, fill_rgba: Tuple[int, int, int, int]):
    r_h = max(3, int(5.5 * scale))
    bw = max(5, int(9.0 * scale))
    bh = max(7, int(13.0 * scale))
    d.ellipse((cx - r_h, cy - bh - r_h, cx + r_h, cy - bh + r_h), fill=fill_rgba)
    d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2 + 2), radius=max(2, bw // 3), fill=fill_rgba)


def draw_donut_gauge(
    canvas: Image.Image,
    cx: int,
    cy: int,
    radius: int,
    pct: float,
    prog: float,
    accent: Tuple[int, int, int],
    label: str = "WORLD SHARE",
):
    d = ImageDraw.Draw(canvas, "RGBA")
    thick = max(14, int(radius * 0.24))
    box = (cx - radius, cy - radius, cx + radius, cy + radius)
    # Dark glass base plate
    d.ellipse((cx - radius - 14, cy - radius - 14, cx + radius + 14, cy + radius + 14), fill=(12, 16, 26, 175), outline=(255, 255, 255, 35), width=2)
    d.arc(box, start=0, end=360, fill=(45, 55, 78, 170), width=thick)
    cur_pct = pct * ease_out_cubic(prog)
    sweep = max(4, int(360.0 * (cur_pct / 100.0)))
    d.arc(box, start=-90, end=-90 + sweep, fill=(*accent, 250), width=thick)
    # Outer glow tick
    ang = math.radians(-90 + sweep)
    tx, ty = cx + math.cos(ang) * radius, cy + math.sin(ang) * radius
    d.ellipse((tx - thick // 2, ty - thick // 2, tx + thick // 2, ty + thick // 2), fill=(255, 255, 255, 235))

    f_num = load_font(max(26, int(radius * 0.44)), "condensed")
    f_sub = load_font(max(12, int(radius * 0.14)), "bold")
    num_str = f"{cur_pct:.1f}%" if pct % 1 else f"{int(round(cur_pct))}%"
    d.text((cx, cy - int(radius * 0.08)), num_str, font=f_num, fill=(255, 255, 255, 255), anchor="mm")
    d.text((cx, cy + int(radius * 0.28)), label.upper()[:18], font=f_sub, fill=(*accent, 235), anchor="mm")


# ---------------------------------------------------------------------------
# 5. SIX PROCEDURAL 3D BLENDER EXPLAINER SCENE RENDERERS
# ---------------------------------------------------------------------------

def _normalize_bars(raw_bars: Any, accent: Tuple[int, int, int], max_bars: int = 4) -> List[Dict[str, Any]]:
    """Normalizes int/float/dict bar entries into clean 3D bar specs scaled to 0.55..3.0 height."""
    if not raw_bars or not isinstance(raw_bars, (list, tuple)):
        return [
            {"label": "1950", "value": 0.9, "display": "360M", "color": (95, 165, 235)},
            {"label": "1990", "value": 1.8, "display": "870M", "color": (245, 170, 65)},
            {"label": "2025", "value": 2.9, "display": "1.44B", "color": accent},
        ]
    palette = [(95, 165, 235), (245, 170, 65), accent, (135, 215, 165)]
    parsed: List[Dict[str, Any]] = []
    for i, item in enumerate(list(raw_bars)[:max_bars]):
        if isinstance(item, dict):
            try:
                v = float(item.get("value", 1.0))
            except Exception:
                v = 1.0
            parsed.append({
                "label": str(item.get("label", f"#{i+1}")),
                "raw_v": max(0.05, v),
                "display": str(item.get("display", item.get("value", ""))),
                "color": tuple(item.get("color", palette[i % len(palette)])),
            })
        elif isinstance(item, (int, float)):
            v = float(item)
            parsed.append({
                "label": f"#{i+1}",
                "raw_v": max(0.05, v),
                "display": str(int(v) if v == int(v) else round(v, 1)),
                "color": palette[i % len(palette)],
            })
    if not parsed:
        return _normalize_bars(None, accent, max_bars)
    vmax = max(b["raw_v"] for b in parsed) or 1.0
    for b in parsed:
        b["value"] = 0.55 + 2.45 * (b["raw_v"] / vmax)
    return parsed


def render_scene_crisis_pillars_donut(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any]
) -> Image.Image:
    """
    3D Tilted Studio Grid + Extruded 3D Comparison Bars + Rising Shadows + Animated Donut Gauge
    + 10x5 Crowd Icon Matrix lighting up dynamically.
    """
    t_norm = max(0.0, min(1.0, t / max(0.1, dur)))
    e = ease_in_out_quint(t_norm)
    accent = tuple(spec.get("accent_rgb", (255, 78, 68)))

    canvas = render_blender_studio_bg(w, h, spec.get("palette", "crimson_studio"))
    cam = Camera3D(
        pos=(lerp(-1.4, 0.9, e), lerp(4.4, 3.6, e), lerp(-10.5, -8.8, e)),
        target=(0.3, 1.35, 1.8),
        fov_deg=44.0,
        width=w,
        height=h,
    )
    draw_3d_ground_grid(canvas, cam, y_floor=0.0, grid_rgb=accent)

    # Draw 3D extruded rising comparison bars on left-center floor
    bars = _normalize_bars(spec.get("bars"), accent, max_bars=4)
    d = ImageDraw.Draw(canvas, "RGBA")
    f_val = load_font(max(16, int(h * 0.028)), "bold")
    f_lbl = load_font(max(15, int(h * 0.024)), "bold")

    span_x = 1.35 if len(bars) >= 4 else 1.55
    start_bx = -3.4 if len(bars) <= 3 else -3.8
    for i, b in enumerate(bars):
        bx = start_bx + i * span_x
        bz = 2.0
        target_h = max(0.45, min(3.2, float(b["value"])))
        bar_prog = spring_overshoot(max(0.0, t - i * 0.22), settle_time=0.65)
        cur_h = max(0.04, target_h * min(1.06, bar_prog))
        col = tuple(b["color"])
        draw_3d_box(canvas, cam, center_xyz=(bx, cur_h * 0.5, bz), size_xyz=(0.85, cur_h, 0.85), base_rgb=col)

        # Floating top value + floor label projected cleanly via Camera3D
        tu, tv, tz = cam.project_pt(bx, cur_h + 0.42, bz)
        lu, lv, lz = cam.project_pt(bx, -0.15, bz - 0.85)
        if tz > 0.2 and bar_prog > 0.2:
            d.text((tu, tv), str(b.get("display", "")), font=f_val, fill=(255, 255, 255, int(255 * min(1.0, bar_prog))), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))
        if lz > 0.2:
            d.text((lu, lv), str(b.get("label", "")), font=f_lbl, fill=(220, 230, 245, 235), anchor="mm")

    # Right side: Glassmorphic Donut Stat Gauge + Human Crowd Ratio Matrix
    stat_pct = float(spec.get("stat_percent", 14.0))
    stat_lbl = str(spec.get("stat_label", "GLOBAL SHARE"))
    gx = int(w * 0.74)
    gy = int(h * 0.39)
    draw_donut_gauge(canvas, gx, gy, radius=int(min(w, h) * 0.145), pct=stat_pct, prog=min(1.0, t / 1.4), accent=accent, label=stat_lbl)

    # Human ratio grid (20 icons below donut)
    total_icons = 20
    lit_count = max(1, int(round(total_icons * (stat_pct / 100.0))))
    reveal_p = ease_out_cubic(min(1.0, max(0.0, t - 0.5) / 1.4))
    cols = 10
    start_ix = gx - int((cols - 1) * 14)
    start_iy = int(h * 0.65)
    d.rounded_rectangle((start_ix - 24, start_iy - 34, start_ix + (cols - 1) * 28 + 24, start_iy + 50), radius=12, fill=(10, 14, 24, 175), outline=(*accent, 110), width=2)
    for k in range(total_icons):
        col_i = k % cols
        row_i = k // cols
        ix = start_ix + col_i * 28
        iy = start_iy + row_i * 26
        is_lit = k < int(lit_count * reveal_p + 0.5)
        col_g = (*accent, 255) if is_lit else (85, 95, 115, 140)
        draw_human_glyph(d, ix, iy, scale=0.85, fill_rgba=col_g)

    return canvas


def render_scene_map_3d_tactical(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any]
) -> Image.Image:
    """
    2.5D Tilted Vector Map Table + Topographic Contours + Highlighted Belt + Rising 3D Beacon Pins + Trajectory Arc.
    """
    t_norm = max(0.0, min(1.0, t / max(0.1, dur)))
    e = ease_in_out_quint(t_norm)
    accent = tuple(spec.get("accent_rgb", (255, 175, 58)))

    canvas = render_blender_studio_bg(w, h, spec.get("palette", "tactical_slate"))
    cam = Camera3D(
        pos=(lerp(-0.9, 1.1, e), lerp(5.2, 4.1, e), lerp(-8.8, -7.4, e)),
        target=(0.0, 0.2, 1.5),
        fov_deg=44.0,
        width=w,
        height=h,
    )
    draw_3d_ground_grid(canvas, cam, y_floor=0.0, grid_rgb=(70, 165, 155))

    # Build crisp flat 2D vector India tactical map onto offscreen RGBA & perspective-warp onto 3D ground plane!
    mw, mh = 720, 720
    map_surf = Image.new("RGBA", (mw, mh), (12, 24, 34, 210))
    md = ImageDraw.Draw(map_surf, "RGBA")
    # Tactical grid + contour rings
    for r_c in range(90, 420, 75):
        md.ellipse((mw // 2 - r_c, mh // 2 - r_c, mw // 2 + r_c, mh // 2 + r_c), outline=(72, 185, 175, 42), width=2)

    india_poly = [(int(px * mw), int(py * mh)) for px, py in INDIA_MAP_NORM]
    md.polygon(india_poly, fill=(32, 68, 86, 235), outline=(105, 235, 220, 240))
    # Highlight regional belt (e.g. UP-Bihar / Tactical Hotspot)
    belt_poly = [(int(px * mw), int(py * mh)) for px, py in UP_BIHAR_BELT_NORM]
    pulse = int(165 + 75 * math.sin(t * 5.0))
    md.polygon(belt_poly, fill=(*accent, pulse), outline=(255, 240, 190, 255))

    # Warp map_surf onto 3D ground quad [-3.8..+3.8, y=0.04, z=-1.8..+5.8]
    quad_3d = np.array([
        [-3.8, 0.04, 5.6],
        [3.8, 0.04, 5.6],
        [3.8, 0.04, -1.8],
        [-3.8, 0.04, -1.8],
    ], dtype=np.float64)
    qu, qv, qz = cam.project(quad_3d)
    if np.all(qz > 0.2):
        warped_map = warp_rgba_perspective(map_surf, [(qu[i], qv[i]) for i in range(4)], (w, h))
        canvas.alpha_composite(warped_map)

    # 3D extruded density pillars & tactical arc rising UP from map coordinates!
    pins = spec.get("map_pins") or [
        {"label": "UP + BIHAR", "x": 0.45, "z": 2.8, "h": 2.1, "tag": "HIGH DENSITY"},
        {"label": "MAHARASHTRA", "x": -1.25, "z": 1.2, "h": 1.4, "tag": "URBAN HUB"},
        {"label": "SOUTH CORRIDOR", "x": -0.45, "z": -0.5, "h": 1.1, "tag": "GROWTH"},
    ]
    d = ImageDraw.Draw(canvas, "RGBA")
    f_pin = load_font(max(14, int(h * 0.024)), "bold")
    pin_tops = []
    for idx_p, pin in enumerate(pins):
        if not isinstance(pin, dict):
            continue
        if "x" in pin and "z" in pin:
            px, pz = float(pin.get("x", 0.0)), float(pin.get("z", 1.5))
        elif "lat" in pin and "lon" in pin:
            # Map geographic (lat/lon over India) cleanly onto 3D map quad
            px = max(-2.8, min(2.8, (float(pin["lon"]) - 82.0) * 0.19))
            pz = max(-1.2, min(4.2, (float(pin["lat"]) - 21.0) * 0.22 + 1.5))
        else:
            px, pz = (-1.0 + idx_p * 1.4), (2.2 - idx_p * 0.6)
        ph = float(pin.get("h", max(1.1, 2.0 - idx_p * 0.38))) * min(1.05, spring_overshoot(max(0.0, t - idx_p * 0.25), settle_time=0.6))
        if ph > 0.05:
            draw_3d_box(canvas, cam, (px, ph * 0.5 + 0.05, pz), (0.42, ph, 0.42), base_rgb=accent if idx_p == 0 else (56, 200, 255))
        pu, pv, pzc = cam.project_pt(px, ph + 0.45, pz)
        if pzc > 0.2:
            pin_tops.append((pu, pv))
            ring_r = int(12 + 6 * math.sin(t * 4.0 + idx_p))
            bu, bv, _ = cam.project_pt(px, 0.08, pz)
            d.ellipse((bu - ring_r, bv - ring_r // 2, bu + ring_r, bv + ring_r // 2), outline=(*accent, 210), width=2)
            lbl = f"{pin.get('label', '')}: {pin.get('tag', '')}".strip(": ")
            tb = d.textbbox((0, 0), lbl, font=f_pin)
            bw, bh = (tb[2] - tb[0]) + 18, (tb[3] - tb[1]) + 10
            d.rounded_rectangle((pu - bw // 2, pv - bh // 2, pu + bw // 2, pv + bh // 2), radius=8, fill=(10, 14, 24, 225), outline=(*accent, 235), width=2)
            d.text((pu, pv), lbl, font=f_pin, fill=(255, 255, 255, 255), anchor="mm")

    # Animated 3D trajectory arc connecting pin 0 -> pin 1
    if len(pin_tops) >= 2 and t > 0.6:
        p0, p1 = pin_tops[0], pin_tops[1]
        ctrl = ((p0[0] + p1[0]) * 0.5, min(p0[1], p1[1]) - h * 0.14)
        arc_p = ease_out_cubic(min(1.0, (t - 0.6) / 1.1))
        steps = max(2, int(28 * arc_p))
        pts = []
        for s_i in range(steps + 1):
            u_a = s_i / 28.0
            ax = (1 - u_a) ** 2 * p0[0] + 2 * (1 - u_a) * u_a * ctrl[0] + u_a ** 2 * p1[0]
            ay = (1 - u_a) ** 2 * p0[1] + 2 * (1 - u_a) * u_a * ctrl[1] + u_a ** 2 * p1[1]
            pts.append((ax, ay))
        if len(pts) >= 2:
            d.line(pts, fill=(*accent, 235), width=4)

    return canvas


def render_scene_dossier_3d_highlighter(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any]
) -> Image.Image:
    """
    Dhruv Rathee / Prof Of How Shallow-DOF 3D Tilted Newspaper/Report Dossier
    with sweeping camera pan and live yellow marker highlight brush.
    """
    t_norm = max(0.0, min(1.0, t / max(0.1, dur)))
    e = ease_in_out_quint(t_norm)
    accent = tuple(spec.get("accent_rgb", (245, 195, 70)))

    canvas = render_blender_studio_bg(w, h, "archival_charcoal")

    # Generate high-resolution crisp vector newspaper/dossier sheet in memory
    dw, dh = 1080, 760
    doc = Image.new("RGBA", (dw, dh), (235, 226, 206, 255))
    dd = ImageDraw.Draw(doc, "RGBA")
    dd.rectangle((26, 24, dw - 26, dh - 24), outline=(55, 48, 40, 220), width=4)
    dd.line((26, 94, dw - 26, 94), fill=(40, 35, 28, 220), width=4)

    f_mast = load_font(30, "serif")
    f_h = load_font(44, "serif")
    f_body = load_font(26, "serif")
    f_hi = load_font(32, "bold")

    year_tag = str(spec.get("year_badge", "ARCHIVE"))
    dd.text((48, 44), f"HISTORICAL DOSSIER  •  {year_tag} ARCHIVE RECORD", font=f_mast, fill=(38, 34, 28, 230))
    doc_title = str(spec.get("headline", "DEMOGRAPHIC & POLICY EVIDENCE")).upper()
    dd.text((48, 120), doc_title[:42], font=f_h, fill=(22, 20, 18, 255))

    # Muted archival columns background
    for col in range(3):
        cx0 = 48 + col * 338
        for row in range(9):
            ry = 200 + row * 54
            dd.rectangle((cx0, ry, cx0 + 295, ry + 14), fill=(155, 146, 132, 95))

    # Focal evidence card band in center of dossier with animated highlighter sweep
    ev_lines = spec.get("dossier_lines") or [
        "OFFICIAL RECORDS SHOW RAPID SHIFT IN RESOURCE RATIO",
        str(spec.get("highlight_word", "KEY TURNING POINT")).upper(),
        "POPULATION & ECONOMIC DATA REVEALED IN ARCHIVES",
    ]
    dd.rounded_rectangle((64, 290, dw - 64, 540), radius=10, fill=(246, 240, 226, 250), outline=(85, 72, 55, 180), width=3)
    sweep_p = ease_out_cubic(min(1.0, max(0.0, t - 0.35) / 1.4))

    for li, line_txt in enumerate(ev_lines[:3]):
        ly = 325 + li * 66
        txt_s = str(line_txt)[:48]
        if li == 1:
            tb = dd.textbbox((0, 0), txt_s, font=f_hi)
            tw = tb[2] - tb[0]
            hi_w = int((tw + 28) * sweep_p)
            if hi_w > 6:
                dd.rounded_rectangle((96, ly - 8, 96 + hi_w, ly + 44), radius=6, fill=(255, 224, 52, 215))
            dd.text((110, ly), txt_s, font=f_hi, fill=(18, 18, 18, 255))
            if sweep_p > 0.8:
                dd.ellipse((86, ly - 14, 118 + tw, ly + 50), outline=(215, 42, 42, int(230 * (sweep_p - 0.8) * 5.0)), width=4)
        else:
            dd.text((110, ly), txt_s, font=f_body, fill=(45, 42, 36, 235))

    # Red archive seal
    dd.rounded_rectangle((dw - 260, dh - 140, dw - 58, dh - 64), radius=8, outline=(195, 38, 38, 220), width=5)
    dd.text((dw - 159, dh - 102), "VERIFIED RECORD", font=load_font(20, "bold"), fill=(195, 38, 38, 220), anchor="mm")

    # Perspective-tilt the dossier in 3D space with Camera3D glide
    cam = Camera3D(
        pos=(lerp(-1.2, 1.0, e), lerp(2.2, 1.8, e), lerp(-6.2, -5.0, e)),
        target=(0.0, 0.5, 0.6),
        fov_deg=44.0,
        width=w,
        height=h,
    )
    quad_3d = np.array([
        [-3.4, 2.35, 1.6],
        [3.4, 2.35, 0.9],
        [3.4, -0.75, -0.1],
        [-3.4, -0.75, 0.6],
    ], dtype=np.float64)
    qu, qv, qz = cam.project(quad_3d)
    if np.all(qz > 0.2):
        # Soft drop shadow behind floating sheet
        sh_pts = [(qu[i] + 14, qv[i] + 22) for i in range(4)]
        ImageDraw.Draw(canvas, "RGBA").polygon(sh_pts, fill=(0, 0, 0, 125))
        warped = warp_rgba_perspective(doc, [(qu[i], qv[i]) for i in range(4)], (w, h))
        # Apply authentic shallow Depth-Of-Field blur at top & bottom bands!
        soft = warped.filter(ImageFilter.GaussianBlur(8))
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rectangle((0, int(h * 0.26), w, int(h * 0.72)), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(42))
        comp = Image.composite(warped, soft, mask)
        canvas.alpha_composite(comp)

    return canvas


def render_scene_terrain_3d_cutaway(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any]
) -> Image.Image:
    """
    Dhruv Rathee -e72F_bBcqA 3D Wireframe Terrain & Stress Cutaway + Animated Gap Metrics.
    """
    t_norm = max(0.0, min(1.0, t / max(0.1, dur)))
    e = ease_in_out_quint(t_norm)
    accent = tuple(spec.get("accent_rgb", (255, 185, 72)))

    canvas = render_blender_studio_bg(w, h, spec.get("palette", "warm_tungsten"))
    cam = Camera3D(
        pos=(lerp(-1.6, 1.4, e), lerp(4.8, 3.9, e), lerp(-10.2, -8.5, e)),
        target=(0.0, 1.1, 2.2),
        fov_deg=45.0,
        width=w,
        height=h,
    )
    draw_3d_ground_grid(canvas, cam, y_floor=0.0, grid_rgb=(190, 150, 95))

    # Procedural 3D undulating wireframe terrain ridge (16 x 14 mesh)
    rows, cols = 14, 18
    xs = np.linspace(-5.5, 5.5, cols)
    zs = np.linspace(-1.0, 8.5, rows)
    grid_uv = []
    d = ImageDraw.Draw(canvas, "RGBA")
    for r_i, zv in enumerate(zs):
        row_pts = []
        for c_i, xv in enumerate(xs):
            ridge = 1.95 * math.exp(-((xv - 0.3) ** 2) / 6.5) + 0.45 * math.sin(xv * 1.1 + r_i * 0.4) * math.cos(zv * 0.6)
            yv = max(0.15, ridge * min(1.0, ease_out_cubic(t / 1.1)))
            u, v, zc = cam.project_pt(xv, yv, zv)
            row_pts.append((u, v, zc, yv))
        grid_uv.append(row_pts)

    # Render wireframe ridge lines with height-based color warmth
    for r_i in range(rows):
        for c_i in range(cols - 1):
            p1, p2 = grid_uv[r_i][c_i], grid_uv[r_i][c_i + 1]
            if p1[2] > 0.2 and p2[2] > 0.2:
                ht = min(1.0, (p1[3] + p2[3]) * 0.28)
                col = _shade_color(accent, 0.55 + 0.65 * ht)
                d.line([(p1[0], p1[1]), (p2[0], p2[1])], fill=(*col, 165), width=2)
        if r_i < rows - 1:
            for c_i in range(cols):
                p1, p2 = grid_uv[r_i][c_i], grid_uv[r_i + 1][c_i]
                if p1[2] > 0.2 and p2[2] > 0.2:
                    d.line([(p1[0], p1[1]), (p2[0], p2[1])], fill=(255, 220, 160, 85), width=1)

    # Shaded 3D cutaway stress zone pillar in foreground
    zone_p = min(1.05, spring_overshoot(max(0.0, t - 0.4), settle_time=0.6))
    draw_3d_box(canvas, cam, (0.0, 0.85 * zone_p, 1.4), (2.4, 1.5 * zone_p, 0.8), base_rgb=(220, 75, 60), rim_rgb=(255, 210, 120))
    cu, cv, czc = cam.project_pt(0.0, 1.95 * zone_p + 0.35, 1.4)
    if czc > 0.2 and zone_p > 0.2:
        tag = str(spec.get("callout_label", "RESOURCE PRESSURE ZONE")).upper()[:26]
        f_tag = load_font(max(16, int(h * 0.026)), "bold")
        tb = d.textbbox((0, 0), tag, font=f_tag)
        bw, bh = (tb[2] - tb[0]) + 24, (tb[3] - tb[1]) + 14
        d.rounded_rectangle((cu - bw // 2, cv - bh // 2, cu + bw // 2, cv + bh // 2), radius=8, fill=(18, 14, 12, 230), outline=(*accent, 240), width=2)
        d.text((cu, cv), tag, font=f_tag, fill=(255, 255, 255, 255), anchor="mm")

    return canvas


def render_scene_ai_neural_sphere(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any]
) -> Image.Image:
    """
    3D Orbiting Fibonacci Neural Sphere + Rotating Wireframe Data Cubes + Animated Growth Line Graph.
    """
    t_norm = max(0.0, min(1.0, t / max(0.1, dur)))
    e = ease_in_out_quint(t_norm)
    accent = tuple(spec.get("accent_rgb", (90, 215, 255)))
    sec_col = (175, 115, 255)

    canvas = render_blender_studio_bg(w, h, "cyber_indigo")
    cam = Camera3D(
        pos=(lerp(-1.2, 1.1, e), lerp(3.4, 2.8, e), lerp(-10.0, -8.8, e)),
        target=(0.3, 1.4, 1.5),
        fov_deg=45.0,
        width=w,
        height=h,
    )
    draw_3d_ground_grid(canvas, cam, y_floor=0.0, grid_rgb=(125, 110, 255))

    # Build Fibonacci sphere points on left-center (-2.1, 2.0, 1.5)
    n_pts = 56
    golden = math.pi * (3.0 - math.sqrt(5.0))
    rot_y = t * 0.65
    rot_x = math.sin(t * 0.45) * 0.35
    cy_s, sy_s = math.cos(rot_y), math.sin(rot_y)
    cx_s, sx_s = math.cos(rot_x), math.sin(rot_x)

    sphere_pts = []
    rad_s = 1.85 * min(1.04, spring_overshoot(t, settle_time=0.55))
    for i in range(n_pts):
        yy = 1.0 - (i / float(n_pts - 1)) * 2.0
        r_slice = math.sqrt(max(0.0, 1.0 - yy * yy))
        theta = golden * i
        x0 = math.cos(theta) * r_slice * rad_s
        y0 = yy * rad_s
        z0 = math.sin(theta) * r_slice * rad_s
        # Rotate Y then X
        x1 = x0 * cy_s + z0 * sy_s
        z1 = -x0 * sy_s + z0 * cy_s
        y2 = y0 * cx_s - z1 * sx_s
        z2 = y0 * sx_s + z1 * cx_s
        sphere_pts.append((x1 - 2.1, y2 + 2.15, z2 + 1.5))

    pts_arr = np.array(sphere_pts, dtype=np.float64)
    su, sv, szc = cam.project(pts_arr)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Neural edges between nearby 3D nodes
    for i in range(n_pts):
        if szc[i] <= 0.2:
            continue
        for j in range(i + 1, n_pts):
            if szc[j] <= 0.2:
                continue
            dist2 = float(np.sum((pts_arr[i] - pts_arr[j]) ** 2))
            if dist2 < 1.75:
                depth_fade = max(35, min(200, int(210 - (szc[i] - 7.0) * 18)))
                edge_c = accent if (i + j) % 3 != 0 else sec_col
                d.line([(su[i], sv[i]), (su[j], sv[j])], fill=(*edge_c, depth_fade // 2), width=2)

    # Sort nodes back-to-front and render glowing spheres
    order = np.argsort(-szc)
    for idx in order:
        if szc[idx] <= 0.2:
            continue
        front_b = max(0.35, min(1.0, 1.15 - (szc[idx] - 7.5) * 0.12))
        rr = max(3, int(6.5 * front_b))
        ncol = accent if idx % 2 == 0 else sec_col
        d.ellipse((su[idx] - rr, sv[idx] - rr, su[idx] + rr, sv[idx] + rr), fill=(*ncol, int(245 * front_b)))

    # Floating holographic animated growth curve panel on right
    gx0, gy0 = int(w * 0.56), int(h * 0.24)
    gw, gh = int(w * 0.37), int(h * 0.48)
    d.rounded_rectangle((gx0, gy0, gx0 + gw, gy0 + gh), radius=14, fill=(14, 16, 36, 200), outline=(*accent, 175), width=2)
    f_ch = load_font(max(16, int(h * 0.025)), "bold")
    d.text((gx0 + 22, gy0 + 18), str(spec.get("callout_label", "AI CAPABILITY TRAJECTORY")).upper()[:28], font=f_ch, fill=(*accent, 245))

    # Grid & exponential curve (normalize floats, dicts, or [x,y(,z)] tuples safely)
    raw_vals = spec.get("curve_points") or [0.12, 0.19, 0.31, 0.48, 0.72, 0.94]
    parsed_vals: List[float] = []
    for item in raw_vals:
        try:
            if isinstance(item, (list, tuple)):
                parsed_vals.append(float(item[1] if len(item) > 1 else item[0]))
            elif isinstance(item, dict):
                parsed_vals.append(float(item.get("y", item.get("value", 0.5))))
            else:
                parsed_vals.append(float(item))
        except Exception:
            pass
    if len(parsed_vals) < 2:
        parsed_vals = [0.12, 0.19, 0.31, 0.48, 0.72, 0.94]
    vmin, vmax = min(parsed_vals), max(parsed_vals)
    span = max(1e-6, vmax - vmin)
    vals = [0.12 + 0.80 * ((v - vmin) / span) for v in parsed_vals]
    years = ["2020", "2022", "2024", "2026", "2028", "2030"]
    pad_l, pad_r, pad_t, pad_b = 42, 28, 62, 48
    cw_g, ch_g = gw - pad_l - pad_r, gh - pad_t - pad_b
    for row_g in range(4):
        ry = gy0 + pad_t + int(ch_g * (row_g / 3.0))
        d.line([(gx0 + pad_l, ry), (gx0 + gw - pad_r, ry)], fill=(120, 145, 210, 48), width=1)

    curve_p = ease_out_cubic(min(1.0, max(0.0, t - 0.3) / 1.6))
    pts_curve = []
    for k, val in enumerate(vals):
        px = gx0 + pad_l + int(cw_g * (k / max(1, len(vals) - 1)))
        py = gy0 + pad_t + int(ch_g * (1.0 - float(val)))
        pts_curve.append((px, py))

    n_vis = max(2, int(round(len(pts_curve) * curve_p)))
    vis_pts = pts_curve[:n_vis]
    if len(vis_pts) >= 2:
        poly_fill = list(vis_pts) + [(vis_pts[-1][0], gy0 + pad_t + ch_g), (vis_pts[0][0], gy0 + pad_t + ch_g)]
        d.polygon(poly_fill, fill=(*accent, 48))
        d.line(vis_pts, fill=(*accent, 250), width=4)
    f_yr = load_font(max(12, int(h * 0.019)), "bold")
    for k, (px, py) in enumerate(pts_curve):
        if k < len(years):
            d.text((px, gy0 + pad_t + ch_g + 18), years[k], font=f_yr, fill=(200, 215, 240, 210), anchor="mm")
        if k < n_vis:
            d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(255, 255, 255, 255), outline=(*accent, 255), width=2)

    return canvas


def render_scene_timeline_3d_track(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any]
) -> Image.Image:
    """
    Sweeping 3D camera dolly along glowing 3D historical/milestone pedestals standing in depth.
    """
    t_norm = max(0.0, min(1.0, t / max(0.1, dur)))
    e = ease_in_out_quint(t_norm)
    accent = tuple(spec.get("accent_rgb", (72, 218, 255)))

    canvas = render_blender_studio_bg(w, h, spec.get("palette", "teal_obsidian"))
    cam = Camera3D(
        pos=(lerp(-3.5, 3.2, e), lerp(3.8, 3.2, e), lerp(-8.8, -6.5, e)),
        target=(lerp(-1.5, 1.5, e), 1.4, 2.2),
        fov_deg=44.0,
        width=w,
        height=h,
    )
    draw_3d_ground_grid(canvas, cam, y_floor=0.0, grid_rgb=accent)

    nodes = spec.get("timeline_nodes") or [
        {"year": "1950", "sub": "START", "h": 1.2},
        {"year": "1991", "sub": "BOOM", "h": 1.8},
        {"year": "2011", "sub": "PEAK", "h": 2.3},
        {"year": "2026", "sub": "FUTURE", "h": 2.9},
    ]
    d = ImageDraw.Draw(canvas, "RGBA")
    f_yr = load_font(max(18, int(h * 0.032)), "bold")
    f_sb = load_font(max(13, int(h * 0.020)), "bold")

    # Spine connecting bases along Z/X
    spine_pts = []
    for i, nd in enumerate(nodes):
        nx_p = -3.6 + i * 2.4
        nz_p = 0.8 + i * 1.15
        su, sv, szc = cam.project_pt(nx_p, 0.06, nz_p)
        if szc > 0.2:
            spine_pts.append((su, sv))
    if len(spine_pts) >= 2:
        d.line(spine_pts, fill=(*accent, 210), width=4)

    for i, nd in enumerate(nodes):
        nx_p = -3.6 + i * 2.4
        nz_p = 0.8 + i * 1.15
        nh = float(nd.get("h", 1.8)) * min(1.05, spring_overshoot(max(0.0, t - i * 0.25), settle_time=0.55))
        draw_3d_box(canvas, cam, (nx_p, nh * 0.5, nz_p), (0.85, max(0.1, nh), 0.85), base_rgb=accent if i == len(nodes) - 1 else (45, 115, 175))
        tu, tv, tzc = cam.project_pt(nx_p, nh + 0.52, nz_p)
        if tzc > 0.2:
            d.text((tu, tv - 10), str(nd.get("year", "")), font=f_yr, fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 230))
            d.text((tu, tv + 16), str(nd.get("sub", "")), font=f_sb, fill=(*accent, 240), anchor="mm")

    return canvas


# ---------------------------------------------------------------------------
# 6. UNIFIED CHOREOGRAPHY HEADER & SCENE DISPATCHER
# ---------------------------------------------------------------------------

def render_scene_hybrid_media_3d(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any], media_img: Optional[Image.Image] = None
) -> Image.Image:
    """
    Hybrid Blender 3D Stage:
      - Z0: Volumetric Blender studio backdrop + receding 3D perspective floor grid
      - Z1: Pinterest Graphic / Illustration OR Real Scene Video perspective-tilted
            on a floating 3D holographic viewport with floor shadow & rim frame
      - Z2: Live code-driven 3D data bars / animated Donut gauge / callout HUD
    """
    t_norm = max(0.0, min(1.0, t / max(0.1, dur)))
    e = ease_in_out_quint(t_norm)
    accent = tuple(spec.get("accent_rgb", (72, 218, 255)))
    has_stat = spec.get("stat_percent") is not None or bool(spec.get("bars"))

    canvas = render_blender_studio_bg(w, h, spec.get("palette", "teal_obsidian"))
    cam = Camera3D(
        pos=(lerp(-1.1, 0.9, e), lerp(3.4, 2.8, e), lerp(-9.4, -8.1, e)),
        target=(0.25 if has_stat else 0.0, 1.35, 1.2),
        fov_deg=44.0,
        width=w,
        height=h,
    )
    draw_3d_ground_grid(canvas, cam, y_floor=0.0, grid_rgb=accent)

    # Render 3D tilted holographic viewport frame carrying Pinterest Graphic / Video
    if media_img is not None:
        vw, vh = 960, 600
        card = Image.new("RGBA", (vw, vh), (12, 16, 26, 245))
        # Cover-fit media nicely inside viewport
        iw, ih = media_img.size
        sc = max(vw / max(1, iw), vh / max(1, ih))
        rw, rh = max(1, int(iw * sc)), max(1, int(ih * sc))
        fitted = media_img.resize((rw, rh), Image.Resampling.BILINEAR)
        x0, y0 = (rw - vw) // 2, (rh - vh) // 2
        fitted = fitted.crop((x0, y0, x0 + vw, y0 + vh)).convert("RGBA")
        card.alpha_composite(fitted, (0, 0))
        cd = ImageDraw.Draw(card, "RGBA")
        cd.rectangle((0, 0, vw - 1, vh - 1), outline=(*accent, 235), width=10)
        # Subtle glowing top bezel bar
        cd.rectangle((0, 0, vw, 34), fill=(8, 12, 22, 200))
        tag = str(spec.get("callout_label", "VISUAL EVIDENCE")).upper()[:28]
        cd.text((18, 17), f"●  {tag}", font=load_font(17, "bold"), fill=(*accent, 255), anchor="lm")

        # Left-anchored 3D tilted plane if HUD stat accompanies it, else centered hero stage
        ent = spring_overshoot(t, settle_time=0.55)
        lift_y = lerp(-0.8, 0.0, min(1.0, ent))
        x_l = -4.2 if has_stat else -3.5
        x_r = 0.85 if has_stat else 3.5
        quad_3d = np.array([
            [x_l, 3.35 + lift_y, 1.8],
            [x_r, 3.20 + lift_y, 0.9 if has_stat else 1.2],
            [x_r, 0.35 + lift_y, 0.85 if has_stat else 1.1],
            [x_l, 0.45 + lift_y, 1.75],
        ], dtype=np.float64)
        qu, qv, qz = cam.project(quad_3d)
        if np.all(qz > 0.2):
            # Ground floor drop shadow directly below tilted 3D screen
            sh_3d = np.array([
                [x_l, 0.02, 2.2],
                [x_r, 0.02, 1.3],
                [x_r, 0.02, 0.4],
                [x_l, 0.02, 1.2],
            ], dtype=np.float64)
            su, sv, szc = cam.project(sh_3d)
            if np.all(szc > 0.2):
                ImageDraw.Draw(canvas, "RGBA").polygon([(su[i], sv[i]) for i in range(4)], fill=(0, 0, 0, 125))
            warped = warp_rgba_perspective(card, [(qu[i], qv[i]) for i in range(4)], (w, h))
            canvas.alpha_composite(warped)

    # Layer live 3D code telemetry on the right side when stat / bars provided
    d = ImageDraw.Draw(canvas, "RGBA")
    if spec.get("bars"):
        bars = _normalize_bars(spec.get("bars"), accent, max_bars=3)
        f_val = load_font(max(14, int(h * 0.024)), "bold")
        for i, b in enumerate(bars):
            bx = 1.65 + i * 1.15
            bz = 1.7
            th = max(0.35, min(2.8, float(b["value"])))
            bp = spring_overshoot(max(0.0, t - 0.2 - i * 0.18), settle_time=0.55)
            ch = max(0.05, th * min(1.05, bp))
            col = tuple(b["color"])
            draw_3d_box(canvas, cam, (bx, ch * 0.5, bz), (0.68, ch, 0.68), base_rgb=col)
            tu, tv, tzc = cam.project_pt(bx, ch + 0.35, bz)
            if tzc > 0.2 and bp > 0.2:
                d.text((tu, tv), str(b.get("display", b.get("label", ""))), font=f_val, fill=(255, 255, 255, 245), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))
    elif spec.get("stat_percent") is not None:
        gx, gy = int(w * 0.77), int(h * 0.48)
        draw_donut_gauge(
            canvas, gx, gy,
            radius=int(min(w, h) * 0.14),
            pct=float(spec.get("stat_percent", 14.0)),
            prog=min(1.0, max(0.0, t - 0.15) / 1.3),
            accent=accent,
            label=str(spec.get("stat_label", "KEY RATIO")),
        )

    return canvas


# ---------------------------------------------------------------------------
# 5B. BESPOKE SCRIPT-TO-VECTOR STORYTELLING TOOLKIT (2D/2.5D Explainer Engine)
# ---------------------------------------------------------------------------

def draw_sunset_ocean_bg(w: int, h: int, t: float = 0.0, theme: str = "sunset_sea") -> Image.Image:
    """Renders smooth sunset/dusk ocean horizon with glowing sun orb & animated wave shimmers."""
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    water_top = 0.78
    if theme == "day_sea":
        c_top = np.array([62, 108, 138], dtype=np.float32)
        c_mid = np.array([218, 224, 212], dtype=np.float32)
        c_sea0 = np.array([38, 106, 138], dtype=np.float32)
        c_sea1 = np.array([22, 68, 96], dtype=np.float32)
    else:
        c_top = np.array([76, 62, 106], dtype=np.float32)
        c_mid = np.array([244, 186, 118], dtype=np.float32)
        c_sea0 = np.array([58, 72, 92], dtype=np.float32)
        c_sea1 = np.array([34, 44, 62], dtype=np.float32)

    sky_t = np.clip(yy / water_top, 0.0, 1.0)
    sky_rgb = c_top[None, None, :] * (1.0 - sky_t[:, :, None]) + c_mid[None, None, :] * sky_t[:, :, None]
    sea_t = np.clip((yy - water_top) / max(0.05, 1.0 - water_top), 0.0, 1.0)
    sea_rgb = c_sea0[None, None, :] * (1.0 - sea_t[:, :, None]) + c_sea1[None, None, :] * sea_t[:, :, None]
    mask_sea = (yy >= water_top)[:, :, None]
    arr = np.where(mask_sea, sea_rgb, sky_rgb).astype(np.uint8)
    arr = np.broadcast_to(arr, (h, w, 3)).copy()
    canvas = Image.fromarray(arr).convert("RGBA")

    if theme != "day_sea":
        sun_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sun_glow, "RGBA")
        sx, sy = int(w * 0.74), int(h * 0.56)
        sr1, sr2 = int(h * 0.24), int(h * 0.10)
        sd.ellipse((sx - sr1, sy - sr1, sx + sr1, sy + sr1), fill=(255, 200, 105, 85))
        sd.ellipse((sx - sr2, sy - sr2, sx + sr2, sy + sr2), fill=(255, 240, 175, 195))
        sun_glow = sun_glow.filter(ImageFilter.GaussianBlur(max(12, int(h * 0.032))))
        canvas = Image.alpha_composite(canvas, sun_glow)

    d = ImageDraw.Draw(canvas, "RGBA")
    wy = int(h * water_top)
    d.line((0, wy, w, wy), fill=(255, 225, 185, 95) if theme != "day_sea" else (210, 240, 250, 110), width=2)
    for k in range(18):
        px = int(((k * 137 + t * (28 if k % 2 == 0 else -18)) % (w + 80)) - 40)
        py = wy + int((h - wy) * ((k % 6 + 0.5) / 6.2))
        ww = int(w * (0.025 + 0.015 * (k % 3)))
        d.line((px, py, px + ww, py), fill=(255, 240, 210, 75), width=2)
    return canvas


def draw_soft_cloud(canvas_rgba: Image.Image, cx: int, cy: int, scale: float = 1.0, tint: Tuple[int, int, int] = (232, 188, 172)):
    """Composites soft blurred atmospheric vector cloud onto canvas_rgba."""
    w, h = canvas_rgba.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    s = max(0.35, float(scale))
    puffs = [(-95, 12, 54), (-32, -22, 68), (44, -10, 62), (108, 16, 48), (12, 24, 54)]
    for dx, dy, rad in puffs:
        px, py = int(cx + dx * s), int(cy + dy * s)
        rr = int(rad * s)
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(*tint, 175))
    layer = layer.filter(ImageFilter.GaussianBlur(max(6, int(14 * s))))
    canvas_rgba.alpha_composite(layer)


def draw_date_pill(canvas_rgba: Image.Image, text: str, x: Optional[int] = None, y: Optional[int] = None, fill: Tuple[int, int, int] = (218, 86, 36)):
    """Draws bold editorial date/time pill badge in top-left corner without visual clutter."""
    clean = str(text or "").strip().upper()
    if not clean:
        return
    w, h = canvas_rgba.size
    d = ImageDraw.Draw(canvas_rgba, "RGBA")
    mx = int(w * 0.025) if x is None else int(x)
    my = int(h * 0.032) if y is None else int(y)
    f = load_font(max(16, int(h * 0.030)), "bold")
    bb = d.textbbox((0, 0), clean, font=f)
    pw = (bb[2] - bb[0]) + int(h * 0.038)
    ph = (bb[3] - bb[1]) + int(h * 0.024)
    d.rounded_rectangle((mx, my, mx + pw, my + ph), radius=4, fill=(*fill, 242))
    d.text((mx + pw // 2, my + ph // 2), clean, font=f, fill=(255, 255, 255, 255), anchor="mm")


def draw_fighter_jet(canvas_rgba: Image.Image, cx: int, cy: int, scale: float = 1.0, angle_deg: float = -12.0, emblem_rgb: Tuple[int, int, int] = (255, 153, 51)):
    """Draws crisp angled fighter aircraft vector sprite with cockpit canopy & tricolor/accent roundel."""
    s = max(0.35, float(scale))
    bw, bh = int(170 * s), int(80 * s)
    spr = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spr, "RGBA")
    ox, oy = bw // 2, bh // 2
    fuse = [
        (ox - int(68 * s), oy + int(4 * s)),
        (ox - int(58 * s), oy - int(22 * s)),
        (ox - int(40 * s), oy - int(22 * s)),
        (ox - int(26 * s), oy - int(4 * s)),
        (ox + int(18 * s), oy - int(8 * s)),
        (ox + int(68 * s), oy + int(2 * s)),
        (ox + int(22 * s), oy + int(12 * s)),
        (ox - int(55 * s), oy + int(12 * s)),
    ]
    sd.polygon(fuse, fill=(28, 36, 46, 255))
    # Wing & cockpit canopy
    sd.polygon([(ox - int(6 * s), oy + int(6 * s)), (ox - int(26 * s), oy + int(28 * s)), (ox - int(8 * s), oy + int(28 * s)), (ox + int(14 * s), oy + int(6 * s))], fill=(22, 28, 38, 255))
    sd.polygon([(ox + int(12 * s), oy - int(6 * s)), (ox + int(28 * s), oy - int(14 * s)), (ox + int(42 * s), oy - int(4 * s))], fill=(116, 194, 218, 240))
    rr = max(3, int(7 * s))
    rx, ry = ox - int(4 * s), oy + int(4 * s)
    sd.ellipse((rx - rr, ry - rr, rx + rr, ry + rr), fill=(*emblem_rgb, 255))
    sd.ellipse((rx - rr // 2, ry - rr // 2, rx + rr // 2, ry + rr // 2), fill=(26, 128, 72, 255))
    rot = spr.rotate(angle_deg, resample=Image.Resampling.BILINEAR, expand=True)
    rw, rh = rot.size
    canvas_rgba.alpha_composite(rot, (int(cx - rw // 2), int(cy - rh // 2)))


def draw_carrier_ship(canvas_rgba: Image.Image, cx: int, water_y: int, scale: float = 1.0, hull_label: str = "R11", t: float = 0.0, jet_count: int = 5):
    """Draws flat-shaded aircraft carrier silhouette on water_y with tower island, lights & parked jets."""
    d = ImageDraw.Draw(canvas_rgba, "RGBA")
    s = max(0.4, float(scale))
    bob = int(math.sin(t * 1.6) * 3 * s)
    wy = int(water_y) + bob

    hull_w = int(680 * s)
    hull_h = int(112 * s)
    x0 = int(cx - hull_w // 2)
    x1 = int(cx + hull_w // 2)
    top_y = wy - int(84 * s)

    # Waterline dark crimson stripe + main steel hull
    hull_pts = [
        (x0 + int(36 * s), wy + int(26 * s)),
        (x0, top_y),
        (x1 + int(22 * s), top_y - int(4 * s)),
        (x1 - int(18 * s), wy + int(26 * s)),
    ]
    d.polygon(hull_pts, fill=(44, 58, 72, 255))
    d.line([(x0, top_y + int(4 * s)), (x1 + int(20 * s), top_y)], fill=(158, 174, 188, 220), width=max(2, int(4 * s)))
    # Lower waterline accent
    wl_pts = [
        (x0 + int(30 * s), wy + int(10 * s)),
        (x1 - int(12 * s), wy + int(10 * s)),
        (x1 - int(18 * s), wy + int(28 * s)),
        (x0 + int(36 * s), wy + int(28 * s)),
    ]
    d.polygon(wl_pts, fill=(138, 42, 34, 245))

    # Control Island & Radar Mast
    ix0, ix1 = int(cx + int(10 * s)), int(cx + int(110 * s))
    itop = top_y - int(74 * s)
    d.polygon([(ix0 - int(12 * s), top_y), (ix0, itop), (ix1 - int(10 * s), itop), (ix1, top_y)], fill=(48, 62, 76, 255))
    # Bridge glowing windows
    for wi in range(6):
        wx = ix0 + int((6 + wi * 13) * s)
        wy_win = itop + int(14 * s)
        d.rectangle((wx, wy_win, wx + int(8 * s), wy_win + int(10 * s)), fill=(252, 212, 118, 235))
    # Radar mast + orange pennant flag
    mx = ix0 + int(38 * s)
    d.line((mx, itop, mx, itop - int(44 * s)), fill=(44, 58, 72, 255), width=max(2, int(3 * s)))
    d.line((mx - int(22 * s), itop - int(28 * s), mx + int(22 * s), itop - int(28 * s)), fill=(44, 58, 72, 255), width=2)
    d.line((mx - int(16 * s), itop - int(16 * s), mx + int(16 * s), itop - int(16 * s)), fill=(44, 58, 72, 255), width=2)
    fw = int(28 * s)
    fy_tip = int(math.sin(t * 7.0) * 3 * s)
    d.polygon([(ix1 - int(8 * s), itop + int(12 * s)), (ix1 + fw, itop + int(16 * s) + fy_tip), (ix1 - int(8 * s), itop + int(24 * s))], fill=(245, 158, 36, 255))

    # Hull glowing porthole row & R11 label
    for pi in range(18):
        px = x0 + int((62 + pi * 32) * s)
        py = top_y + int(38 * s)
        if px < x1 - int(40 * s):
            pr = max(2, int(4 * s))
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(250, 206, 112, 225))
    if hull_label:
        fl = load_font(max(16, int(24 * s)), "bold")
        d.text((x0 + int(76 * s), wy - int(14 * s)), hull_label, font=fl, fill=(235, 240, 248, 245), anchor="mm")

    # Deck parked jets
    deck_slots = [0.16, 0.29, 0.42, 0.72, 0.85]
    for ji in range(min(jet_count, len(deck_slots))):
        jx = x0 + int(hull_w * deck_slots[ji])
        draw_fighter_jet(canvas_rgba, jx, top_y - int(12 * s), scale=0.62 * s, angle_deg=0.0)


def draw_tactical_map_region(
    canvas_rgba: Image.Image,
    polygons: List[Dict[str, Any]],
    labels: List[Dict[str, Any]],
    pins: List[Dict[str, Any]],
    trajectories: List[Dict[str, Any]],
    t: float = 0.0,
    dur: float = 4.0,
    sea_rgb: Tuple[int, int, int] = (10, 46, 86),
    land_rgb: Tuple[int, int, int] = (128, 114, 82),
):
    """
    Renders a bespoke tactical geopolitical/historical map with coordinate sea grid,
    custom coastline polygons, pulsing radar target pins, ship/unit markers & animated dotted trajectories.
    All normalized coords in [0..1] for (x, y).
    """
    w, h = canvas_rgba.size
    base = Image.new("RGBA", (w, h), (*sea_rgb, 255))
    d = ImageDraw.Draw(base, "RGBA")

    # Ocean tactical grid lines
    step = max(36, int(h * 0.095))
    for gx in range(0, w, step):
        d.line((gx, 0, gx, h), fill=(110, 175, 225, 32), width=1)
    for gy in range(0, h, step):
        d.line((0, gy, w, gy), fill=(110, 175, 225, 32), width=1)

    # Custom landmass polygons
    for poly in polygons:
        pts_norm = poly.get("pts", [])
        if len(pts_norm) >= 3:
            pts = [(int(px * w), int(py * h)) for px, py in pts_norm]
            fill_c = tuple(poly.get("fill", land_rgb))
            out_c = tuple(poly.get("outline", (232, 220, 172)))
            d.polygon(pts, fill=(*fill_c[:3], 255))
            d.line(pts + [pts[0]], fill=(*out_c[:3], 245), width=max(2, int(h * 0.005)))

    # Labels (country / ocean names)
    for lbl in labels:
        txt = str(lbl.get("text", "")).strip()
        if not txt:
            continue
        lx = int(float(lbl.get("x", 0.5)) * w)
        ly = int(float(lbl.get("y", 0.5)) * h)
        sz = max(14, int(h * float(lbl.get("size_frac", 0.036))))
        col = tuple(lbl.get("color", (245, 248, 252)))
        f = load_font(sz, "bold")
        d.text((lx, ly), txt, font=f, fill=(*col[:3], 235), anchor="mm")

    # Animated dotted strike trajectories
    for tr_idx, tr in enumerate(trajectories):
        fx, fy = float(tr.get("from", [0.5, 0.7])[0]) * w, float(tr.get("from", [0.5, 0.7])[1]) * h
        tx, ty = float(tr.get("to", [0.6, 0.3])[0]) * w, float(tr.get("to", [0.6, 0.3])[1]) * h
        col = tuple(tr.get("color", (238, 108, 62)))
        delay = float(tr.get("delay", 0.3 + tr_idx * 0.35))
        prog = ease_out_cubic(max(0.0, min(1.0, (t - delay) / max(0.5, min(1.6, dur * 0.45)))))
        if prog > 0.02:
            dots = 20
            max_dot = max(1, int(dots * prog))
            for di in range(max_dot + 1):
                u = di / float(dots)
                dx = fx + (tx - fx) * u
                dy = fy + (ty - fy) * u
                dr = max(2, int(h * 0.0055))
                d.ellipse((dx - dr, dy - dr, dx + dr, dy + dr), fill=(*col[:3], 245))

    # Radar pins / ship markers / cities
    f_city = load_font(max(14, int(h * 0.028)), "bold")
    for p_idx, pin in enumerate(pins):
        px, py = int(float(pin.get("x", 0.5)) * w), int(float(pin.get("y", 0.5)) * h)
        kind = str(pin.get("kind", "target"))
        col = tuple(pin.get("color", (245, 198, 72)))
        name = str(pin.get("label", "")).strip()
        if kind == "ship":
            # Sleek top/side mini carrier icon
            sw, sh = int(w * 0.048), int(h * 0.032)
            d.polygon([(px - sw // 2, py - sh // 2), (px + sw // 2, py - sh // 2), (px + int(sw * 0.36), py + sh // 2), (px - int(sw * 0.36), py + sh // 2)], fill=(240, 244, 248, 255))
            d.rectangle((px - int(sw * 0.14), py - int(sh * 0.9), px + int(sw * 0.08), py - sh // 2), fill=(220, 228, 236, 255))
            if name:
                d.text((px, py + int(h * 0.046)), name, font=f_city, fill=(252, 206, 86, 255), anchor="mm")
        else:
            pulse_r = int(h * (0.028 + 0.012 * abs(math.sin(t * 4.2 + p_idx))))
            d.ellipse((px - pulse_r, py - pulse_r, px + pulse_r, py + pulse_r), outline=(238, 108, 62, 175), width=2)
            r_in = max(4, int(h * 0.010))
            d.ellipse((px - r_in, py - r_in, px + r_in, py + r_in), fill=(*col[:3], 255), outline=(20, 24, 34, 255), width=2)
            if name:
                # Outlined crisp readable label offset right or above
                ox = int(pin.get("lx_off", 14))
                oy = int(pin.get("ly_off", -18))
                for sx_o in (-2, 0, 2):
                    for sy_o in (-2, 0, 2):
                        if sx_o or sy_o:
                            d.text((px + ox + sx_o, py + oy + sy_o), name, font=f_city, fill=(14, 20, 28, 235), anchor="lm")
                d.text((px + ox, py + oy), name, font=f_city, fill=(255, 255, 255, 255), anchor="lm")

    canvas_rgba.alpha_composite(base)


def render_scene_custom_vector(
    w: int, h: int, t: float, dur: float, spec: Dict[str, Any]
) -> Image.Image:
    """Executes per-scene custom vector drawing function defined for that exact narration beat."""
    canvas = Image.new("RGBA", (w, h), (12, 18, 30, 255))
    fn = spec.get("render_fn") or spec.get("custom_render_fn")
    if callable(fn):
        res = fn(canvas, t, dur, spec)
        if isinstance(res, Image.Image):
            return res.convert("RGBA")
        return canvas
    return render_scene_map_3d_tactical(w, h, t, dur, spec)


ARCHETYPE_RENDERERS: Dict[str, Callable[[int, int, float, float, Dict[str, Any]], Image.Image]] = {
    "crisis_pillars_donut": render_scene_crisis_pillars_donut,
    "map_3d_tactical": render_scene_map_3d_tactical,
    "dossier_3d_highlighter": render_scene_dossier_3d_highlighter,
    "terrain_3d_cutaway": render_scene_terrain_3d_cutaway,
    "ai_3d_neural_sphere": render_scene_ai_neural_sphere,
    "timeline_3d_track": render_scene_timeline_3d_track,
    "hybrid_media_3d": render_scene_hybrid_media_3d,
    "custom_vector_scene": render_scene_custom_vector,
}


def _draw_top_editorial_banner(canvas: Image.Image, spec: Dict[str, Any], t: float):
    if spec.get("archetype") == "custom_vector_scene":
        dp = str(spec.get("date_pill") or spec.get("year_badge") or "").strip()
        if dp:
            draw_date_pill(canvas, dp)
        return
    w, h = canvas.size
    accent = tuple(spec.get("accent_rgb", (72, 218, 255)))
    is_light = spec.get("archetype") == "dossier_3d_highlighter"
    headline = str(spec.get("headline", "")).strip().upper()
    kicker = str(spec.get("kicker", "")).strip().upper()
    year_b = str(spec.get("year_badge", "")).strip()

    d = ImageDraw.Draw(canvas, "RGBA")
    prog = ease_out_cubic(min(1.0, t / 0.45))
    if prog <= 0.02:
        return

    margin_x = int(w * 0.045)
    top_y = int(h * 0.042)
    f_k = load_font(max(13, int(h * 0.021)), "bold")
    f_h = load_font(max(24, int(h * 0.042)), "bold")

    if kicker:
        kb = d.textbbox((0, 0), kicker, font=f_k)
        kw, kh = (kb[2] - kb[0]) + 18, (kb[3] - kb[1]) + 8
        d.rounded_rectangle((margin_x, top_y, margin_x + kw, top_y + kh), radius=5, fill=(14, 18, 28, 225), outline=(*accent, 220), width=2)
        d.text((margin_x + kw // 2, top_y + kh // 2), kicker, font=f_k, fill=(255, 255, 255, 255), anchor="mm")
        top_y += kh + 8

    if headline:
        hb = d.textbbox((0, 0), headline, font=f_h)
        hw, hh = hb[2] - hb[0], hb[3] - hb[1]
        bar_w = int((hw + 20) * prog)
        bar_col = (255, 220, 45, 215) if is_light else (*accent, 215)
        d.rounded_rectangle((margin_x - 6, top_y - 3, margin_x + bar_w, top_y + hh + 9), radius=6, fill=bar_col)
        d.text((margin_x + 4, top_y + 1), headline, font=f_h, fill=(14, 16, 22, 255) if (is_light or sum(accent) > 420) else (255, 255, 255, 255))

    if year_b:
        f_y = load_font(max(18, int(h * 0.032)), "bold")
        yb = d.textbbox((0, 0), year_b, font=f_y)
        yw, yh = (yb[2] - yb[0]) + 28, (yb[3] - yb[1]) + 14
        bx = w - margin_x - yw
        by = int(h * 0.045)
        d.rounded_rectangle((bx, by, bx + yw, by + yh), radius=8, fill=(12, 16, 28, 225), outline=(*accent, 240), width=2)
        d.text((bx + yw // 2, by + yh // 2), year_b, font=f_y, fill=(255, 255, 255, 255), anchor="mm")


def render_3d_scene_clip(
    scene_spec: Dict[str, Any],
    output_mp4: str,
    target_size: Tuple[int, int] = (1280, 720),
    fps: int = FPS_DEFAULT,
    font_path: Optional[str] = None,
    font_color: str = "yellow",
    font_size: int = 200,
    custom_draw_fn: Optional[Callable[[Image.Image, float, float, Dict[str, Any]], None]] = None,
) -> str:
    w, h = target_size
    duration = max(2.0, float(scene_spec.get("duration", 4.5)))
    total_frames = max(12, int(round(duration * fps)))
    archetype = str(scene_spec.get("archetype", "crisis_pillars_donut"))
    renderer = ARCHETYPE_RENDERERS.get(archetype, render_scene_crisis_pillars_donut)
    filter_name = str(scene_spec.get("filter", "clean_editorial"))
    transition_out = str(scene_spec.get("transition_out", "light_leak_anamorphic"))
    narration_text = str(scene_spec.get("narration_text", ""))

    # Load resolved Pinterest graphic or streaming scene video when hybrid media mode is active
    media_path = str(scene_spec.get("resolved_media_path") or "").strip()
    media_kind = str(scene_spec.get("resolved_media_type") or "").lower()
    hybrid_photo_pil = None
    hybrid_video_dec = None
    if media_path and os.path.exists(media_path) and os.path.getsize(media_path) > 500:
        if media_kind == "video":
            hybrid_video_dec = StreamingVideoDecoder(media_path, 960, 600, fps)
        else:
            try:
                hybrid_photo_pil = Image.open(media_path).convert("RGBA")
            except Exception:
                hybrid_photo_pil = None

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-threads", "1",
        os.path.abspath(output_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            custom_scene_fn = scene_spec.get("render_fn") or scene_spec.get("custom_render_fn")
            if callable(custom_scene_fn) or archetype == "custom_vector_scene":
                frame = render_scene_custom_vector(w, h, t, duration, scene_spec)
            elif archetype == "hybrid_media_3d" or (hybrid_photo_pil is not None) or (hybrid_video_dec is not None):
                cur_media = hybrid_photo_pil
                if hybrid_video_dec is not None:
                    v_arr = hybrid_video_dec.read_frame()
                    if v_arr is not None:
                        cur_media = Image.fromarray(v_arr, "RGB").convert("RGBA")
                frame = render_scene_hybrid_media_3d(w, h, t, duration, scene_spec, media_img=cur_media)
            else:
                frame = renderer(w, h, t, duration, scene_spec)
            if callable(custom_draw_fn):
                try:
                    custom_draw_fn(frame, t, duration, scene_spec)
                except Exception:
                    pass
            _draw_top_editorial_banner(frame, scene_spec, t)
            draw_kinetic_subtitle(frame, narration_text, t, duration, font_path, font_color, font_size)
            rgb_arr = np.array(frame.convert("RGB"))
            if filter_name not in ("none", "warm_archival_dof") and archetype != "dossier_3d_highlighter":
                rgb_arr = apply_color_filter(rgb_arr, filter_name)
            rgb_out = apply_vignette_and_burn(rgb_arr, t, duration, transition_out=transition_out)
            proc.stdin.write(rgb_out.tobytes())
            del frame, rgb_arr, rgb_out
            if f_idx % 24 == 0:
                gc.collect()
    finally:
        if hybrid_video_dec is not None:
            hybrid_video_dec.close()
        if proc.stdin:
            try:
                proc.stdin.close()
            except Exception:
                pass
        proc.wait()
        release_memory()
    return output_mp4


def render_3d_code_documentary(
    scenes: List[Dict[str, Any]],
    output_mp4: str,
    job_dir: str,
    audio_paths: List[str],
    target_size: Tuple[int, int] = (1280, 720),
    fps: int = FPS_DEFAULT,
    bg_music: str = "cool.mp3",
    font_path: Optional[str] = None,
    font_color: str = "yellow",
    font_size: int = 200,
    custom_draw_fn: Optional[Callable[[Image.Image, float, float, Dict[str, Any]], None]] = None,
) -> str:
    """Renders an entire multi-scene 100% pure-code 3D Blender animated explainer video."""
    os.makedirs(job_dir, exist_ok=True)
    segment_files = []

    for i, sc in enumerate(scenes):
        release_memory()
        a_path = audio_paths[i] if i < len(audio_paths) else None
        sc_video_only = os.path.join(job_dir, f"bl3d_v_{i}.mp4")
        sc_muxed = os.path.join(job_dir, f"bl3d_seg_{i}.mp4")
        sc_dur = float(sc.get("duration", 4.5))

        print(f"🧊 [Blender 3D Scene {i+1}/{len(scenes)}] archetype={sc.get('archetype')} | filter={sc.get('filter')} | trans={sc.get('transition_out')}")
        render_3d_scene_clip(
            scene_spec=sc,
            output_mp4=sc_video_only,
            target_size=target_size,
            fps=fps,
            font_path=font_path,
            font_color=font_color,
            font_size=font_size,
            custom_draw_fn=custom_draw_fn,
        )

        if a_path and os.path.exists(a_path) and os.path.getsize(a_path) > 500:
            sfx_wav = os.path.join(job_dir, f"bl3d_sfx_{i}.wav")
            final_a = mix_scene_audio_with_sfx(a_path, sc.get("sfx", "whoosh"), sc_dur, sfx_wav)
            mux_cmd = [
                "ffmpeg", "-y", "-i", sc_video_only, "-i", final_a,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                "-shortest", sc_muxed,
            ]
        else:
            mux_cmd = [
                "ffmpeg", "-y", "-i", sc_video_only, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-t", f"{sc_dur:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", sc_muxed,
            ]
        subprocess.run(mux_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(sc_video_only):
            try:
                os.remove(sc_video_only)
            except Exception:
                pass
        if os.path.exists(sc_muxed) and os.path.getsize(sc_muxed) > 1000:
            segment_files.append(sc_muxed)

    if not segment_files:
        raise RuntimeError("No valid 3D Blender animation segments rendered.")

    concat_txt = os.path.abspath(os.path.join(job_dir, "bl3d_concat.txt"))
    with open(concat_txt, "w", encoding="utf-8") as f:
        for seg in segment_files:
            f.write(f"file '{os.path.abspath(seg)}'\n")

    merged_mp4 = os.path.abspath(os.path.join(job_dir, "bl3d_merged.mp4"))
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", merged_mp4], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    music_file = None
    if bg_music and str(bg_music).lower() != "none":
        if os.path.exists(bg_music):
            music_file = bg_music
        elif os.path.exists(os.path.join(".", bg_music)):
            music_file = os.path.join(".", bg_music)

    if music_file and os.path.exists(music_file):
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", merged_mp4, "-stream_loop", "-1", "-i", music_file,
                "-filter_complex", "[1:a]volume=0.13[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", output_mp4,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.run(["ffmpeg", "-y", "-i", merged_mp4, "-c", "copy", "-movflags", "+faststart", output_mp4], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    release_memory()
    return output_mp4
