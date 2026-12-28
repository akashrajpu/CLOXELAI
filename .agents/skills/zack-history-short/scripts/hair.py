# Real strand hair + beards for MPFB characters (Blender hair Curves, rendered in Cycles with Principled Hair).
# Strands are grown from the body's own skin triangles in rest pose, then parented to the head (or jaw) bone.
import bpy, math, random
import numpy as np
from mathutils import Vector

def _rest_mesh(body):
    mods = [(m, m.show_viewport) for m in body.modifiers]
    for m, _ in mods: m.show_viewport = False
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    W = body.matrix_world; R = W.to_3x3()
    V = np.array([tuple(W @ v.co) for v in me.vertices]); Nv = np.array([tuple((R @ v.normal).normalized()) for v in me.vertices])
    me.calc_loop_triangles()
    T = np.array([tuple(t.vertices) for t in me.loop_triangles])
    ev.to_mesh_clear()
    for m, v in mods: m.show_viewport = v
    def wgrp(name):
        g = body.vertex_groups.get(name); w = np.zeros(len(body.data.vertices))
        if g:
            gi = g.index
            for v in body.data.vertices:
                for x in v.groups:
                    if x.group == gi: w[v.index] = x.weight
        return w
    return V, Nv, T, wgrp

def sample(body, keep, count, seed=1, group=None):
    """random root points (uniform by area) on skin triangles whose 3 corners pass keep(p) (and group weight > .5)"""
    V, Nv, T, wgrp = _rest_mesh(body)
    ok = wgrp("body") > 0.5
    if group is not None: ok &= wgrp(group) > 0.5
    kv = np.array([bool(ok[i]) and keep(Vector(V[i])) for i in range(len(V))])
    T = T[kv[T].all(1)]
    if len(T) == 0: return []
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(T), size=count, p=area / area.sum())
    u = rng.random(count); v = rng.random(count); m = u + v > 1; u[m] = 1 - u[m]; v[m] = 1 - v[m]
    w = 1 - u - v
    P = a[idx] * w[:, None] + b[idx] * u[:, None] + c[idx] * v[:, None]
    Nn = Nv[T[idx, 0]] * w[:, None] + Nv[T[idx, 1]] * u[:, None] + Nv[T[idx, 2]] * v[:, None]
    Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    return list(zip(P, Nn))

def grow(roots, length, comb, npts=8, lift=0.35, gravity=0.0, noise=0.15, clumps=250, clump=0.55, center=None,
         seed=2, frizz=0.0, taper=True, project=True):
    """roots: [(p, n)]; length(p)->m; comb(p, n)->unit vector the hair lies toward.
    lift = how long the strand stands out along the normal before lying along comb. center: keep strands outside
    the sphere through each root (so they don't go into the skull)."""
    rng = random.Random(seed)
    S = []
    for p, n in roots:
        p = Vector(p); n = Vector(n); L = length(p) * rng.uniform(0.75, 1.15)
        cdir = comb(p, n)
        jit = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * noise
        cdir = (cdir + jit - n * (cdir + jit).dot(n)).normalized() if project else (cdir + jit).normalized()
        pts = [p.copy()]; q = p.copy()
        r0 = (p - center).length if center is not None else 0
        for i in range(1, npts):
            t = i / (npts - 1)
            k = min(1.0, t / max(lift, 1e-3))
            d = (n * (1 - k) + cdir * k).normalized() + Vector((0, 0, -gravity * t))
            if frizz: d += Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * frizz * t
            q = q + d.normalized() * (L / (npts - 1))
            if center is not None:
                rv = q - center
                if rv.length < r0 + 0.0015 * i: q = center + rv.normalized() * (r0 + 0.0015 * i)
            pts.append(q.copy())
        S.append(pts)
    # clumping: pull strands toward the shape of a nearby guide (real hair groups into locks)
    if clumps and len(S) > clumps:
        G = rng.sample(range(len(S)), clumps)
        GP = np.array([tuple(S[g][0]) for g in G])
        for s in S:
            r = np.array(tuple(s[0])); gi = G[int(np.argmin(((GP - r) ** 2).sum(1)))]; g = S[gi]
            for i in range(1, npts):
                t = i / (npts - 1); off = (g[i] - g[0])
                s[i] = s[i].lerp(s[0] + off, clump * t)
    return S

def make_curves(name, strands, mat, radius=0.00045, arm=None, bone="head", coll=None):
    hc = bpy.data.hair_curves.new(name)
    npts = len(strands[0])
    hc.add_curves([npts] * len(strands))
    flat = [c for s in strands for p in s for c in p]
    hc.position_data.foreach_set("vector", flat)
    rad = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
    rv = []
    for s in strands:
        for i in range(npts): rv.append(radius * (1 - 0.75 * (i / (npts - 1)) ** 1.5))      # tapered tips
    rad.data.foreach_set("value", rv)
    hc.materials.append(mat)
    ob = bpy.data.objects.new(name, hc)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if arm:
        mw = ob.matrix_world.copy(); ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = bone
        bpy.context.view_layer.update(); ob.matrix_world = mw
    return ob

def hair_mat(name, melanin, redness=0.4, rough=0.38, random_color=0.25, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "MELANIN"
    h.inputs["Melanin"].default_value = melanin; h.inputs["Melanin Redness"].default_value = redness
    h.inputs["Tint"].default_value = (*tint, 1)
    h.inputs["Roughness"].default_value = rough; h.inputs["Radial Roughness"].default_value = 0.35
    h.inputs["Coat"].default_value = 0.1; h.inputs["Random Color"].default_value = random_color
    h.inputs["Random Roughness"].default_value = 0.2
    nt.links.new(h.outputs[0], out.inputs["Surface"])
    return m
