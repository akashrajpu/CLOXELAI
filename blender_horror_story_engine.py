#!/usr/bin/env python3
"""Blender 4.4.3 EEVEE_NEXT 3D Horror Cartoon Story Engine ("अमावस की चौखट").

Replicates dark 3D Pixar-horror village aesthetic:
- Procedural 3D stepped temple, brick wall + chained wooden door, campfire huts,
  sculpted stylized shawl-draped characters with wide/glowing eyes, extreme
  unblinking eye close-up, brass thali + roti ritual, backlit red stalkers.
- Chrome Devanagari overlay renderer for crisp black-outlined Hindi subtitles
  and red/gold title badge, muxed 1:1 with Hindi narration & horror SFX.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import shutil
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

BLENDER_BIN = "/Applications/Blender.app/Contents/MacOS/Blender"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WORK_DIR = Path(
    "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/horror_3d"
)
TIMELINE_JSON = WORK_DIR / "story_timeline.json"
MASTER_AUDIO = WORK_DIR / "master_horror_audio.mp3"
DEFAULT_OUTPUT = Path("/Users/mrakash/Desktop/CATELL/amavas_ki_chaukhat_3d_horror.mp4")

WIDTH = 1280
HEIGHT = 720
FPS = 15

# Embedded Blender bpy scene generator script written cleanly to disk and run via `blender -b -P`
BLENDER_SCRIPT = r'''
import bpy
import bmesh
import math
import json
import sys
import os
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
MODE = argv[0]          # "preview" or "full"
TL_PATH = argv[1]
OUT_DIR = argv[2]
FPS = int(argv[3])

with open(TL_PATH, "r", encoding="utf-8") as f:
    TIMELINE = json.load(f)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render(engine_samples=12, width=1280, height=720):
    sc = bpy.context.scene
    engines = [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = engine_samples
    sc.render.resolution_x = width
    sc.render.resolution_y = height
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast" if "Medium High Contrast" in [l.identifier for l in sc.view_settings.bl_rna.properties["look"].enum_items] else "None"


def set_world(sky_top=(0.015, 0.025, 0.07), sky_bot=(0.04, 0.06, 0.14), bg_strength=0.9):
    world = bpy.data.worlds.new("NightWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_strength
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*sky_bot, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (*sky_top, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_mat(name, color=(0.5, 0.5, 0.5), roughness=0.7, metallic=0.0,
             emission=None, emission_strength=0.0, noise_scale=12.0, bump_strength=0.15,
             coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.05
    if emission and emission_strength > 0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    if bump_strength > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 6.0
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_strength
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def add_smooth_uv_sphere(name, loc, scale=(1, 1, 1), mat=None, subdiv=2):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    for p in obj.data.polygons:
        p.use_smooth = True
    if subdiv > 0:
        mod = obj.modifiers.new("Subd", "SUBSURF")
        mod.levels = subdiv
        mod.render_levels = subdiv
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_box(name, loc, scale=(1, 1, 1), rot=(0, 0, 0), mat=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if bevel > 0:
        bmod = obj.modifiers.new("Bev", "BEVEL")
        bmod.width = bevel
        bmod.segments = 2
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_cyl(name, loc, radius=1.0, depth=1.0, rot=(0, 0, 0), mat=None, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_light(name, ltype, loc, energy=500.0, color=(1, 1, 1), size=1.0, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type=ltype, location=loc, rotation=rot)
    lt = bpy.context.active_object
    lt.name = name
    lt.data.energy = energy
    lt.data.color = color
    if ltype == "AREA":
        lt.data.size = size
    elif ltype == "POINT":
        lt.data.shadow_soft_size = size
    return lt


def add_camera(loc, target=(0, 0, 0), lens=42.0):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.data.lens = lens
    bpy.context.scene.camera = cam
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return cam


def key_cam_move(cam, loc0, loc1, target0, target1, f0, f1):
    for f, lc, tg in [(f0, loc0, target0), (f1, loc1, target1)]:
        cam.location = lc
        d = Vector(tg) - Vector(lc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)


def key_flicker(light, base_e, f0, f1, amp=0.35, freq=0.45):
    for f in range(f0, f1 + 1, 2):
        val = base_e * (1.0 + amp * math.sin(f * freq) * math.cos(f * freq * 0.67))
        light.data.energy = max(5.0, val)
        light.data.keyframe_insert(data_path="energy", frame=f)


def build_stylized_character(prefix, loc=(0, 0, 0), rot_z=0.0, scale=1.0,
                             skin_col=(0.68, 0.42, 0.25), shawl_col=(0.45, 0.14, 0.08),
                             eye_mode="human", scared=False):
    """Builds sculpted stylized 3D horror-village character with shawl coils & expressive eyes."""
    root = bpy.data.objects.new(prefix + "_root", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (scale, scale, scale)

    m_skin = make_mat(prefix + "_skin", skin_col, roughness=0.58, noise_scale=22.0, bump_strength=0.18)
    m_shawl = make_mat(prefix + "_shawl", shawl_col, roughness=0.92, noise_scale=35.0, bump_strength=0.30)
    m_dark = make_mat(prefix + "_dark", (0.04, 0.03, 0.03), roughness=0.3)

    # Draped robe body
    body = add_cyl(prefix + "_body", (0, 0, 0.55), radius=0.46, depth=1.1, mat=m_shawl, verts=20)
    body.parent = root

    # Thick layered wool shawl coils around neck/shoulders (exact cHGUXF9-Mds silhouette!)
    for idx, (rz, rad, mrad, tilt) in enumerate([(1.06, 0.40, 0.14, 0.08), (1.20, 0.34, 0.12, -0.06), (1.32, 0.27, 0.09, 0.05)]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad, minor_radius=mrad,
            major_segments=24, minor_segments=12,
            location=(0, 0, rz), rotation=(tilt, 0, idx * 0.5)
        )
        sh = bpy.context.active_object
        sh.name = f"{prefix}_shawl_{idx}"
        for p in sh.data.polygons:
            p.use_smooth = True
        sh.data.materials.append(m_shawl)
        sh.parent = root

    # Sculpted Head (slightly elongated oval + chin + brow + nose)
    head_grp = bpy.data.objects.new(prefix + "_headgrp", None)
    bpy.context.scene.collection.objects.link(head_grp)
    head_grp.location = (0, 0, 1.68)
    head_grp.parent = root

    skull = add_smooth_uv_sphere(prefix + "_skull", (0, 0, 0), scale=(0.27, 0.29, 0.34), mat=m_skin, subdiv=1)
    skull.parent = head_grp

    # Hood / Hair cap
    hood_col = shawl_col if eye_mode != "human" else (0.10, 0.06, 0.04)
    m_hood = make_mat(prefix + "_hood", hood_col, roughness=0.85, bump_strength=0.25)
    hair = add_smooth_uv_sphere(prefix + "_hair", (0, 0.04, 0.07), scale=(0.285, 0.30, 0.32), mat=m_hood, subdiv=1)
    hair.parent = head_grp

    # Nose ridge & worried brows
    nose = add_smooth_uv_sphere(prefix + "_nose", (0, -0.28, -0.02), scale=(0.045, 0.06, 0.09), mat=m_skin, subdiv=1)
    nose.parent = head_grp

    # Dark recessed eye sockets + big expressive eyes!
    for side in (-1, 1):
        brow_rot = 0.28 * side if scared else -0.22 * side
        brow = add_box(prefix + "_brow", (side * 0.105, -0.245, 0.13), scale=(0.085, 0.045, 0.024), rot=(0, brow_rot, 0), mat=m_dark, bevel=0.012)
        brow.parent = head_grp

        ex, ey, ez = side * 0.105, -0.238, 0.035
        sock = add_smooth_uv_sphere(prefix + "_sock", (ex, ey + 0.018, ez), scale=(0.082, 0.045, 0.086), mat=make_mat(prefix + "_skm", (skin_col[0]*0.32, skin_col[1]*0.26, skin_col[2]*0.22), roughness=0.85, bump_strength=0.0), subdiv=1)
        sock.parent = head_grp
        if eye_mode == "human":
            m_sclera = make_mat(prefix + "_sclera", (0.96, 0.95, 0.92), roughness=0.08, coat=1.0, bump_strength=0.0)
            ew = add_smooth_uv_sphere(prefix + "_eye", (ex, ey, ez), scale=(0.068, 0.052, 0.074 if scared else 0.062), mat=m_sclera, subdiv=1)
            ew.parent = head_grp
            pup = add_smooth_uv_sphere(prefix + "_pup", (ex, ey - 0.046, ez), scale=(0.026, 0.020, 0.026), mat=m_dark, subdiv=0)
            pup.parent = head_grp
        elif eye_mode == "red":
            m_glow = make_mat(prefix + "_reye", (1.0, 0.04, 0.02), roughness=0.08, emission=(1.0, 0.06, 0.02), emission_strength=16.0, bump_strength=0.0)
            ew = add_smooth_uv_sphere(prefix + "_eye", (ex, ey, ez), scale=(0.062, 0.050, 0.064), mat=m_glow, subdiv=1)
            ew.parent = head_grp
        else:
            m_glow = make_mat(prefix + "_geye", (1.0, 0.72, 0.10), roughness=0.08, emission=(1.0, 0.76, 0.10), emission_strength=14.0, bump_strength=0.0)
            ew = add_smooth_uv_sphere(prefix + "_eye", (ex, ey, ez), scale=(0.058, 0.048, 0.058), mat=m_glow, subdiv=1)
            ew.parent = head_grp

    # Mouth (open terrified gasp or thin sinister grin)
    mouth_sc = (0.075, 0.03, 0.032) if scared else (0.095, 0.025, 0.014)
    mouth = add_smooth_uv_sphere(prefix + "_mouth", (0, -0.255, -0.155), scale=mouth_sc, mat=m_dark, subdiv=0)
    mouth.parent = head_grp

    return root, head_grp


def make_diya(name, loc, scale=1.0):
    m_clay = make_mat(name + "_clay", (0.42, 0.22, 0.12), roughness=0.85)
    m_flame = make_mat(name + "_flame", (1.0, 0.6, 0.1), emission=(1.0, 0.45, 0.05), emission_strength=18.0, bump_strength=0.0)
    bowl = add_cyl(name + "_bowl", loc, radius=0.14 * scale, depth=0.08 * scale, mat=m_clay)
    fl = add_smooth_uv_sphere(name + "_fl", (loc[0], loc[1], loc[2] + 0.11 * scale), scale=(0.045 * scale, 0.045 * scale, 0.095 * scale), mat=m_flame, subdiv=1)
    lt = add_light(name + "_pt", "POINT", (loc[0], loc[1], loc[2] + 0.22 * scale), energy=85.0 * scale, color=(1.0, 0.48, 0.10), size=0.15)
    return lt


def make_campfire(loc=(0, 0, 0)):
    m_log = make_mat("fire_log", (0.14, 0.08, 0.04), roughness=0.92, bump_strength=0.35)
    for k in range(5):
        ang = k * (math.pi * 2 / 5)
        add_cyl(f"log_{k}", (loc[0] + math.cos(ang)*0.25, loc[1] + math.sin(ang)*0.25, loc[2] + 0.09),
                radius=0.08, depth=0.85, rot=(math.radians(72), 0, ang), mat=m_log)
    m_f1 = make_mat("flame_out", (1.0, 0.35, 0.04), emission=(1.0, 0.32, 0.03), emission_strength=16.0, bump_strength=0.0)
    m_f2 = make_mat("flame_in", (1.0, 0.85, 0.25), emission=(1.0, 0.82, 0.28), emission_strength=24.0, bump_strength=0.0)
    flames = []
    for i in range(4):
        ox = (i - 1.5) * 0.12
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.22, radius2=0.02, depth=0.85,
                                        location=(loc[0] + ox, loc[1] + (i % 2)*0.08, loc[2] + 0.42))
        c = bpy.context.active_object
        c.data.materials.append(m_f2 if i == 1 else m_f1)
        flames.append(c)
    lt = add_light("CampfireLight", "POINT", (loc[0], loc[1], loc[2] + 0.65), energy=950.0, color=(1.0, 0.46, 0.10), size=0.45)
    return lt, flames


# ==================== SCENE BUILDERS (0..7) ====================

def build_scene_0_temple_night(n_frames):
    set_world(sky_top=(0.01, 0.02, 0.06), sky_bot=(0.05, 0.09, 0.20), bg_strength=1.0)
    m_ground = make_mat("gnd_0", (0.12, 0.10, 0.09), roughness=0.95, noise_scale=18.0, bump_strength=0.40)
    m_stone = make_mat("stn_0", (0.28, 0.26, 0.24), roughness=0.86, noise_scale=14.0, bump_strength=0.32)
    m_gold = make_mat("gld_0", (0.95, 0.52, 0.12), emission=(1.0, 0.48, 0.08), emission_strength=10.0)
    m_moon = make_mat("moon_0", (0.98, 0.99, 1.0), emission=(0.95, 0.97, 1.0), emission_strength=6.5, bump_strength=0.0)

    add_box("ground", (0, 0, -0.5), scale=(30, 30, 0.5), mat=m_ground)
    # Full glowing moon top-left
    add_smooth_uv_sphere("Moon", (-4.8, 12.0, 6.2), scale=(1.5, 0.3, 1.5), mat=m_moon, subdiv=1)
    add_light("MoonLight", "AREA", (-5, -8, 12), energy=900.0, color=(0.55, 0.72, 1.0), size=6.0, rot=(math.radians(55), 0, math.radians(-20)))

    # Stepped ancient stone temple
    add_box("base_step1", (0, 2, 0.15), scale=(3.6, 2.8, 0.15), mat=m_stone, bevel=0.04)
    add_box("base_step2", (0, 2, 0.42), scale=(3.1, 2.4, 0.14), mat=m_stone, bevel=0.04)
    add_box("sanctum", (0, 2.4, 2.0), scale=(2.5, 2.0, 1.5), mat=m_stone, bevel=0.05)
    for idx, tier in enumerate([(2.1, 4.0, 0.42), (1.7, 4.75, 0.38), (1.3, 5.4, 0.36), (0.9, 6.0, 0.34), (0.52, 6.55, 0.32)]):
        add_box(f"shikhara_{idx}", (0, 2.4, tier[1]), scale=(tier[0], tier[0] * 0.85, tier[2]), mat=m_stone, bevel=0.03)
    # Glowing temple doorway + hanging bell
    add_box("door_glow", (0, 0.42, 1.55), scale=(0.68, 0.1, 1.05), mat=m_gold)
    add_cyl("bell", (0, 0.30, 2.25), radius=0.16, depth=0.25, mat=make_mat("brass_b", (0.85, 0.65, 0.2), metallic=0.9, roughness=0.25))
    for px in (-1.05, 1.05):
        add_cyl(f"pillar_{px}", (px, 0.35, 1.6), radius=0.18, depth=2.3, mat=m_stone)
    d1 = make_diya("d_left", (-0.85, -0.35, 0.56), scale=1.1)
    d2 = make_diya("d_right", (0.85, -0.35, 0.56), scale=1.1)
    portal_lt = add_light("TempleWarm", "POINT", (0, -0.2, 1.6), energy=480.0, color=(1.0, 0.42, 0.08), size=0.5)
    key_flicker(portal_lt, 480.0, 1, n_frames, amp=0.22, freq=0.5)
    key_flicker(d1, 90.0, 1, n_frames)
    key_flicker(d2, 90.0, 1, n_frames)

    cam = add_camera((0, -11.5, 2.2), target=(0, 2.2, 2.8), lens=36.0)
    key_cam_move(cam, (0, -11.5, 2.2), (0.3, -8.2, 2.5), (0, 2.2, 2.8), (0, 2.2, 2.6), 1, n_frames)


def build_scene_1_chained_door(n_frames):
    set_world(sky_top=(0.01, 0.015, 0.04), sky_bot=(0.03, 0.04, 0.09), bg_strength=0.45)
    m_brick = make_mat("brick_1", (0.15, 0.10, 0.09), roughness=0.92, noise_scale=14.0, bump_strength=0.42)
    m_wood = make_mat("wood_1", (0.17, 0.08, 0.04), roughness=0.78, noise_scale=24.0, bump_strength=0.35)
    m_iron = make_mat("iron_1", (0.22, 0.16, 0.14), roughness=0.42, metallic=0.88, noise_scale=28.0, bump_strength=0.25)

    add_box("floor", (0, -2, -0.2), scale=(12, 8, 0.2), mat=m_brick)
    add_box("wall", (0, 0.55, 3.0), scale=(8, 0.35, 3.5), mat=m_brick)
    # 3D staggered masonry bricks framing wall
    for row in range(8):
        for col in range(-5, 6):
            bx = col * 0.72 + (0.36 if row % 2 else 0.0)
            bz = 0.32 + row * 0.48
            if abs(bx) > 1.32 or bz > 4.08:
                add_box(f"brk_{row}_{col}", (bx, 0.22, bz), scale=(0.33, 0.06, 0.21), mat=m_brick, bevel=0.015)

    # Recessed wooden door planks + frame
    for px in range(-3, 4):
        add_box(f"plank_{px}", (px * 0.32, 0.12, 2.0), scale=(0.145, 0.08, 1.95), mat=m_wood, bevel=0.012)
    add_box("frame_l", (-1.18, 0.06, 2.0), scale=(0.14, 0.14, 2.1), mat=m_wood, bevel=0.02)
    add_box("frame_r", (1.18, 0.06, 2.0), scale=(0.14, 0.14, 2.1), mat=m_wood, bevel=0.02)
    add_box("frame_t", (0, 0.06, 3.98), scale=(1.32, 0.16, 0.15), mat=m_wood, bevel=0.02)

    # Continuous interlocking 3D iron chains across doorway
    for diag in (-1, 1):
        p0 = Vector((-1.18, -0.02, 2.0 - diag * 0.88))
        p1 = Vector((1.18, -0.02, 2.0 + diag * 0.88))
        axis = (p1 - p0).normalized()
        quat = axis.to_track_quat("X", "Z")
        steps = 22
        for k in range(steps):
            pt = p0.lerp(p1, k / (steps - 1))
            bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.024, location=pt)
            lk = bpy.context.active_object
            eul = quat.to_euler()
            lk.rotation_euler = eul
            if k % 2 == 1:
                lk.rotation_euler.rotate_axis("X", math.radians(90))
            lk.data.materials.append(m_iron)

    add_box("padlock", (0, -0.11, 1.95), scale=(0.16, 0.06, 0.20), mat=m_iron, bevel=0.02)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.10, minor_radius=0.025, location=(0, -0.11, 2.16), rotation=(math.radians(90), 0, 0))
    bpy.context.active_object.data.materials.append(m_iron)

    add_light("MoonFill", "AREA", (2.5, -5.0, 5.5), energy=210.0, color=(0.45, 0.62, 1.0), size=4.0, rot=(math.radians(60), 0, math.radians(20)))
    d_lt = make_diya("floor_diya", (-1.15, -0.85, 0.04), scale=1.25)
    key_flicker(d_lt, 240.0, 1, n_frames, amp=0.35, freq=0.6)

    cam = add_camera((0, -5.6, 1.8), target=(0, 0.1, 2.0), lens=40.0)
    key_cam_move(cam, (0, -5.6, 1.8), (0.05, -3.7, 2.0), (0, 0.1, 2.0), (0, 0.1, 1.98), 1, n_frames)


def build_scene_2_campfire_circle(n_frames):
    set_world(sky_top=(0.01, 0.015, 0.045), sky_bot=(0.03, 0.04, 0.09), bg_strength=0.55)
    m_ground = make_mat("gnd_2", (0.14, 0.11, 0.08), roughness=0.95, noise_scale=18.0, bump_strength=0.4)
    m_hut = make_mat("hut_2", (0.28, 0.14, 0.08), roughness=0.9, bump_strength=0.3)
    m_roof = make_mat("roof_2", (0.14, 0.13, 0.16), roughness=0.85, bump_strength=0.35)
    m_door_glow = make_mat("dg_2", (1.0, 0.45, 0.08), emission=(1.0, 0.42, 0.06), emission_strength=6.0)

    add_box("ground", (0, 0, -0.5), scale=(25, 25, 0.5), mat=m_ground)
    for hx, hy, hs in [(-4.8, 5.5, 1.0), (0.0, 6.2, 1.25), (4.8, 5.4, 1.0)]:
        add_box(f"hut_{hx}", (hx, hy, 1.4 * hs), scale=(1.9 * hs, 1.3 * hs, 1.4 * hs), mat=m_hut, bevel=0.04)
        add_box(f"roof_{hx}", (hx, hy, 3.0 * hs), scale=(2.15 * hs, 1.55 * hs, 0.35 * hs), rot=(0.22, 0, 0), mat=m_roof)
        add_box(f"hdoor_{hx}", (hx, hy - 1.32 * hs, 0.9 * hs), scale=(0.45 * hs, 0.06, 0.9 * hs), mat=m_door_glow)

    fire_lt, flames = make_campfire((0, -0.8, 0.0))
    key_flicker(fire_lt, 1150.0, 1, n_frames, amp=0.32, freq=0.65)
    for fi, fl in enumerate(flames):
        for f in range(1, n_frames + 1, 3):
            fl.scale.z = 1.0 + 0.25 * math.sin(f * 0.5 + fi)
            fl.keyframe_insert(data_path="scale", frame=f)

    # Semicircle of 7 elders + terrified human boy in center facing forward (-Y) toward fire & camera!
    for i in range(7):
        ang = math.radians(-78 + i * 26)
        cx = math.sin(ang) * 3.1
        cy = 1.9 - math.cos(ang) * 1.4
        dx = -cx
        dy = -1.2 - cy
        look_ang = math.atan2(dx, -dy)  # -Y forward faces campfire!
        is_boy = (i == 3)
        _, hgrp = build_stylized_character(
            f"vill_{i}", loc=(cx, cy, -0.15), rot_z=look_ang, scale=0.88 if is_boy else 0.95,
            skin_col=(0.76, 0.52, 0.32) if is_boy else (0.58, 0.38, 0.22),
            shawl_col=(0.55, 0.16, 0.09) if i % 2 == 0 else (0.18, 0.20, 0.15),
            eye_mode="human" if is_boy else ("red" if i in (1, 5) else "gold"),
            scared=is_boy,
        )
        if not is_boy:
            for f, rz in [(1, 0.0), (n_frames, -0.22 if i < 3 else 0.22)]:
                hgrp.rotation_euler = (0.04, 0, rz)
                hgrp.keyframe_insert(data_path="rotation_euler", frame=f)

    add_light("MoonSky", "AREA", (0, -7, 9), energy=260.0, color=(0.45, 0.65, 1.0), size=6.0, rot=(math.radians(55), 0, 0))
    cam = add_camera((0, -9.2, 2.3), target=(0, 0.5, 1.1), lens=38.0)
    key_cam_move(cam, (0, -9.2, 2.3), (0.2, -6.8, 1.9), (0, 0.5, 1.1), (0, 0.6, 1.15), 1, n_frames)


def build_scene_3_unblinking_eye(n_frames):
    set_world(sky_top=(0.04, 0.015, 0.01), sky_bot=(0.09, 0.04, 0.02), bg_strength=0.4)
    m_skin = make_mat("eye_skin", (0.56, 0.32, 0.18), roughness=0.58, noise_scale=30.0, bump_strength=0.25)
    m_sclera = make_mat("eye_scl", (0.94, 0.92, 0.89), roughness=0.06, coat=1.0, noise_scale=34.0, bump_strength=0.05)
    m_iris = make_mat("eye_ir", (0.22, 0.12, 0.05), roughness=0.08, coat=1.0, emission=(0.35, 0.15, 0.03), emission_strength=0.35, noise_scale=45.0, bump_strength=0.08)
    m_pup = make_mat("eye_pup", (0.01, 0.01, 0.01), roughness=0.03, coat=1.0, bump_strength=0.0)
    m_lash = make_mat("eye_lsh", (0.03, 0.02, 0.015), roughness=0.6)

    add_box("face_bg", (0, 0.9, 0), scale=(5.0, 0.4, 3.5), mat=m_skin)
    eyeball = add_smooth_uv_sphere("Eyeball", (0, 0, 0), scale=(1.22, 1.10, 1.10), mat=m_sclera, subdiv=2)
    iris = add_smooth_uv_sphere("Iris", (0, -0.94, 0), scale=(0.44, 0.20, 0.44), mat=m_iris, subdiv=1)
    pupil = add_smooth_uv_sphere("Pupil", (0, -1.09, 0), scale=(0.18, 0.09, 0.18), mat=m_pup, subdiv=1)
    # Bright warm flame catchlight speck
    m_glint = make_mat("glint", (1.0, 0.9, 0.7), emission=(1.0, 0.85, 0.55), emission_strength=16.0, bump_strength=0.0)
    add_smooth_uv_sphere("Catchlight", (0.14, -1.14, 0.12), scale=(0.045, 0.02, 0.045), mat=m_glint, subdiv=0)

    # Almond sculpted eyelid borders hugging eyeball tightly
    for side_z, rot_x in [(0.74, 0.28), (-0.74, -0.28)]:
        lid = add_smooth_uv_sphere(f"lid_{side_z}", (0, -0.28, side_z), scale=(1.75, 0.95, 0.42), mat=m_skin, subdiv=1)
        lid.rotation_euler = (rot_x, 0, 0)
    for k in range(18):
        t_k = (k / 17.0) * 2.0 - 1.0
        lx = t_k * 1.05
        lz = 0.46 - (t_k ** 2) * 0.22
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.024, radius2=0.002, depth=0.38,
                                        location=(lx, -0.95, lz + 0.10), rotation=(math.radians(-68), t_k * 0.45, 0))
        bpy.context.active_object.data.materials.append(m_lash)

    for f in range(1, n_frames + 1, 2):
        jx = math.sin(f * 0.85) * 0.022
        jz = math.cos(f * 1.10) * 0.018
        iris.location = (jx, -0.94, jz)
        pupil.location = (jx, -1.09, jz)
        iris.keyframe_insert(data_path="location", frame=f)
        pupil.keyframe_insert(data_path="location", frame=f)

    fl = add_light("FireRefl", "POINT", (0.4, -2.5, -0.1), energy=260.0, color=(1.0, 0.50, 0.12), size=0.18)
    key_flicker(fl, 260.0, 1, n_frames, amp=0.30, freq=0.6)
    add_light("RimSkin", "AREA", (-2.0, -2.5, 1.5), energy=140.0, color=(0.8, 0.45, 0.25), size=2.5, rot=(math.radians(65), 0, math.radians(-30)))
    cam = add_camera((0, -4.4, 0.0), target=(0, 0, 0), lens=48.0)
    key_cam_move(cam, (0, -4.5, 0.0), (0, -3.6, 0.0), (0, 0, 0), (0, 0, 0), 1, n_frames)


def build_scene_4_brass_thali(n_frames):
    set_world(sky_top=(0.02, 0.015, 0.02), sky_bot=(0.05, 0.025, 0.015), bg_strength=0.45)
    m_stone = make_mat("st_floor", (0.20, 0.16, 0.12), roughness=0.92, noise_scale=9.0, bump_strength=0.48)
    m_brass = make_mat("brass_p", (0.80, 0.55, 0.20), roughness=0.26, metallic=0.92, bump_strength=0.05)
    m_ash = make_mat("ash_m", (0.06, 0.05, 0.05), roughness=0.98, noise_scale=28.0, bump_strength=0.5)
    m_hand = make_mat("hand_m", (0.58, 0.40, 0.24), roughness=0.62, bump_strength=0.18)

    # Procedural toasted roti shader with dark brown roasted spots
    m_roti = bpy.data.materials.new("roti_real")
    m_roti.use_nodes = True
    nt = m_roti.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 8.0
    ns.inputs["Detail"].default_value = 5.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (0.88, 0.72, 0.44, 1.0)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.28, 0.13, 0.04, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    add_box("stone_table", (0, 0, -0.2), scale=(8, 8, 0.2), mat=m_stone)
    add_cyl("thali_rim", (0, 0, 0.06), radius=1.05, depth=0.10, mat=m_brass, verts=36)
    add_cyl("roti", (0, 0, 0.115), radius=0.72, depth=0.032, mat=m_roti, verts=32)

    for px, py in [(-2.3, 0.4), (2.3, 0.4)]:
        add_cyl(f"ash_plate_{px}", (px, py, 0.05), radius=0.82, depth=0.08, mat=m_brass)
        add_smooth_uv_sphere(f"ash_heap_{px}", (px, py, 0.09), scale=(0.55, 0.55, 0.16), mat=m_ash, subdiv=1)

    # Smooth sculpted arms + rounded palms + articulated curled fingers
    for idx, (hx, hy, ang) in enumerate([(-0.85, -1.55, 0.42), (0.85, -1.55, -0.42), (-1.45, 0.65, -1.18), (1.45, 0.65, 1.18)]):
        add_cyl(f"arm_{idx}", (hx * 0.90, hy * 0.90, 0.19), radius=0.095, depth=1.50, rot=(math.radians(82), 0, ang), mat=m_hand)
        px, py = hx * 0.62, hy * 0.62
        add_smooth_uv_sphere(f"palm_{idx}", (px, py, 0.20), scale=(0.14, 0.17, 0.06), mat=m_hand, subdiv=1)
        for fi in range(-2, 3):
            fx = px * 0.86 + fi * 0.038 * math.cos(ang)
            fy = py * 0.86 - fi * 0.038 * math.sin(ang)
            add_smooth_uv_sphere(f"fg_{idx}_{fi}", (fx, fy, 0.20), scale=(0.022, 0.085, 0.022), mat=m_hand, subdiv=1)

    lt = add_light("WarmOverhead", "POINT", (0.2, -0.8, 2.2), energy=420.0, color=(1.0, 0.54, 0.16), size=0.4)
    key_flicker(lt, 420.0, 1, n_frames, amp=0.25, freq=0.5)
    cam = add_camera((0, -3.2, 3.6), target=(0, 0, 0.0), lens=38.0)
    key_cam_move(cam, (0, -3.2, 3.6), (0, -2.5, 2.6), (0, 0, 0.0), (0, 0, 0.05), 1, n_frames)


def build_scene_5_red_stalkers(n_frames):
    # Deep blood-red eerie rim lighting (never washed out peach!)
    set_world(sky_top=(0.04, 0.002, 0.002), sky_bot=(0.12, 0.008, 0.005), bg_strength=0.35)
    m_ground = make_mat("gnd_5", (0.03, 0.01, 0.01), roughness=0.95)
    add_box("ground", (0, 0, -0.5), scale=(20, 20, 0.5), mat=m_ground)

    m_redback = make_mat("red_back", (0.75, 0.02, 0.01), emission=(0.72, 0.03, 0.01), emission_strength=1.6, bump_strength=0.15)
    add_box("backdrop", (0, 6.0, 3.0), scale=(16, 0.3, 8), mat=m_redback)

    positions = [(-2.1, 1.5, 0.95), (-0.7, 0.6, 1.05), (0.8, 0.7, 1.05), (2.2, 1.6, 0.95)]
    for i, (sx, sy, sc_val) in enumerate(positions):
        root, _ = build_stylized_character(
            f"stalk_{i}", loc=(sx, sy, -0.2), rot_z=0.0, scale=sc_val,
            skin_col=(0.40, 0.22, 0.12), shawl_col=(0.24, 0.06, 0.03),
            eye_mode="gold" if i % 2 == 0 else "red", scared=False,
        )
        for f, yy in [(1, sy), (n_frames, sy - 0.85)]:
            root.location = (sx, yy, -0.2)
            root.keyframe_insert(data_path="location", frame=f)

    fl = add_light("RedRim", "POINT", (0, -3.5, 1.1), energy=180.0, color=(1.0, 0.22, 0.05), size=0.6)
    key_flicker(fl, 180.0, 1, n_frames, amp=0.35, freq=0.55)
    cam = add_camera((0, -4.6, 1.75), target=(0, 0.5, 1.55), lens=42.0)
    key_cam_move(cam, (0, -4.6, 1.75), (0, -3.3, 1.68), (0, 0.5, 1.55), (0, 0.2, 1.62), 1, n_frames)


def build_scene_6_boy_escape(n_frames):
    set_world(sky_top=(0.01, 0.02, 0.055), sky_bot=(0.03, 0.05, 0.12), bg_strength=0.65)
    m_moon = make_mat("moon_6", (0.98, 0.99, 1.0), emission=(0.90, 0.94, 1.0), emission_strength=4.5, bump_strength=0.0)
    add_smooth_uv_sphere("BigMoon", (0, 7.5, 2.2), scale=(2.2, 0.2, 2.2), mat=m_moon, subdiv=1)
    add_box("ground", (0, 0, -0.5), scale=(20, 20, 0.5), mat=make_mat("g6", (0.04, 0.035, 0.04)))

    # Crooked silhouette dead tree branches across moon
    m_br = make_mat("br6", (0.02, 0.02, 0.03), roughness=0.9)
    for bx, bz, rotz, ln in [(-1.8, 2.6, 0.55, 2.4), (-1.1, 3.1, -0.45, 1.6), (1.9, 2.7, -0.52, 2.3), (1.2, 3.2, 0.42, 1.5)]:
        add_cyl(f"br_{bx}_{bz}", (bx, 5.2, bz), radius=0.045, depth=ln, rot=(0, rotz, 0), mat=m_br)

    specs = [
        (-2.2, 1.8, (0.52, 0.32, 0.18), (0.42, 0.10, 0.07), "gold", False, 0.95),
        (-1.1, 1.0, (0.48, 0.28, 0.16), (0.46, 0.09, 0.06), "red",  False, 1.02),
        (0.0,  0.2, (0.76, 0.50, 0.26), (0.56, 0.13, 0.08), "human", True, 1.05),
        (1.1,  1.0, (0.52, 0.32, 0.17), (0.14, 0.18, 0.14), "gold", False, 1.02),
        (2.2,  1.8, (0.45, 0.26, 0.15), (0.40, 0.09, 0.07), "gold", False, 0.95),
    ]
    for i, (cx, cy, sk, sh, em, scrd, scv) in enumerate(specs):
        build_stylized_character(f"grp_{i}", loc=(cx, cy, -0.2), scale=scv, skin_col=sk, shawl_col=sh, eye_mode=em, scared=scrd)

    lt = add_light("WarmFront", "POINT", (0, -3.2, 1.15), energy=320.0, color=(1.0, 0.48, 0.12), size=0.6)
    key_flicker(lt, 320.0, 1, n_frames, amp=0.25, freq=0.6)
    add_light("MoonBack", "AREA", (0, 5.0, 3.5), energy=380.0, color=(0.55, 0.75, 1.0), size=4.0, rot=(math.radians(-65), 0, 0))
    cam = add_camera((0, -5.2, 1.72), target=(0, 0.5, 1.55), lens=44.0)
    key_cam_move(cam, (0, -5.2, 1.72), (0, -3.8, 1.66), (0, 0.5, 1.55), (0, 0.2, 1.60), 1, n_frames)


def build_scene_7_door_twist(n_frames):
    set_world(sky_top=(0.01, 0.01, 0.03), sky_bot=(0.04, 0.015, 0.025), bg_strength=0.45)
    m_brick = make_mat("brick_7", (0.14, 0.10, 0.09), roughness=0.92, noise_scale=16.0, bump_strength=0.4)
    m_wood = make_mat("wood_7", (0.18, 0.09, 0.04), roughness=0.78, bump_strength=0.35)
    m_iron = make_mat("iron_7", (0.22, 0.16, 0.15), roughness=0.45, metallic=0.88)
    m_eerie = make_mat("eerie_portal", (1.0, 0.22, 0.05), emission=(1.0, 0.22, 0.04), emission_strength=22.0, bump_strength=0.0)

    add_box("floor", (0, -2, -0.2), scale=(12, 8, 0.2), mat=m_brick)
    # Framing brick wall around open doorway
    add_box("wall_l", (-3.2, 0.5, 3.0), scale=(2.15, 0.35, 3.5), mat=m_brick)
    add_box("wall_r", (3.2, 0.5, 3.0), scale=(2.15, 0.35, 3.5), mat=m_brick)
    add_box("wall_t", (0, 0.5, 5.2), scale=(4.0, 0.35, 1.3), mat=m_brick)
    add_box("portal_back", (0, 1.6, 2.0), scale=(1.2, 0.1, 2.1), mat=m_eerie)
    # Shadowy silhouette + glowing red eyes waiting just inside doorway!
    build_stylized_character("door_demon", loc=(0.20, 1.1, 0.35), scale=1.18, skin_col=(0.05, 0.02, 0.02), shawl_col=(0.03, 0.02, 0.02), eye_mode="red", scared=False)

    # Door hinged at left (-1.05) swinging inward (+55 deg) so glowing crack + demon eyes stay centered!
    pivot = bpy.data.objects.new("DoorPivot", None)
    bpy.context.scene.collection.objects.link(pivot)
    pivot.location = (-1.05, 0.12, 2.0)
    door_slab = add_box("DoorSlab", (1.05, 0, 0), scale=(1.05, 0.10, 1.95), mat=m_wood, bevel=0.02)
    door_slab.parent = pivot

    for f, deg in [(1, 0.0), (int(n_frames * 0.3), 12.0), (n_frames, 56.0)]:
        pivot.rotation_euler = (0, 0, math.radians(deg))
        pivot.keyframe_insert(data_path="rotation_euler", frame=f)

    pad = add_box("Padlock", (0, -0.08, 1.95), scale=(0.16, 0.06, 0.20), mat=m_iron, bevel=0.02)
    for f, pz in [(1, 1.95), (int(n_frames * 0.25), 1.95), (int(n_frames * 0.45), 0.10), (n_frames, 0.10)]:
        pad.location = (0, -0.08, pz)
        pad.keyframe_insert(data_path="location", frame=f)

    portal_lt = add_light("EerieBurst", "POINT", (0.1, 0.5, 1.9), energy=150.0, color=(1.0, 0.25, 0.05), size=0.6)
    for f, en in [(1, 120.0), (int(n_frames * 0.3), 450.0), (n_frames, 2200.0)]:
        portal_lt.data.energy = en
        portal_lt.data.keyframe_insert(data_path="energy", frame=f)

    add_light("MoonDim", "AREA", (-2.2, -5.2, 4.5), energy=160.0, color=(0.45, 0.62, 1.0), size=4.0, rot=(math.radians(60), 0, math.radians(-20)))
    cam = add_camera((0, -5.8, 1.8), target=(0, 0.4, 1.95), lens=38.0)
    key_cam_move(cam, (0, -5.8, 1.8), (0.05, -4.4, 1.88), (0, 0.4, 1.95), (0.05, 0.8, 1.90), 1, n_frames)


BUILDERS = {
    "temple_night": build_scene_0_temple_night,
    "chained_door": build_scene_1_chained_door,
    "campfire_circle": build_scene_2_campfire_circle,
    "unblinking_eye": build_scene_3_unblinking_eye,
    "brass_thali": build_scene_4_brass_thali,
    "red_stalkers": build_scene_5_red_stalkers,
    "boy_escape": build_scene_6_boy_escape,
    "door_twist": build_scene_7_door_twist,
}


for sc in TIMELINE:
    key = sc["key"]
    dur = max(1.0, float(sc["end"]) - float(sc["start"]))
    n_frames = max(2, int(round(dur * FPS)))

    clear_scene()
    setup_render(engine_samples=8, width=1280, height=720)
    BUILDERS[key](n_frames)

    if MODE == "preview":
        mid_f = max(1, int(round(n_frames * 0.55)))
        bpy.context.scene.frame_set(mid_f)
        bpy.context.scene.render.image_settings.file_format = "PNG"
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, f"bl_prev_{sc['id']}_{key}.png")
        bpy.ops.render.render(write_still=True)
        print(f"Preview rendered: {key} (frame {mid_f}/{n_frames})", flush=True)
    else:
        bpy.context.scene.frame_start = 1
        bpy.context.scene.frame_end = n_frames
        bpy.context.scene.render.image_settings.file_format = "FFMPEG"
        bpy.context.scene.render.ffmpeg.format = "MPEG4"
        bpy.context.scene.render.ffmpeg.codec = "H264"
        bpy.context.scene.render.ffmpeg.constant_rate_factor = "HIGH"
        base_out = os.path.join(OUT_DIR, f"bl_seg_{sc['id']:02d}_{key}.mp4")
        bpy.context.scene.render.filepath = base_out
        bpy.ops.render.render(animation=True)
        print(f"Rendered 3D segment: {key} ({n_frames} frames)", flush=True)
'''


def render_subtitle_overlays(timeline: list[dict], out_dir: Path) -> list[Path]:
    """Render transparent 1280x720 PNG Devanagari subtitle & title overlays via Chrome."""
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      html,body{{margin:0;width:{WIDTH}px;height:{HEIGHT}px;background:transparent;overflow:hidden;font-family:'Kohinoor Devanagari','Noto Sans Devanagari',sans-serif;}}
      #title-wrap{{position:fixed;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;padding-bottom:24px;}}
      .badge{{padding:7px 22px;border-radius:8px;background:#dc2626;color:#fff;font-size:28px;font-weight:800;letter-spacing:0.04em;box-shadow:0 6px 20px rgba(0,0,0,0.65);}}
      .hero-title{{margin-top:14px;font-size:96px;font-weight:900;background:linear-gradient(180deg,#ffffff 20%,#facc15 65%,#ef4444 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;-webkit-text-stroke:3px #050505;filter:drop-shadow(0 8px 18px rgba(0,0,0,0.9));}}
      .hero-sub{{margin-top:4px;font-size:34px;font-weight:800;color:#fde047;-webkit-text-stroke:2px #000;paint-order:stroke fill;text-shadow:0 4px 14px rgba(0,0,0,0.9);}}
      #sub-wrap{{position:fixed;left:90px;right:90px;bottom:34px;text-align:center;}}
      #sub-txt{{display:inline-block;font-size:36px;font-weight:800;line-height:1.25;color:#ffffff;-webkit-text-stroke:6px #000000;paint-order:stroke fill;text-shadow:0 4px 14px rgba(0,0,0,0.95);}}
    </style></head><body>
      <div id="title-wrap">
        <div class="badge">पूरी कहानी</div>
        <div class="hero-title">अमावस की चौखट</div>
        <div class="hero-sub">एक भूतिया गाँव का रहस्य</div>
      </div>
      <div id="sub-wrap"><span id="sub-txt"></span></div>
      <script>
        window.setOverlay = (showTitle, sub) => {{
          document.getElementById("title-wrap").style.display = showTitle ? "flex" : "none";
          document.getElementById("sub-txt").textContent = sub || "";
        }};
      </script>
    </body></html>"""
    html_p = out_dir / "sub_overlay.html"
    html_p.write_text(html, encoding="utf-8")

    pw = sync_playwright().start()
    browser = pw.chromium.launch(executable_path=CHROME_BIN, headless=True, args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
    page.goto(f"file://{html_p}", wait_until="load")
    cdp = page.context.new_cdp_session(page)
    out_pngs = []
    try:
        for sc in timeline:
            show_title = (sc["id"] == 1)  # Show dramatic title reveal on Scene 1 (chained door!) just like reference 15s!
            sub = sc["caption"].replace('"', '\\"')
            page.evaluate(f'window.setOverlay({"true" if show_title else "false"}, "{sub}")')
            shot = cdp.send("Page.captureScreenshot", {"format": "png", "fromSurface": True})
            # Ensure true transparent RGBA via Playwright screenshot omit_background=True
            p = out_dir / f"ov_{sc['id']:02d}.png"
            page.screenshot(path=str(p), omit_background=True)
            out_pngs.append(p)
    finally:
        browser.close()
        pw.stop()
    return out_pngs


def build_preview_grid(out_dir: Path, timeline: list[dict], overlays: list[Path]) -> Path:
    tw, th = 480, 270
    grid = Image.new("RGB", (tw * 4, th * 2), (4, 4, 8))
    draw = ImageDraw.Draw(grid)
    for idx, sc in enumerate(timeline):
        bp = out_dir / f"bl_prev_{sc['id']}_{sc['key']}.png"
        ov = overlays[idx]
        im = Image.open(bp).convert("RGBA")
        ov_im = Image.open(ov).convert("RGBA")
        comp = Image.alpha_composite(im, ov_im).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        gx, gy = (idx % 4) * tw, (idx // 4) * th
        grid.paste(comp, (gx, gy))
        draw.rectangle([gx + 6, gy + 6, gx + 150, gy + 28], fill=(0, 0, 0))
        draw.text((gx + 10, gy + 10), f"{sc['id']}:{sc['key']}", fill=(250, 204, 21))
    out_grid = out_dir / "preview_horror_8scenes.jpg"
    grid.save(out_grid, quality=92)
    return out_grid


def assemble_final_mp4(out_dir: Path, timeline: list[dict], overlays: list[Path], final_mp4: Path) -> None:
    """Composite each Blender 3D segment with its Devanagari overlay + concat + master audio."""
    overlaid_segs = []
    for idx, sc in enumerate(timeline):
        # Blender appends frame suffix if needed; match glob bl_seg_{id}_*.mp4*
        cands = sorted(out_dir.glob(f"bl_seg_{sc['id']:02d}_{sc['key']}*.mp4"))
        if not cands:
            raise FileNotFoundError(f"Missing Blender segment for {sc['key']}")
        raw_seg = cands[0]
        dur = max(1.0, float(sc["end"]) - float(sc["start"]))
        comp_seg = out_dir / f"comp_seg_{sc['id']:02d}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_seg),
                "-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlays[idx]),
                "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1[v]",
                "-map", "[v]", "-t", f"{dur:.3f}",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                str(comp_seg),
            ],
            check=True,
        )
        overlaid_segs.append(comp_seg)

    concat_txt = out_dir / "concat_horror.txt"
    concat_txt.write_text("\n".join(f"file '{p}'" for p in overlaid_segs) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-i", str(MASTER_AUDIO),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart",
            str(final_mp4),
        ],
        check=True,
    )
    print(f"DONE -> {final_mp4}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--assemble-only", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    timeline = json.loads(TIMELINE_JSON.read_text(encoding="utf-8"))
    bpy_path = WORK_DIR / "render_3d_scenes.py"
    bpy_path.write_text(BLENDER_SCRIPT, encoding="utf-8")

    overlays = render_subtitle_overlays(timeline, WORK_DIR)
    if args.assemble_only:
        assemble_final_mp4(WORK_DIR, timeline, overlays, args.output)
        return 0

    mode = "preview" if args.preview else "full"
    t0 = time.time()
    print(f"Launching Blender 4.4.3 EEVEE_NEXT ({mode}) across {len(timeline)} 3D scenes...", flush=True)
    subprocess.run(
        [BLENDER_BIN, "-b", "-P", str(bpy_path), "--", mode, str(TIMELINE_JSON), str(WORK_DIR), str(FPS)],
        check=True,
    )
    print(f"Blender {mode} finished in {time.time() - t0:.1f}s", flush=True)

    if args.preview:
        grid = build_preview_grid(WORK_DIR, timeline, overlays)
        print("Preview grid:", grid)
        return 0

    assemble_final_mp4(WORK_DIR, timeline, overlays, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
