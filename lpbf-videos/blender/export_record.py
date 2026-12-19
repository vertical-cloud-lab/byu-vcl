"""Exports a recorded scene (lpbfvid/record.py) with its animation, for Unreal Engine 5 or any other 3-D tool.

    blender -b -P blender/export_record.py -- RECORD_DIR OUT.usdc [--fbx OUT.fbx] [--glb OUT.glb] [--blend OUT.blend]
                                                                   [--end N] [--max-variants K]

The animation is the stage-1 video's own, frame for frame: every machine keeps its geometry and every camera move
stays as it was.

  * Each recorded actor becomes one object per mesh it shows during the video (most show one). Its world matrix is
    keyed at every frame the record changes it, CONSTANT between keys, so it is exact at every frame.
  * An object is hidden by keying its scale to 0 (Unreal, USD and FBX all play that back), and also by hide_render
    for Blender itself.
  * The camera is keyed at every recorded frame, with its focal length (vertical sensor fit, 24 mm).
  * Units: metres, z up (the record's millimetres / 1000). Frames run from 0 at the record's frame rate.
  * Materials: base colour, roughness, metalness and opacity from the record's hints. They are placeholders for the
    engine's own materials.
  * Left out: point clouds (powder streams, sparks), which stage 1 draws as particles, and colour changes over time
    (the melt's glow). Redo those as engine effects.
  * An actor whose mesh is rebuilt more than K times (default 6) keeps only its K longest-held shapes, each shown
    until the next: PR 318's multi-doser re-meshes its chain carousel as it indexes, and the strip curtains bend as a
    robot passes, hundreds of shapes each. The export then steps between rest poses; animate those in the engine.

No text or logos are in any record (the stage-1 scripts leave them out before anything is drawn).
"""
import json
import math
import os
import re
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(a) < 2:
        raise SystemExit(__doc__)
    o = dict(rec=a[0], usd=a[1], fbx=None, glb=None, blend=None, end=None, max_variants=6)
    i = 2
    while i < len(a):
        k = a[i].lstrip("-").replace("-", "_")
        o[k] = int(a[i + 1]) if k in ("end", "max_variants") else a[i + 1]
        i += 2
    return o


def lin(c):
    """sRGB 0-1 -> scene linear."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


SCALE = 0.001
O = args()
idx = json.load(open(os.path.join(O["rec"], "index.json")))
D = np.load(os.path.join(O["rec"], "data.npz"))
NAME, FPS = idx["name"], idx["fps"]
NF = idx["n_frames"] if O["end"] is None else min(idx["n_frames"], O["end"] + 1)
t0 = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS
S.frame_start, S.frame_end = 0, NF - 1
S.unit_settings.system = "METRIC"
W, H = idx["size"]
S.render.resolution_x, S.render.resolution_y = W, H
CONST = bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items["CONSTANT"].value

MESH = {}


def mesh(k):
    if k in MESH:
        return MESH[k]
    v = np.asarray(D[f"m{k}v"], np.float32) * SCALE
    f = np.asarray(D[f"m{k}f"], np.int32)
    me = bpy.data.meshes.new(f"m{k}")
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    if len(f):
        me.loops.add(3 * len(f))
        me.polygons.add(len(f))
        me.loops.foreach_set("vertex_index", f.ravel())
        me.polygons.foreach_set("loop_start", np.arange(0, 3 * len(f), 3, dtype=np.int32))
        me.polygons.foreach_set("loop_total", np.full(len(f), 3, np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update()
    me.validate()
    MESH[k] = me
    return me


def material(a):
    m = bpy.data.materials.new(a["name"][:60])
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    col = [lin(c) for c in a["color"]]
    b.inputs["Base Color"].default_value = (*col, 1.0)
    h = a.get("hint") or {}
    s = min(1.0, math.sqrt(max(a.get("specular", 0.0), 0.0) / 0.30))
    b.inputs["Roughness"].default_value = float(min(0.95, max(0.08, h.get("rough", 0.78 - 0.42 * s))))
    b.inputs["Metallic"].default_value = float(h.get("metal", 0.0))
    ops = [v[2] for v in a.get("vis", []) if v[1]]
    op = float(ops[0]) if ops else 1.0
    if op < 0.999:
        b.inputs["Alpha"].default_value = op
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
    return m


def at(frames, f):
    return int(np.searchsorted(frames, f, side="right")) - 1


GF = {int(k[1:-1]): np.asarray(D[k]) for k in D.files if k[0] == "g" and k.endswith("f")}
GM = {int(k[1:-1]): np.asarray(D[k]).reshape(-1, 4, 4) for k in D.files if k[0] == "g" and k.endswith("m")}
EYE = np.eye(4)


def world(g, f):
    i = at(GF[g], f) if g in GF else -1
    m = (GM[g][i] if i >= 0 else EYE).astype(float).copy()
    m[:3, 3] *= SCALE
    return m


def key(ob, path, frames, values):
    """values: (n, k) -> one CONSTANT fcurve per column on ob.<path>."""
    if ob.animation_data is None:
        ob.animation_data_create()
    if ob.animation_data.action is None:
        ob.animation_data.action = bpy.data.actions.new(ob.name)
    act = ob.animation_data.action
    fr = np.asarray(frames, np.float32)
    for j in range(values.shape[1]):
        fc = act.fcurve_ensure_for_datablock(ob, path, index=j)
        fc.keyframe_points.add(len(fr))
        fc.keyframe_points.foreach_set("co", np.column_stack([fr, values[:, j]]).astype(np.float32).ravel())
        fc.keyframe_points.foreach_set("interpolation", np.full(len(fr), CONST, np.int32))
        fc.update()


def clean(s):
    return re.sub(r"[^A-Za-z0-9_]+", "_", s).strip("_")


col = bpy.data.collections.new(NAME)
S.collection.children.link(col)
n_obj = n_anim = n_keys = n_capped = 0
for ai, a in enumerate(idx["actors"]):
    if a.get("kind") == "points" or not a["meshes"]:
        continue
    mat = material(a)
    groups = a.get("groups") or [[0, 0]]
    gf = np.array([g[0] for g in groups])
    vis = a.get("vis") or []
    vf = np.array([v[0] for v in vis]) if vis else np.array([0])
    variants = [v for v in a["meshes"] if v[0] < NF]
    if len(variants) > O["max_variants"]:
        ends = [v[0] for v in variants[1:]] + [NF]
        held = [e - v[0] for v, e in zip(variants, ends)]
        keep = sorted(sorted(range(len(variants)), key=lambda i: -held[i])[:O["max_variants"]])
        if keep[0] != 0:                                   # the first shape stays, so the actor shows from its start
            keep = [0] + keep[1:]
        variants = [variants[i] for i in keep]
        n_capped += 1
    for vi, (f0, k) in enumerate(variants):
        f1 = variants[vi + 1][0] if vi + 1 < len(variants) else NF
        me = mesh(k)
        if not len(me.vertices):
            continue
        ob = bpy.data.objects.new(f"{ai:04d}_{vi}_{clean(a['name'])}"[:62], me)
        col.objects.link(ob)
        ob.active_material = mat
        ob.rotation_mode = "QUATERNION"
        frames = {0, f0}
        if f1 < NF:
            frames.add(f1)
        for j, (g_f, gid) in enumerate(groups):
            g_end = groups[j + 1][0] if j + 1 < len(groups) else NF
            lo, hi = max(g_f, f0), min(g_end, f1)
            if lo >= hi:
                continue
            frames.add(lo)
            if gid in GF:
                c = GF[gid]
                frames.update(int(x) for x in c[(c >= lo) & (c < hi)])
        frames.update(int(v[0]) for v in vis if f0 <= v[0] < f1)
        frames = sorted(x for x in frames if 0 <= x < NF)
        rows = []
        for f in frames:
            gid = groups[max(at(gf, f), 0)][1]
            m = Matrix(world(gid, f).tolist())
            loc, rot, scl = m.decompose()
            v_i = at(vf, f)
            shown = (f0 <= f < f1) and v_i >= 0 and bool(vis) and vis[v_i][1] and vis[v_i][2] > 0.02
            if not shown:
                scl = Vector((0.0, 0.0, 0.0))
            rows.append((f, *loc, *rot, *scl, float(shown)))
        R_ = np.array(rows, float)
        # drop keys that repeat the one before (a held frame recorded again)
        keep = np.ones(len(R_), bool)
        keep[1:] = np.any(np.abs(np.diff(R_[:, 1:], axis=0)) > 1e-7, axis=1)
        R_ = R_[keep]
        if len(R_) == 1:
            f, *vals = R_[0]
            ob.location, ob.rotation_quaternion, ob.scale = vals[0:3], vals[3:7], vals[7:10]
            ob.hide_render = ob.hide_viewport = not bool(vals[10])
        else:
            key(ob, "location", R_[:, 0], R_[:, 1:4])
            key(ob, "rotation_quaternion", R_[:, 0], R_[:, 4:8])
            key(ob, "scale", R_[:, 0], R_[:, 8:11])
            key(ob, "hide_render", R_[:, 0], (1.0 - R_[:, 11:12]))
            n_anim += 1
            n_keys += len(R_)
        n_obj += 1

# ---- the camera
cam_data = bpy.data.cameras.new("camera")
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 24.0
cam_data.clip_start, cam_data.clip_end = 0.03, 400.0
cam = bpy.data.objects.new("camera", cam_data)
col.objects.link(cam)
S.camera = cam
cam.rotation_mode = "QUATERNION"
C = np.asarray(D["cam"])
C = C[C[:, 0] < NF]
rows = []
for c in C:
    eye, foc, up = Vector(c[1:4] * SCALE), Vector(c[4:7] * SCALE), Vector(c[7:10])
    fwd = (foc - eye).normalized()
    right = fwd.cross(up).normalized()
    upv = right.cross(fwd)
    M = Matrix((right, upv, -fwd)).transposed().to_4x4()
    q = M.to_quaternion()
    if rows and np.dot(rows[-1][4:8], q) < 0:              # keep the quaternion on one side, for engines that blend
        q = -q
    lens = (cam_data.sensor_height / 2.0) / math.tan(math.radians(float(c[10])) / 2.0)
    rows.append((c[0], *eye, *q, lens))
R_ = np.array(rows, float)
key(cam, "location", R_[:, 0], R_[:, 1:4])
key(cam, "rotation_quaternion", R_[:, 0], R_[:, 4:8])
key(cam_data, "lens", R_[:, 0], R_[:, 8:9])
print(f"{NAME}: {n_obj} objects ({n_anim} animated, {n_keys} keys), {len(MESH)} meshes ({n_capped} actors capped "
      f"at {O['max_variants']} shapes), camera {len(R_)} keys, "
      f"{NF} frames at {FPS} fps, built in {time.time() - t0:.0f} s", flush=True)


def run(label, fn, path, **kw):
    """Call an exporter with the keywords this Blender knows (they change between versions)."""
    props = {p.identifier for p in fn.get_rna_type().properties}
    t = time.time()
    fn(filepath=path, **{k: v for k, v in kw.items() if k in props})
    print(f"{label}: {path} ({os.path.getsize(path) / 1e6:.1f} MB, {time.time() - t:.0f} s)", flush=True)


for p in (O["usd"], O["fbx"], O["glb"], O["blend"]):
    if p:
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
if O["blend"]:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(O["blend"]))
    print(f"blend: {O['blend']}", flush=True)
run("usd", bpy.ops.wm.usd_export, os.path.abspath(O["usd"]), selected_objects_only=False, export_animation=True,
    export_materials=True, generate_preview_surface=True, export_cameras=True, export_lights=False,
    export_uvmaps=False, export_normals=True, evaluation_mode="RENDER")
if O["fbx"]:
    run("fbx", bpy.ops.export_scene.fbx, os.path.abspath(O["fbx"]), use_selection=False, object_types={"MESH", "CAMERA"},
        bake_anim=True, bake_anim_use_all_bones=False, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0, add_leaf_bones=False,
        apply_scale_options="FBX_SCALE_UNITS")
if O["glb"]:
    run("glb", bpy.ops.export_scene.gltf, os.path.abspath(O["glb"]), export_format="GLB", export_animations=True,
        export_force_sampling=True, export_cameras=True, export_yup=True)
