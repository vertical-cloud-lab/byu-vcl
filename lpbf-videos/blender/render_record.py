"""Re-renders a recorded scene (lpbfvid/record.py) in Blender: path-traced, soft shadows, real materials.

    blender -b -P blender/render_record.py -- RECORD_DIR OUT_DIR [options]

      --engine CYCLES|EEVEE      (CYCLES)
      --device GPU|CPU           (GPU if Blender finds one, else CPU)
      --samples N                (48, with OpenImageDenoise)
      --size WxH                 (the record's own size)
      --start N --end N          frame range, inclusive (the whole record)
      --step K                   every K-th frame (1): --step 3 turns a 30 fps record into a 10 fps draft
      --still N                  one frame only, to OUT_DIR/still_NNNNN.png
      --jpeg                     JPEG frames (quality 95) instead of PNG
      --no-encode                leave the frames, don't make the MP4
      --exposure EV              (-0.2)

RECORD_DIR holds index.json and data.npz. Frames go to OUT_DIR/frames/f_NNNNN.png and are skipped if they exist, so
a stopped run picks up where it left off. A held frame (nothing moved since the one before) is copied, not rendered.
At the end the frames are encoded to OUT_DIR/<name>.mp4 with ffmpeg, if there is one (system, or imageio-ffmpeg).

Nothing is added to the scene: every object is one recorded actor, with its recorded colour and opacity, moved by
its group's recorded matrix. Only the light is new (a soft sky and one sun) and each surface gets a roughness and,
for bare metal and glass, a metallic or transmission value from the hints recorded with it. No text, no logos.
Units: the record is in millimetres, z up; the scene is built in metres.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(a) < 2:
        raise SystemExit(__doc__)
    o = dict(rec=a[0], out=a[1], engine="CYCLES", device=None, samples=48, size=None, start=None, end=None, step=1,
             still=None, jpeg=False, encode=True, exposure=-0.2)
    i = 2
    while i < len(a):
        k = a[i]
        if k == "--jpeg":
            o["jpeg"] = True
        elif k == "--no-encode":
            o["encode"] = False
        else:
            v = a[i + 1]
            i += 1
            key = k.lstrip("-")
            o[key] = v if key in ("engine", "device", "size") else (float(v) if key == "exposure" else int(v))
        i += 1
    return o


def lin(c):
    """sRGB 0-1 -> scene linear."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


SCALE = 0.001
O = args()
idx = json.load(open(os.path.join(O["rec"], "index.json")))
D = np.load(os.path.join(O["rec"], "data.npz"))
NAME, FPS, NF = idx["name"], idx["fps"], idx["n_frames"]
W, H = (int(v) for v in O["size"].split("x")) if O["size"] else idx["size"]

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.fps = FPS
S.unit_settings.system = "METRIC"

# ------------------------------------------------------------------------------------------------ render engine
if O["engine"].upper().startswith("EEVEE"):
    S.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
else:
    S.render.engine = "CYCLES"
    dev = (O["device"] or "GPU").upper()
    got_gpu = False
    if dev == "GPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == kind]
                if gpus:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    got_gpu = True
                    print(f"cycles: {kind}, {[d.name for d in gpus]}", flush=True)
                    break
            except Exception:
                continue
    S.cycles.device = "GPU" if got_gpu else "CPU"
    if dev == "GPU" and not got_gpu:
        print("cycles: no GPU found, rendering on the CPU", flush=True)
    S.cycles.samples = O["samples"]
    S.cycles.use_adaptive_sampling = True
    S.cycles.adaptive_threshold = 0.02
    S.cycles.use_denoising = True
    try:
        S.cycles.denoiser = "OPENIMAGEDENOISE"
        S.cycles.denoising_use_gpu = got_gpu
    except Exception:
        pass
    S.cycles.max_bounces = 6
    S.cycles.diffuse_bounces = 3
    S.cycles.glossy_bounces = 3
    S.cycles.transmission_bounces = 6
    S.cycles.transparent_max_bounces = 24
    S.render.use_persistent_data = True
S.render.film_transparent = False
try:
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
S.view_settings.exposure = O["exposure"]
S.render.image_settings.file_format = "JPEG" if O["jpeg"] else "PNG"
if O["jpeg"]:
    S.render.image_settings.quality = 95
else:
    S.render.image_settings.color_mode = "RGB"
    S.render.image_settings.compression = 15

# ------------------------------------------------------------------------------------------------ light
bg = idx.get("background") or "#eef1f4"
bgc = [lin(int(bg[i:i + 2], 16) / 255) for i in (1, 3, 5)]
world = bpy.data.worlds.new("world")
S.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
mix = nt.nodes.new("ShaderNodeMixShader")
lp = nt.nodes.new("ShaderNodeLightPath")
sky = nt.nodes.new("ShaderNodeBackground")          # what lights the scene: a soft, slightly warm overcast
sky.inputs["Color"].default_value = (1.0, 0.98, 0.95, 1.0)
sky.inputs["Strength"].default_value = 0.55
cam_bg = nt.nodes.new("ShaderNodeBackground")       # what the camera sees behind the scene: the record's backdrop
cam_bg.inputs["Color"].default_value = (*bgc, 1.0)
cam_bg.inputs["Strength"].default_value = 5.5
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
nt.links.new(sky.outputs["Background"], mix.inputs[1])
nt.links.new(cam_bg.outputs["Background"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
sun_data = bpy.data.lights.new("sun", "SUN")
sun_data.energy = 2.0
sun_data.angle = math.radians(9.0)                  # a wide sun: soft-edged shadows
sun = bpy.data.objects.new("sun", sun_data)
S.collection.objects.link(sun)
sun.rotation_euler = (math.radians(38.0), 0.0, math.radians(-35.0))

# ------------------------------------------------------------------------------------------------ meshes
t0 = time.time()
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


METAL_WORDS = ("steel", "galv", "brass", "alu", "stainless", "chrome", "bolt", "screw", "rail", "cylinder")
# sheet that the record draws see-through so the camera can look past it (PR 441's enclosure panels and roof, glass,
# vinyl strips, guard windows). Path-traced at the record's opacity they turn milky in sunlight, so their opacity is
# scaled down here and they are given a smooth surface: clear sheet with a sheen, not fog.
SEE_THROUGH = {"panel": 0.45, "roof": 0.35, "strip": 0.7, "glass": 0.7, "acrylic": 0.7, "tinted": 0.9, "canvas": 0.9,
               "fused_silica": 0.6, "pc": 0.8}


def material(a):
    m = bpy.data.materials.new(a["name"][:60])
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    col = [lin(c) for c in a["color"]]
    b.inputs["Base Color"].default_value = (*col, 1.0)
    h = a.get("hint") or {}
    s = min(1.0, math.sqrt(max(a.get("specular", 0.0), 0.0) / 0.30))          # PR 318's 0-1 shininess
    rough = h.get("rough", 0.78 - 0.42 * s)
    metal = h.get("metal", 0.0)
    key = h.get("mat", "")
    if not h and s > 0.75 and any(w in a["name"].lower() for w in METAL_WORDS):
        metal = 0.85
    b.inputs["Roughness"].default_value = float(min(0.95, max(0.08, rough)))
    b.inputs["Metallic"].default_value = float(metal)
    emit = h.get("emit", 0.0)
    if emit <= 0 and a.get("ambient", 0.0) >= 0.7:
        emit = 1.0                                                            # PR 318 draws lit things at high ambient
    if emit > 0 and "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*col, 1.0)
        b.inputs["Emission Strength"].default_value = 2.5 * emit
    if key in SEE_THROUGH:
        b.inputs["Roughness"].default_value = 0.08
    return m, b


OBJ = {}
for a in idx["actors"]:
    if a.get("kind") == "points" or not a["meshes"]:
        continue
    me = mesh(a["meshes"][0][1])
    ob = bpy.data.objects.new(a["name"][:60], me)
    S.collection.objects.link(ob)
    mat, bsdf = material(a)
    ob.data.materials.clear() if len(a["meshes"]) > 1 else None
    ob.active_material = mat
    ob.material_slots[0].link = "OBJECT"
    ob.material_slots[0].material = mat
    a["_ob"], a["_bsdf"], a["_mat"] = ob, bsdf, mat
    a["_mf"] = np.array([m[0] for m in a["meshes"]])
    a["_vf"] = np.array([v[0] for v in a["vis"]]) if a["vis"] else np.array([0])
    a["_gf"] = np.array([g[0] for g in a.get("groups", [[0, 0]])])
    a["_cf"] = np.array([c[0] for c in a["colors"]]) if a["colors"] else None
    a["_state"] = {}
    OBJ[a["name"]] = a
GF = {int(k[1:-1]): np.asarray(D[k]) for k in D.files if k[0] == "g" and k.endswith("f")}
GM = {int(k[1:-1]): np.asarray(D[k]).reshape(-1, 4, 4) for k in D.files if k[0] == "g" and k.endswith("m")}
CAM = np.asarray(D["cam"])
print(f"scene: {len(OBJ)} objects, {len(MESH)} meshes, {time.time() - t0:.1f} s", flush=True)

cam_data = bpy.data.cameras.new("cam")
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 24.0
cam_data.clip_start, cam_data.clip_end = 0.03, 400.0
cam = bpy.data.objects.new("cam", cam_data)
S.collection.objects.link(cam)
S.camera = cam


def at(frames, f):
    return int(np.searchsorted(frames, f, side="right")) - 1


def pose(f):
    """Put the scene in the record's state at frame f. -> a signature that is equal for identical frames."""
    sig = []
    i = at(CAM[:, 0], f)
    c = CAM[max(i, 0)]
    eye, foc, up, va = Vector(c[1:4] * SCALE), Vector(c[4:7] * SCALE), Vector(c[7:10]), float(c[10])
    fwd = (foc - eye).normalized()
    right = fwd.cross(up).normalized()
    upv = right.cross(fwd)
    M = Matrix((right, upv, -fwd)).transposed().to_4x4()
    M.translation = eye
    cam.matrix_world = M
    cam_data.lens = (cam_data.sensor_height / 2.0) / math.tan(math.radians(va) / 2.0)
    sig.append(("cam", i))
    gcache = {}
    for a in OBJ.values():
        st, ob = a["_state"], a["_ob"]
        g = a.get("groups", [[0, 0]])[max(at(a["_gf"], f), 0)][1]
        gi = gcache.get(g)
        if gi is None:
            gi = gcache[g] = at(GF[g], f) if g in GF else -1
        if st.get("g") != (g, gi):
            st["g"] = (g, gi)
            if gi >= 0:
                m = GM[g][gi].astype(float).copy()
                m[:3, 3] *= SCALE
                ob.matrix_world = Matrix(m.tolist())
        vi = at(a["_vf"], f)
        if st.get("v") != vi:
            st["v"] = vi
            vis, op = (a["vis"][vi][1], a["vis"][vi][2]) if vi >= 0 and a["vis"] else (0, 1.0)
            ob.hide_render = not vis
            ob.hide_viewport = not vis
            op *= SEE_THROUGH.get((a.get("hint") or {}).get("mat", ""), 1.0) if op < 0.999 else 1.0
            a["_bsdf"].inputs["Alpha"].default_value = float(op)
            if hasattr(a["_mat"], "blend_method"):
                try:
                    a["_mat"].blend_method = "BLEND" if op < 0.999 else "OPAQUE"
                except Exception:
                    pass
        mi = at(a["_mf"], f)
        if st.get("m") != mi and mi >= 0:
            st["m"] = mi
            me = mesh(a["meshes"][mi][1])
            if ob.data is not me:
                ob.data = me
                ob.material_slots[0].link = "OBJECT"
                ob.material_slots[0].material = a["_mat"]
        if a["_cf"] is not None:
            ci = at(a["_cf"], f)
            if st.get("c") != ci and ci >= 0:
                st["c"] = ci
                a["_bsdf"].inputs["Base Color"].default_value = (*[lin(v) for v in a["colors"][ci][1:4]], 1.0)
        sig.append((g, gi, vi, mi))
    return hash(tuple(sig))


ext = "jpg" if O["jpeg"] else "png"
os.makedirs(os.path.join(O["out"], "frames"), exist_ok=True)
if O["still"] is not None:
    pose(O["still"])
    S.frame_set(O["still"])
    pose(O["still"])
    S.render.filepath = os.path.join(O["out"], f"still_{O['still']:05d}.{ext}")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"still {O['still']}: {time.time() - t0:.1f} s -> {S.render.filepath}", flush=True)
    sys.exit(0)

start = O["start"] or 0
end = NF - 1 if O["end"] is None else min(O["end"], NF - 1)
frames = list(range(start, end + 1, O["step"]))
last_sig, last_path, done, t0 = None, None, 0, time.time()
for n, f in enumerate(frames):
    path = os.path.join(O["out"], "frames", f"f_{f:05d}.{ext}")
    sig = pose(f)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        last_sig, last_path = sig, path
        continue
    if sig == last_sig and last_path:
        shutil.copyfile(last_path, path)                 # a held frame
    else:
        S.frame_set(f)
        pose(f)
        S.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
    last_sig, last_path = sig, path
    if done and done % 20 == 0:
        el = time.time() - t0
        print(f"{NAME}: frame {f} ({n + 1}/{len(frames)}), {el / done:.2f} s per rendered frame, {el / 60:.1f} min", flush=True)
print(f"{NAME}: {done} frames rendered in {(time.time() - t0) / 60:.1f} min", flush=True)

if O["encode"]:
    ff = shutil.which("ffmpeg")
    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            ff = None
    if ff:
        lst = os.path.join(O["out"], "frames.txt")
        with open(lst, "w") as fh:
            for f in frames:
                fh.write(f"file 'frames/f_{f:05d}.{ext}'\nduration {O['step'] / FPS:.6f}\n")
        mp4 = os.path.join(O["out"], f"{NAME}.mp4")
        subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", f"fps={FPS / O['step']:.6f}",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], check=True)
        print(f"{mp4}: {os.path.getsize(mp4) / 1e6:.1f} MB", flush=True)
    else:
        print("no ffmpeg here: the frames are in", os.path.join(O["out"], "frames"), flush=True)
