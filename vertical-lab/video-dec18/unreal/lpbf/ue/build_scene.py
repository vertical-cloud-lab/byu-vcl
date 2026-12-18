"""Builds one video in Unreal Engine 5 from a cooked bundle (unreal/cook.py): level, materials, Level Sequence,
light, and a Movie Render Queue job. Runs inside the editor, headless:

    LPBF_BUNDLE=/path/bundle/video3_robots LPBF_FRAMES=/path/frames/video3_robots \
    UnrealEditor-Cmd Lpbf.uproject -ExecutePythonScript=/path/unreal/ue/build_scene.py \
        -RenderOffscreen -unattended -nosplash -nosound -stdout -FullStdOutLogOutput

Environment
  LPBF_BUNDLE   the bundle folder (scene.json, anim.bin, meshes.glb, meshes/)
  LPBF_FRAMES   where the render writes its PNG frames
  LPBF_LOG      a log file of its own, appended to (default: <bundle>/build.log)
  LPBF_RANGE    "start:end" (end exclusive) to render only part of the video, e.g. test frames
  LPBF_STILLS   "f1,f2,..." to render only these frames (one job per frame); wins over LPBF_RANGE
  LPBF_TAG      suffix for this build's queue asset, so a test queue and the full one can coexist
  LPBF_LOOK     a look.json to use in place of the one cooked into the bundle
  LPBF_RELIGHT  1: keep the level, its actors and the Level Sequence as they are; redo only the light, the
                materials' look values (specular, glow) and the render job. For trying a look without importing
                every mesh again.
  LPBF_MATERIAL_KEYS  1: add the record's opacity and colour keys (fades, colour changes) as material parameter
                tracks. Off by default: on 5.8.4 the editor died with a memory fault in its Python layer a moment
                after the first such keys went in (2026-12-01). With it off, a part that fades in is shown
                half see-through (look.json's keyed_opacity) for the frames of its fade and solid after, and a
                surface that changes colour keeps its first colour.

What it makes, under /Game/Lpbf/<name>/:
  Meshes/       one StaticMesh per distinct mesh in the bundle
  Mats/         one material instance per distinct surface
  L_<name>      the level: one StaticMeshActor per bundle object, the camera, the light
  S_<name>      the Level Sequence: transform, visibility, opacity and colour keys, camera cuts
  Q_<name><tag> the Movie Render Queue job (PNG frames, no burn-in, no overlays)
and <bundle>/build_result.json: what was built, the importer's calibration, and anything that fell back.

Nothing here decides where a machine is or how it moves: every key is the bundle's. Every key is constant
(stepped), so frame f of the render shows exactly the record's frame f. The only things added are the light
(a pale backdrop that also lights the scene, one soft sun, and for the scenes the look names a fill light that
travels with the camera), a ground plane if the look asks for one, and the lens.
No text of any kind is created: no burn-in setting, no on-screen messages, actor labels are editor-only names.
"""
import array
import json
import os
import re
import sys
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.environ.get("LPBF_UE_DIR", ".")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import uemath  # noqa: E402

BUNDLE = os.environ["LPBF_BUNDLE"]
FRAMES = os.environ.get("LPBF_FRAMES", os.path.join(BUNDLE, "frames"))
LOG = os.environ.get("LPBF_LOG", os.path.join(BUNDLE, "build.log"))
TAG = os.environ.get("LPBF_TAG", "")
RESULT = dict(ok=False, stage="start", notes=[], fallbacks=[])
T0 = time.time()

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary


def log(msg):
    line = "[lpbf %6.1fs] %s" % (time.time() - T0, msg)
    unreal.log(line)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def note(msg, fallback=False):
    RESULT["fallbacks" if fallback else "notes"].append(msg)
    log(("FALLBACK: " if fallback else "note: ") + msg)


def setp(obj, **props):
    """set_editor_property for each, one at a time: a name this engine version lacks is reported, not fatal."""
    for k, v in props.items():
        try:
            obj.set_editor_property(k, v)
        except Exception as e:
            note("%s has no settable property %s (%s)" % (type(obj).__name__, k, str(e).splitlines()[0][:120]), True)


def enum(cls_name, *names):
    """The first enum member that exists, e.g. enum('MovieSceneKeyInterpolation', 'CONSTANT')."""
    cls = getattr(unreal, cls_name, None)
    for n in names:
        if cls is not None and hasattr(cls, n):
            return getattr(cls, n)
    raise AttributeError("unreal.%s has none of %r" % (cls_name, names))


def subsystem(name):
    return unreal.get_editor_subsystem(getattr(unreal, name))


def asset_tools():
    return unreal.AssetToolsHelpers.get_asset_tools()


def ensure_dir(path):
    if not EAL.does_directory_exist(path):
        EAL.make_directory(path)


# ------------------------------------------------------------------------------------------------- the bundle
with open(os.path.join(BUNDLE, "scene.json")) as fh:
    SC = json.load(fh)
ANIM = array.array("d")
with open(os.path.join(BUNDLE, "anim.bin"), "rb") as fh:
    ANIM.frombytes(fh.read())
if sys.byteorder != "little":
    ANIM.byteswap()
NAME = SC["name"]
N = int(SC["n_frames"])
FPS = int(SC["fps"])
LOOK = SC["look"]
if os.environ.get("LPBF_LOOK"):
    with open(os.environ["LPBF_LOOK"]) as fh:
        LOOK = json.load(fh)
RELIGHT = bool(os.environ.get("LPBF_RELIGHT"))
MAT_KEYS = os.environ.get("LPBF_MATERIAL_KEYS", "") == "1"
XS, CS = int(SC["xf_stride"]), int(SC["cam_stride"])
ROOT = "/Game/Lpbf/%s" % NAME
SHARED = "/Game/Lpbf/Shared"
LEVEL = "%s/L_%s" % (ROOT, NAME)
SEQ = "%s/S_%s" % (ROOT, NAME)


def xf_keys(i):
    m = SC["xf"][i]
    o = m["offset"]
    return [ANIM[o + k * XS:o + (k + 1) * XS] for k in range(m["count"])]


# -------------------------------------------------------------------------------------------------- 1. level
def stage_level():
    ensure_dir("/Game/Lpbf")
    ensure_dir(SHARED)
    if EAL.does_directory_exist(ROOT):
        log("removing the previous build of %s" % ROOT)
        try:
            EAL.delete_directory(ROOT)
        except Exception as e:
            note("could not delete %s: %s" % (ROOT, e), True)
    ensure_dir(ROOT)
    les = subsystem("LevelEditorSubsystem")
    ok = les.new_level(LEVEL)
    if not ok:
        raise RuntimeError("new_level(%s) returned False" % LEVEL)
    log("level %s" % LEVEL)


# ------------------------------------------------------------------------------------------------- 2. meshes
def static_meshes_under(path):
    out = {}
    for p in EAL.list_assets(path, recursive=True, include_folder=False):
        ad = EAL.find_asset_data(p)
        cls = None
        try:
            cls = str(ad.asset_class_path.asset_name)
        except Exception:
            try:
                cls = str(ad.asset_class)
            except Exception:
                pass
        if cls != "StaticMesh":
            continue
        name = str(ad.asset_name)
        m = re.search(r"(calib|m\d{5})", name)
        if m:
            out.setdefault(m.group(1), str(p).split(".")[0])
    return out


def import_with_tasks(files, dest):
    tasks = []
    for f in files:
        t = unreal.AssetImportTask()
        setp(t, filename=f, destination_path=dest, automated=True, replace_existing=True, save=False)
        tasks.append(t)
    asset_tools().import_asset_tasks(tasks)


def import_with_interchange(files, dest):
    im = unreal.InterchangeManager.get_interchange_manager_scripted()
    for f in files:
        src = unreal.InterchangeManager.create_source_data(f)
        params = unreal.ImportAssetParameters()
        setp(params, is_automated=True, replace_existing=True)
        im.import_asset(dest, src, params)
    try:
        im.wait_until_all_tasks_done(False)
    except Exception:
        pass


def stage_meshes():
    dest = ROOT + "/Meshes"
    ensure_dir(dest)
    want = ["calib"] + list(SC["meshes"])
    whole = [os.path.join(BUNDLE, "meshes.glb")]
    each = [os.path.join(BUNDLE, "meshes", "%s.glb" % m) for m in want]
    have_each = os.path.isdir(os.path.join(BUNDLE, "meshes"))
    tries = [("AssetImportTask, meshes.glb", import_with_tasks, whole),
             ("Interchange import_asset, meshes.glb", import_with_interchange, whole)]
    if have_each:
        tries += [("AssetImportTask, one file per mesh", import_with_tasks, each),
                  ("Interchange import_asset, one file per mesh", import_with_interchange, each)]
    found = {}
    for i, (label, fn, files) in enumerate(tries):
        t = time.time()
        try:
            missing_files = [f for f in files if not os.path.exists(f)]
            if missing_files:
                raise RuntimeError("missing %s" % missing_files[:3])
            if len(files) > 1:                       # only what is still missing
                files = [f for f in files if os.path.basename(f)[:-4] not in found]
            fn(files, dest)
        except Exception as e:
            log("import (%s) raised: %s" % (label, traceback.format_exc(limit=2)))
            note("mesh import '%s' raised %s" % (label, str(e).splitlines()[0][:160]), True)
        found = static_meshes_under(dest)
        missing = [m for m in want if m not in found]
        log("import (%s): %d of %d meshes present after %.1f s" % (label, len(want) - len(missing), len(want),
                                                                   time.time() - t))
        if not missing:
            if i:
                note("meshes came in through: %s" % label, True)
            break
    missing = [m for m in want if m not in found]
    if missing:
        raise RuntimeError("%d meshes did not import, e.g. %s" % (len(missing), missing[:5]))
    RESULT["meshes"] = len(found)
    return found


def stage_calibrate(found):
    sm = unreal.load_asset(found["calib"])
    bb = sm.get_bounding_box()
    mn = (bb.min.x, bb.min.y, bb.min.z)
    mx = (bb.max.x, bb.max.y, bb.max.z)
    a, P = uemath.calibrate(mn, mx)
    RESULT["calibration"] = dict(min=mn, max=mx, a=a, P=P, identity=uemath.is_identity(a, P))
    log("calibration box came in as %s .. %s -> a=%.6g, P=%s%s" % (
        ["%.3f" % v for v in mn], ["%.3f" % v for v in mx], a, P,
        "" if uemath.is_identity(a, P) else "  (not the expected importer: keys will be corrected)"))
    return a, P


# ---------------------------------------------------------------------------------------------- 3. materials
def param(mat, cls_name, name, default, x, y):
    e = MEL.create_material_expression(mat, getattr(unreal, cls_name), x, y)
    setp(e, parameter_name=name, default_value=default)
    return e


def master(name, translucent=False, backdrop=False):
    path = "%s/%s" % (SHARED, name)
    if EAL.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = asset_tools().create_asset(name, SHARED, unreal.Material, unreal.MaterialFactoryNew())
    MP = unreal.MaterialProperty
    if backdrop:
        setp(mat, shading_model=enum("MaterialShadingModel", "MSM_UNLIT"), two_sided=True, is_sky=True)
        col = param(mat, "MaterialExpressionVectorParameter", "Color", unreal.LinearColor(0.85, 0.87, 0.9, 1.0), -500, 0)
        gain = param(mat, "MaterialExpressionScalarParameter", "Brightness", 1.0, -500, 200)
        mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 0)
        MEL.connect_material_expressions(col, "", mul, "A")
        MEL.connect_material_expressions(gain, "", mul, "B")
        MEL.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    else:
        setp(mat, two_sided=True)
        if translucent:
            setp(mat, blend_mode=enum("BlendMode", "BLEND_TRANSLUCENT"),
                 translucency_lighting_mode=enum("TranslucencyLightingMode", "TLM_SURFACE_PER_PIXEL_LIGHTING", "TLM_SURFACE"))
            setp(mat, screen_space_reflections=True)
        base = param(mat, "MaterialExpressionVectorParameter", "BaseColor", unreal.LinearColor(0.5, 0.5, 0.5, 1.0), -500, 0)
        MEL.connect_material_property(base, "", MP.MP_BASE_COLOR)
        for i, (pname, default, prop) in enumerate((("Metallic", 0.0, MP.MP_METALLIC), ("Specular", 0.5, MP.MP_SPECULAR),
                                                     ("Roughness", 0.5, MP.MP_ROUGHNESS))):
            e = param(mat, "MaterialExpressionScalarParameter", pname, default, -500, 200 + 120 * i)
            MEL.connect_material_property(e, "", prop)
        emis = param(mat, "MaterialExpressionVectorParameter", "Emissive", unreal.LinearColor(0.0, 0.0, 0.0, 1.0), -500, 600)
        MEL.connect_material_property(emis, "", MP.MP_EMISSIVE_COLOR)
        if translucent:
            op = param(mat, "MaterialExpressionScalarParameter", "Opacity", 0.5, -500, 760)
            MEL.connect_material_property(op, "", MP.MP_OPACITY)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat)
    log("master material %s" % path)
    return mat


def instance(name, parent):
    """The material instance /Game/Lpbf/<name>/Mats/<name>, made if it is not there yet, on `parent`."""
    path = "%s/Mats/%s" % (ROOT, name)
    if EAL.does_asset_exist(path):
        mic = unreal.load_asset(path)
    else:
        mic = asset_tools().create_asset(name, ROOT + "/Mats", unreal.MaterialInstanceConstant,
                                         unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mic, parent)
    return mic


def stage_materials():
    ensure_dir(ROOT + "/Mats")
    opaque, clear = master("M_LpbfOpaque"), master("M_LpbfClear", translucent=True)
    k_emit = float(LOOK.get("emissive_strength", 6.0))
    out = {}
    for m in SC["materials"]:
        tr = m["kind"] == "translucent"
        mic = instance("MI_%04d" % m["id"], clear if tr else opaque)
        r, g, b = m["color"]
        MEL.set_material_instance_vector_parameter_value(mic, "BaseColor", unreal.LinearColor(r, g, b, 1.0))
        MEL.set_material_instance_scalar_parameter_value(mic, "Metallic", float(m["metallic"]))
        MEL.set_material_instance_scalar_parameter_value(mic, "Roughness", float(m["roughness"]))
        MEL.set_material_instance_scalar_parameter_value(
            mic, "Specular", float(LOOK.get("translucent_specular" if tr else "specular", 0.5)))
        e = float(m["emissive"]) * k_emit
        if e > 0:
            MEL.set_material_instance_vector_parameter_value(mic, "Emissive", unreal.LinearColor(r * e, g * e, b * e, 1.0))
        if tr:
            # opacity None: the record changes it over time (a fade). With the keys it starts from 1; without them
            # it stands at one in-between value for the frames the fade lasts.
            op = m["opacity"] if m["opacity"] is not None else (1.0 if MAT_KEYS else float(LOOK.get("keyed_opacity", 0.6)))
            MEL.set_material_instance_scalar_parameter_value(mic, "Opacity", float(op))
        MEL.update_material_instance(mic)
        out[m["id"]] = mic
    RESULT["materials"] = len(out)
    log("%d material instances" % len(out))
    return out


# ------------------------------------------------------------------------------------------- 4. actors, keys
def corrected(key, calib):
    """(location, (roll, pitch, yaw), scale) for one bundle key under the importer's calibration."""
    rot, scale = list(key[4:13]), list(key[13:16])
    if calib is not None:
        rot, scale = uemath.correct(rot, scale, calib[0], calib[1])
    return (key[1], key[2], key[3]), uemath.rotator(rot), scale


def whole(sec):
    """A section that covers the sequence and holds its first and last values outside it (warm-up frames)."""
    sec.set_range(0, N)
    try:
        sec.set_start_frame_bounded(False)
        sec.set_end_frame_bounded(False)
    except Exception:
        pass
    return sec


def add_transform_keys(binding, keys):
    """A transform track with one constant key wherever a channel's value changes."""
    track = binding.add_track(unreal.MovieScene3DTransformTrack)
    sec = whole(track.add_section())
    chans = list(sec.get_channels_by_type(unreal.MovieSceneScriptingDoubleChannel))
    if len(chans) < 9:
        chans = list(sec.get_all_channels())
    chans = chans[:9]
    const = enum("MovieSceneKeyInterpolation", "CONSTANT")
    last = [None] * 9
    n = 0
    for f, loc, rpy, scale in keys:
        vals = (loc[0], loc[1], loc[2], rpy[0], rpy[1], rpy[2], scale[0], scale[1], scale[2])
        fn = unreal.FrameNumber(int(f))
        for c in range(9):
            if last[c] is None or abs(vals[c] - last[c]) > 1e-9:
                chans[c].add_key(fn, float(vals[c]), interpolation=const)
                last[c] = vals[c]
                n += 1
    return n


def add_visibility_keys(binding, vis):
    track = binding.add_track(unreal.MovieSceneVisibilityTrack)
    sec = whole(track.add_section())
    ch = sec.get_all_channels()[0]
    for f, v in vis:
        ch.add_key(unreal.FrameNumber(int(f)), bool(v))
    return len(vis)


PARAM_KEY_FORM = None


def param_info(name):
    """A material parameter's name as the struct Unreal 5.8's sections ask for (a global parameter, no layer)."""
    info = unreal.MaterialParameterInfo()
    info.set_editor_property("name", name)
    info.set_editor_property("association", enum("MaterialParameterAssociation", "GLOBAL_PARAMETER"))
    info.set_editor_property("index", -1)
    return info


def param_key(sec, kind, name, t, value):
    """One scalar or colour parameter key on a component-material section. The call changed between engine
    versions: (name, time, value) up to 5.6; (parameter info, time, value, layer name, asset name) in 5.8.4, where
    the old form fails with 'required argument layer_name (pos 4)'. The form is chosen from the engine's version
    and never by trying: a call with a name where 5.8.4 wants the struct fails with 'failed to convert parameter
    parameter_info', and failed conversions are a suspect for the memory fault noted under LPBF_MATERIAL_KEYS."""
    global PARAM_KEY_FORM
    if PARAM_KEY_FORM is None:
        m = re.match(r"(\d+)\.(\d+)", str(unreal.SystemLibrary.get_engine_version()))
        PARAM_KEY_FORM = 2 if m and (int(m.group(1)), int(m.group(2))) >= (5, 8) else 0
        note("parameter keys: call form %d for this engine" % PARAM_KEY_FORM)
    fn = getattr(sec, "add_%s_parameter_key" % kind)
    if PARAM_KEY_FORM == 2:
        fn(param_info(name), t, value, "", "")
    else:
        fn(name, t, value)


def add_material_keys(seq, component, opacity, color, ticks, glow=0.0):
    """Opacity and colour keys on the component's material (slot 0). -> number of keys.
    glow: the material's emissive strength; a surface that glows keeps glowing in its new colour."""
    b = seq.add_possessable(component)
    track = b.add_track(unreal.MovieSceneComponentMaterialTrack)
    try:
        track.set_material_info(unreal.ComponentMaterialInfo(
            material_slot_index=0, material_type=enum("ComponentMaterialType", "INDEXED_MATERIAL")))
    except Exception:
        setp(track, material_index=0)
    sec = whole(track.add_section())
    n = 0
    for f, v in opacity or []:
        param_key(sec, "scalar", "Opacity", unreal.FrameNumber(int(f) * ticks), float(v))
        n += 1
    for f, r, g, b_ in color or []:
        t = unreal.FrameNumber(int(f) * ticks)
        param_key(sec, "color", "BaseColor", t, unreal.LinearColor(r, g, b_, 1.0))
        if glow > 0:
            param_key(sec, "color", "Emissive", t, unreal.LinearColor(r * glow, g * glow, b_ * glow, 1.0))
        n += 1
    return n


def stage_sequence():
    seq = asset_tools().create_asset("S_%s" % NAME, ROOT, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(N)
    for fn, v in (("set_work_range_start", 0.0), ("set_work_range_end", N / float(FPS)),
                  ("set_view_range_start", 0.0), ("set_view_range_end", N / float(FPS))):
        try:
            getattr(seq, fn)(v)
        except Exception:
            pass
    tr = seq.get_tick_resolution()
    ticks = int(round(float(tr.numerator) / float(tr.denominator) / FPS))
    log("sequence %s: %d frames at %d fps, %d ticks a frame" % (SEQ, N, FPS, ticks))
    return seq, ticks


def stage_actors(seq, ticks, found, mats, calib):
    eas = subsystem("EditorActorSubsystem")
    movable = enum("ComponentMobility", "MOVABLE")
    meshes = {}
    xf_cache = {}
    counts = dict(actors=0, bound=0, transform_keys=0, visibility_keys=0, material_keys=0, material_tracks_failed=0)
    t_last = time.time()
    for o in SC["objects"]:
        mesh = meshes.get(o["mesh"])
        if mesh is None:
            mesh = meshes[o["mesh"]] = unreal.load_asset(found[o["mesh"]])
        keys = xf_cache.get(o["xf"])
        if keys is None:
            keys = xf_cache[o["xf"]] = [(k[0],) + corrected(k, calib) for k in xf_keys(o["xf"])]
        f0, loc, rpy, scale = keys[0]
        actor = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(loc[0], loc[1], loc[2]),
                                           unreal.Rotator(roll=rpy[0], pitch=rpy[1], yaw=rpy[2]))
        actor.set_actor_scale3d(unreal.Vector(scale[0], scale[1], scale[2]))
        comp = actor.static_mesh_component
        dynamic = len(keys) > 1 or o["vis"] is not None or o.get("opacity") or o.get("color")
        if dynamic:
            comp.set_mobility(movable)
        comp.set_static_mesh(mesh)
        comp.set_material(0, mats[o["mat"]])
        if o["kind"] == "translucent":
            setp(comp, cast_shadow=False)
        actor.set_actor_label("o%04d" % o["id"])
        counts["actors"] += 1
        if dynamic:
            b = seq.add_possessable(actor)
            counts["bound"] += 1
            if len(keys) > 1:
                counts["transform_keys"] += add_transform_keys(b, keys)
            if o["vis"] is not None:
                counts["visibility_keys"] += add_visibility_keys(b, o["vis"])
            if (o.get("opacity") or o.get("color")) and not MAT_KEYS:
                counts["material_keys_skipped"] = counts.get("material_keys_skipped", 0) + 1
            elif o.get("opacity") or o.get("color"):
                try:
                    glow = float(SC["materials"][o["mat"]]["emissive"]) * float(LOOK.get("emissive_strength", 6.0))
                    counts["material_keys"] += add_material_keys(seq, comp, o.get("opacity"), o.get("color"), ticks, glow)
                except Exception as e:
                    counts["material_tracks_failed"] += 1
                    if counts["material_tracks_failed"] == 1:
                        log("material track failed: %s" % traceback.format_exc(limit=3))
                        note("material keys (fades, colour changes) could not be added: %s" % str(e).splitlines()[0][:160], True)
        if time.time() - t_last > 20:
            t_last = time.time()
            log("  ... %d of %d objects" % (counts["actors"], len(SC["objects"])))
    RESULT["objects"] = counts
    log("objects: %s" % counts)


def stage_camera(seq):
    eas = subsystem("EditorActorSubsystem")
    c0 = SC["camera"]
    keys = [ANIM[c0["offset"] + k * CS:c0["offset"] + (k + 1) * CS] for k in range(c0["count"])]
    first = keys[0]
    rpy = uemath.rotator(list(first[4:13]))
    cam = eas.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(first[1], first[2], first[3]),
                                     unreal.Rotator(roll=rpy[0], pitch=rpy[1], yaw=rpy[2]))
    cam.set_actor_label("ShotCamera")
    cc = cam.get_cine_camera_component()
    try:
        fb = cc.get_editor_property("filmback")
        setp(fb, sensor_width=float(SC["sensor"][0]), sensor_height=float(SC["sensor"][1]))
        cc.set_editor_property("filmback", fb)
        lens = cc.get_editor_property("lens_settings")
        setp(lens, min_focal_length=1.0, max_focal_length=2000.0, min_f_stop=1.2, max_f_stop=32.0)
        cc.set_editor_property("lens_settings", lens)
        focus = cc.get_editor_property("focus_settings")
        setp(focus, focus_method=enum("CameraFocusMethod", "DISABLE", "DO_NOT_OVERRIDE", "NONE"))
        cc.set_editor_property("focus_settings", focus)
    except Exception as e:
        note("camera body settings: %s" % str(e).splitlines()[0][:160], True)
    setp(cc, current_focal_length=float(first[13]), current_aperture=11.0, constrain_aspect_ratio=True)
    b = seq.add_possessable(cam)
    n = add_transform_keys(b, [(k[0], (k[1], k[2], k[3]), uemath.rotator(list(k[4:13])), (1.0, 1.0, 1.0)) for k in keys])
    # focal length, on the camera component
    cb = seq.add_possessable(cc)
    ft = cb.add_track(unreal.MovieSceneFloatTrack)
    ft.set_property_name_and_path("CurrentFocalLength", "CurrentFocalLength")
    fs = whole(ft.add_section())
    fch = fs.get_all_channels()[0]
    const = enum("MovieSceneKeyInterpolation", "CONSTANT")
    last = None
    for k in keys:
        if last is None or abs(k[13] - last) > 1e-9:
            fch.add_key(unreal.FrameNumber(int(k[0])), float(k[13]), interpolation=const)
            last = k[13]
            n += 1
    # video-dec18-v2 (issue 577): depth of field, from look.json's "dof": {"focus_cm": [[frame, cm], ...],
    # "aperture": [[frame, f-number], ...]}. Without it the camera keeps no focus (everything sharp), as before.
    dof = LOOK.get("dof") or {}
    if dof.get("focus_cm"):
        try:
            focus = cc.get_editor_property("focus_settings")
            setp(focus, focus_method=enum("CameraFocusMethod", "MANUAL"),
                 manual_focus_distance=float(dof["focus_cm"][0][1]))
            cc.set_editor_property("focus_settings", focus)
            lin_ = enum("MovieSceneKeyInterpolation", "LINEAR")
            dt = cb.add_track(unreal.MovieSceneFloatTrack)
            dt.set_property_name_and_path("ManualFocusDistance", "FocusSettings.ManualFocusDistance")
            dch = whole(dt.add_section()).get_all_channels()[0]
            for f, d in dof["focus_cm"]:
                dch.add_key(unreal.FrameNumber(int(f)), float(d), interpolation=lin_)
            n += len(dof["focus_cm"])
            if dof.get("aperture"):
                at = cb.add_track(unreal.MovieSceneFloatTrack)
                at.set_property_name_and_path("CurrentAperture", "CurrentAperture")
                ach = whole(at.add_section()).get_all_channels()[0]
                for f, a_ in dof["aperture"]:
                    ach.add_key(unreal.FrameNumber(int(f)), float(a_), interpolation=lin_)
                n += len(dof["aperture"])
            RESULT["dof"] = dict(focus_keys=len(dof["focus_cm"]), aperture_keys=len(dof.get("aperture") or []))
        except Exception as e:
            note("depth of field keys: %s" % str(e).splitlines()[0][:160], True)
    # camera cuts: one section per shot, all on the same camera
    try:
        cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
    except Exception:
        cut_track = seq.add_master_track(unreal.MovieSceneCameraCutTrack)
    try:
        bid = seq.get_binding_id(b)
    except Exception:
        bid = seq.make_binding_id(b, enum("MovieSceneObjectBindingSpace", "LOCAL"))
    cuts = list(SC["cuts"]) + [N]
    for s, e in zip(cuts[:-1], cuts[1:]):
        sec = cut_track.add_section()
        sec.set_range(int(s), int(e))
        sec.set_camera_binding_id(bid)
    RESULT["camera"] = dict(keys=n, shots=len(cuts) - 1)
    log("camera: %d keys, %d shots" % (n, len(cuts) - 1))
    return cam


# ---------------------------------------------------------------------------------------------- 5. the light
def hex_linear(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def stage_light():
    eas = subsystem("EditorActorSubsystem")
    movable = enum("ComponentMobility", "MOVABLE")
    # backdrop: a huge inside-out sphere, unlit, flagged as sky so the sky light captures it
    bg = hex_linear(SC.get("background") or "#eef1f4")
    bd = LOOK.get("backdrop", {})
    mic = instance("MI_Backdrop", master("M_LpbfBackdrop", backdrop=True))
    MEL.set_material_instance_vector_parameter_value(mic, "Color", unreal.LinearColor(bg[0], bg[1], bg[2], 1.0))
    MEL.set_material_instance_scalar_parameter_value(mic, "Brightness", float(bd.get("brightness", 1.0)))
    MEL.update_material_instance(mic)
    sphere = unreal.load_asset("/Engine/BasicShapes/Sphere")
    if sphere is not None:
        dome = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator())
        k = float(bd.get("radius_cm", 60000.0)) / 50.0
        dome.set_actor_scale3d(unreal.Vector(k, k, k))
        dc = dome.static_mesh_component
        dc.set_static_mesh(sphere)
        dc.set_material(0, mic)
        setp(dc, cast_shadow=False)
        # the backdrop is seen and captured by the sky light; it is not a surface for bounce light or reflection rays
        setp(dc, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False, visible_in_ray_tracing=False)
        dome.set_actor_label("Backdrop")
    else:
        note("no /Engine/BasicShapes/Sphere: no backdrop dome", True)
    # ground: a matte plane just under the lowest thing in the scene, in the backdrop's colour
    gr = LOOK.get("ground")
    if gr and SC.get("bounds"):
        plane = unreal.load_asset("/Engine/BasicShapes/Plane")
        gm = instance("MI_Ground", master("M_LpbfOpaque"))
        gc = gr.get("color") or bg
        MEL.set_material_instance_vector_parameter_value(gm, "BaseColor", unreal.LinearColor(gc[0], gc[1], gc[2], 1.0))
        MEL.set_material_instance_scalar_parameter_value(gm, "Roughness", float(gr.get("roughness", 0.9)))
        MEL.set_material_instance_scalar_parameter_value(gm, "Specular", float(gr.get("specular", 0.2)))
        MEL.update_material_instance(gm)
        z = float(SC["bounds"]["min"][2]) - float(gr.get("drop_cm", 0.5))
        cx = 0.5 * (SC["bounds"]["min"][0] + SC["bounds"]["max"][0])
        cy = 0.5 * (SC["bounds"]["min"][1] + SC["bounds"]["max"][1])
        g = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(cx, cy, z), unreal.Rotator())
        s = float(gr.get("size_cm", 100000.0)) / 100.0
        g.set_actor_scale3d(unreal.Vector(s, s, 1.0))
        g.static_mesh_component.set_static_mesh(plane)
        g.static_mesh_component.set_material(0, gm)
        g.set_actor_label("Ground")
    # sky light: captures the backdrop, lights the scene softly from every side
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500), unreal.Rotator())
    sk = sky.light_component
    sk.set_mobility(movable)
    # with a ground under the scene nothing lights it from below; in a void the backdrop is all around
    setp(sk, real_time_capture=True, intensity=float(LOOK.get("sky_intensity", 1.0)),
         lower_hemisphere_is_black=bool(LOOK.get("ground")))
    sky.set_actor_label("Sky")
    # sun: one soft key light
    su = LOOK.get("sun", {})
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000),
                                     unreal.Rotator(roll=0.0, pitch=float(su.get("pitch", -68.0)), yaw=float(su.get("yaw", 300.0))))
    sc = sun.light_component
    sc.set_mobility(movable)
    c = su.get("color", [1.0, 1.0, 1.0])
    setp(sc, intensity=float(su.get("intensity_lux", 4.0)), light_source_angle=float(su.get("source_angle", 10.0)),
         cast_shadows=True)
    try:
        sc.set_light_color(unreal.LinearColor(c[0], c[1], c[2], 1.0))
    except Exception as e:
        note("sun colour: %s" % str(e).splitlines()[0][:120], True)
    sun.set_actor_label("Sun")
    # lens and tone: manual exposure, no vignette, grain, fringe, flare or motion blur
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator())
    setp(ppv, unbound=True)
    s = ppv.get_editor_property("settings")
    po = LOOK.get("post", {})
    for prop, val in (
            ("auto_exposure_method", enum("AutoExposureMethod", "AEM_MANUAL")),
            ("auto_exposure_apply_physical_camera_exposure", False),
            ("auto_exposure_bias", float(LOOK.get("exposure_bias", 0.0))),
            ("vignette_intensity", float(po.get("vignette", 0.0))),
            ("bloom_intensity", float(po.get("bloom", 0.25))),
            ("film_grain_intensity", float(po.get("film_grain", 0.0))),
            ("scene_fringe_intensity", float(po.get("chromatic_aberration", 0.0))),
            ("motion_blur_amount", float(po.get("motion_blur", 0.0))),
            ("lens_flare_intensity", float(po.get("lens_flare", 0.0))),
            ("ambient_occlusion_intensity", float(po.get("ao_intensity", 0.5))),
            ("lumen_scene_lighting_quality", float(po.get("lumen_scene_lighting_quality", 2.0))),
            ("lumen_scene_detail", float(po.get("lumen_scene_detail", 4.0))),
            ("lumen_final_gather_quality", float(po.get("lumen_final_gather_quality", 2.0))),
            ("lumen_reflection_quality", float(po.get("lumen_reflection_quality", 2.0))),
            ("lumen_max_reflection_bounces", int(po.get("lumen_max_reflection_bounces", 2)))):
        try:
            s.set_editor_property("override_" + prop, True)
            s.set_editor_property(prop, val)
        except Exception as e:
            note("post-process setting %s: %s" % (prop, str(e).splitlines()[0][:120]), True)
    try:                                             # reflections that shade what they hit, where the engine offers it
        s.set_editor_property("override_lumen_ray_lighting_mode", True)
        s.set_editor_property("lumen_ray_lighting_mode", enum("LumenRayLightingModeOverride", "HIT_LIGHTING_FOR_REFLECTIONS",
                                                              "HIT_LIGHTING"))
    except Exception as e:
        note("lumen ray lighting mode: %s" % str(e).splitlines()[0][:120], True)
    ppv.set_editor_property("settings", s)
    ppv.set_actor_label("Lens")
    log("light: backdrop, sky light, sun, lens")


def stage_fill():
    """The camera's fill light (look.json, "fill"): a soft, shadowless directional light fixed to the camera, with its
    strength keyed over time in the Level Sequence. Only for the scenes the look names; it is at zero everywhere
    else in time, so the frames outside its keys render as they did without it."""
    fl = LOOK.get("fill") or {}
    keys = (fl.get("keys") or {}).get(NAME) or []
    seq = unreal.load_asset(SEQ)
    # a binding left by an earlier relight points at a light that no longer exists
    try:
        for b in list(seq.get_bindings()):
            if str(b.get_display_name()) in ("Fill", "FillLight"):
                for c in list(b.get_child_possessables()):
                    c.remove()
                b.remove()
    except Exception as e:
        note("old fill-light bindings: %s" % str(e).splitlines()[0][:120], True)
    if not keys:
        RESULT["fill"] = None
        return
    eas = subsystem("EditorActorSubsystem")
    cams = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "ShotCamera"]
    if not cams:
        note("no ShotCamera in the level: no fill light", True)
        return
    fill = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 0), unreal.Rotator())
    fill.set_actor_label("Fill")
    fc = fill.light_component
    fc.set_mobility(enum("ComponentMobility", "MOVABLE"))
    setp(fc, intensity=0.0, cast_shadows=False, light_source_angle=20.0)
    rule = unreal.AttachmentRule
    fill.attach_to_actor(cams[0], "", rule.SNAP_TO_TARGET, rule.SNAP_TO_TARGET, rule.KEEP_WORLD, False)
    tilt = fl.get("tilt") or [0.0, 0.0]
    fill.set_actor_relative_rotation(unreal.Rotator(roll=0.0, pitch=float(tilt[0]), yaw=float(tilt[1])), False, False)
    lux = float(fl.get("lux", 2.0))
    b = seq.add_possessable(fc)
    track = b.add_track(unreal.MovieSceneFloatTrack)
    track.set_property_name_and_path("Intensity", "Intensity")
    sec = whole(track.add_section())
    ch = sec.get_all_channels()[0]
    lin = enum("MovieSceneKeyInterpolation", "LINEAR")
    const = enum("MovieSceneKeyInterpolation", "CONSTANT")
    for i, (f, w) in enumerate(keys):
        # A hard edge (two keys one frame apart, at a camera cut) is held, not ramped: the renderer draws frame N
        # from a moment just before N (see the README: every picture shows the record's frame before), so a ramp
        # between N-1 and N would light the last picture of the old shot and leave the first of the new one dim.
        nxt = keys[i + 1] if i + 1 < len(keys) else None
        hard = nxt is not None and int(nxt[0]) - int(f) == 1 and abs(float(nxt[1]) - float(w)) > 0.2
        ch.add_key(unreal.FrameNumber(int(f)), lux * float(w), interpolation=const if hard else lin)
    on = [f for f, w in keys if w > 0]
    RESULT["fill"] = dict(keys=len(keys), lux=lux, first=min(on) if on else None, last=max(on) if on else None)
    log("fill light: %d keys, up to %.2f lux, frames %s..%s" % (len(keys), lux, RESULT["fill"]["first"], RESULT["fill"]["last"]))
    EAL.save_loaded_asset(seq)


def stage_lightkeys():
    """video-dec18 (issue 577): keys for the light, from look.json's "light_keys"[NAME]. "sun" and "sky": the sun's and
    the sky light's intensity as a factor of the look's (S4's day and night); "backdrop": the backdrop's brightness as
    a factor of the look's; "spots": extra spot lights with their own intensity keys in candela (S2c's melt glow).
    Positions are the record's (mm, z up, right-handed), turned into Unreal's frame here as cook.py does."""
    import math
    lk = (LOOK.get("light_keys") or {}).get(NAME) or {}
    if not lk:
        RESULT["light_keys"] = None
        return
    seq = unreal.load_asset(SEQ)
    # a relight replaces the light actors, so the bindings an earlier build or relight made for them point at
    # nothing (or, if a new actor took the old one's name, would key it twice): take them out first
    try:
        gone = 0
        for b in list(seq.get_bindings()):
            nm = str(b.get_display_name())
            if nm in ("Sun", "Sky", "Backdrop") or nm.startswith("Glow"):
                for c in list(b.get_child_possessables()):
                    c.remove()
                b.remove()
                gone += 1
        if gone:
            log("light keys: %d old bindings removed" % gone)
    except Exception as e:
        note("old light-key bindings: %s" % str(e).splitlines()[0][:120], True)
    eas = subsystem("EditorActorSubsystem")
    actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    lin = enum("MovieSceneKeyInterpolation", "LINEAR")
    tr_ = seq.get_tick_resolution()
    ticks = int(round(float(tr_.numerator) / float(tr_.denominator) / FPS))
    out = {}

    def keyed(component, prop, keys, scale):
        b = seq.add_possessable(component)
        track = b.add_track(unreal.MovieSceneFloatTrack)
        track.set_property_name_and_path(prop, prop)
        sec = whole(track.add_section())
        ch = sec.get_all_channels()[0]
        for f, w in keys:
            ch.add_key(unreal.FrameNumber(int(f)), float(scale) * float(w), interpolation=lin)
        return len(keys)

    su = LOOK.get("sun", {})
    if lk.get("sun") and "Sun" in actors:
        out["sun"] = keyed(actors["Sun"].light_component, "Intensity", lk["sun"], float(su.get("intensity_lux", 4.0)))
    if lk.get("sky") and "Sky" in actors:
        out["sky"] = keyed(actors["Sky"].light_component, "Intensity", lk["sky"], float(LOOK.get("sky_intensity", 1.0)))
    if lk.get("backdrop") and "Backdrop" in actors:
        try:
            comp = actors["Backdrop"].static_mesh_component
            b = seq.add_possessable(comp)
            track = b.add_track(unreal.MovieSceneComponentMaterialTrack)
            try:
                track.set_material_info(unreal.ComponentMaterialInfo(
                    material_slot_index=0, material_type=enum("ComponentMaterialType", "INDEXED_MATERIAL")))
            except Exception:
                setp(track, material_index=0)
            sec = whole(track.add_section())
            base = float(LOOK.get("backdrop", {}).get("brightness", 1.0))
            for f, w in lk["backdrop"]:
                param_key(sec, "scalar", "Brightness", unreal.FrameNumber(int(f) * ticks), base * float(w))
            out["backdrop"] = len(lk["backdrop"])
        except Exception as e:
            note("backdrop brightness keys: %s" % str(e).splitlines()[0][:160], True)
    for i, sp in enumerate(lk.get("spots") or []):
        p, q = sp["pos_mm"], sp["focal_mm"]
        loc = unreal.Vector(p[0] * 0.1, -p[1] * 0.1, p[2] * 0.1)
        dx, dy, dz = (q[0] - p[0]), -(q[1] - p[1]), (q[2] - p[2])
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        a = eas.spawn_actor_from_class(unreal.SpotLight, loc, unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        a.set_actor_label("Glow%d" % i)
        lc = a.get_component_by_class(unreal.SpotLightComponent) or a.light_component
        lc.set_mobility(enum("ComponentMobility", "MOVABLE"))
        try:
            setp(lc, intensity_units=enum("LightUnits", "CANDELAS"))
        except Exception:
            pass
        c = sp.get("color", [1.0, 0.52, 0.18])
        setp(lc, intensity=0.0, attenuation_radius=float(sp.get("radius_cm", 250.0)),
             outer_cone_angle=float(sp.get("cone_deg", 40.0)), inner_cone_angle=float(sp.get("cone_deg", 40.0)) * 0.5,
             cast_shadows=bool(sp.get("shadows", False)))
        try:
            lc.set_light_color(unreal.LinearColor(c[0], c[1], c[2], 1.0))
        except Exception as e:
            note("spot colour: %s" % str(e).splitlines()[0][:120], True)
        out["spot%d" % i] = keyed(lc, "Intensity", sp["keys"], float(sp.get("candela", 6.0)))
    # video-dec18-v2 (issue 577): extra directional lights with keyed intensity in lux (the years' cool moon light)
    for i, dl in enumerate(lk.get("dirs") or []):
        try:
            a = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1200),
                                           unreal.Rotator(roll=0.0, pitch=float(dl.get("pitch", -40.0)),
                                                          yaw=float(dl.get("yaw", 120.0))))
            a.set_actor_label("Glow%s%d" % (dl.get("label", "Dir"), i))
            lc = a.light_component
            lc.set_mobility(enum("ComponentMobility", "MOVABLE"))
            c = dl.get("color", [0.6, 0.7, 1.0])
            setp(lc, intensity=0.0, cast_shadows=bool(dl.get("shadows", False)), light_source_angle=8.0)
            try:
                lc.set_light_color(unreal.LinearColor(c[0], c[1], c[2], 1.0))
            except Exception as e:
                note("directional light colour: %s" % str(e).splitlines()[0][:120], True)
            out["dir%d" % i] = keyed(lc, "Intensity", dl["keys"], float(dl.get("lux", 0.5)))
        except Exception as e:
            note("directional light %d: %s" % (i, str(e).splitlines()[0][:160]), True)
    # video-dec18-v2 (issue 577): point lights, each at a fixed place ("pos_mm") or riding on the object whose actor
    # name is "attach" (the laser spot, the EDM wire), with keyed intensity in candela as the spots above
    labels = {}
    for o in SC.get("objects", []):
        labels.setdefault(o.get("label"), []).append(o["id"])
    for i, pt in enumerate(lk.get("points") or []):
        try:
            loc = unreal.Vector(0, 0, 0)
            if pt.get("pos_mm"):
                p = pt["pos_mm"]
                loc = unreal.Vector(p[0] * 0.1, -p[1] * 0.1, p[2] * 0.1)
            a = eas.spawn_actor_from_class(unreal.PointLight, loc, unreal.Rotator())
            a.set_actor_label("GlowPt%d" % i)
            lc = a.get_component_by_class(unreal.PointLightComponent) or a.light_component
            lc.set_mobility(enum("ComponentMobility", "MOVABLE"))
            try:
                setp(lc, intensity_units=enum("LightUnits", "CANDELAS"))
            except Exception:
                pass
            c = pt.get("color", [1.0, 0.6, 0.3])
            setp(lc, intensity=0.0, attenuation_radius=float(pt.get("radius_cm", 100.0)),
                 source_radius=float(pt.get("source_radius_cm", 0.5)), cast_shadows=bool(pt.get("shadows", False)))
            try:
                lc.set_light_color(unreal.LinearColor(c[0], c[1], c[2], 1.0))
            except Exception as e:
                note("point light colour: %s" % str(e).splitlines()[0][:120], True)
            if pt.get("attach"):
                ids = labels.get(pt["attach"]) or []
                host = actors.get("o%04d" % ids[0]) if ids else None
                if host is None:
                    note("point light %d: no object named %s to ride on" % (i, pt["attach"]), True)
                else:
                    rule = unreal.AttachmentRule
                    a.attach_to_actor(host, "", rule.SNAP_TO_TARGET, rule.KEEP_RELATIVE, rule.KEEP_WORLD, False)
                    off = pt.get("offset_mm") or [0.0, 0.0, 0.0]
                    a.set_actor_relative_location(unreal.Vector(off[0] * 0.1, -off[1] * 0.1, off[2] * 0.1), False, False)
            out["point%d" % i] = keyed(lc, "Intensity", pt["keys"], float(pt.get("candela", 1.0)))
        except Exception as e:
            note("point light %d: %s" % (i, str(e).splitlines()[0][:160]), True)
    RESULT["light_keys"] = out
    log("light keys: %s" % out)
    EAL.save_loaded_asset(seq)


# --------------------------------------------------------------------------------------------- 6. render job
QUEUE_RANGES = None     # video-dec18 (issue 577): set per extra queue (LPBF_QUEUES) by main()


def job_ranges():
    if QUEUE_RANGES is not None:
        return QUEUE_RANGES
    stills = os.environ.get("LPBF_STILLS", "").strip()
    if stills:
        return [(int(f), int(f) + 1) for f in stills.split(",") if f.strip()]
    rng = os.environ.get("LPBF_RANGE", "").strip()
    if rng:
        a, b = rng.split(":")
        return [(max(0, int(a)), min(N, int(b)))]
    return [(0, N)]


def stage_queue():
    r = LOOK.get("render", {})
    qname = "Q_%s%s" % (NAME, TAG)
    qpath = "%s/%s" % (ROOT, qname)
    if EAL.does_asset_exist(qpath):
        EAL.delete_asset(qpath)
    queue = None
    try:
        queue = asset_tools().create_asset(qname, ROOT, unreal.MoviePipelineQueue, None)
    except Exception as e:
        log("create_asset(MoviePipelineQueue) raised: %s" % e)
    as_asset = queue is not None
    if queue is None:
        queue = subsystem("MoviePipelineQueueSubsystem").get_queue()
        for j in list(queue.get_jobs()):
            queue.delete_job(j)
        note("the render queue could not be made as an asset: using the manifest file instead", True)
    for a, b in job_ranges():
        job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
        setp(job, job_name="%s_%05d_%05d" % (NAME, a, b), sequence=unreal.SoftObjectPath(SEQ + "." + SEQ.split("/")[-1]),
             map=unreal.SoftObjectPath(LEVEL + "." + LEVEL.split("/")[-1]), author="", comment="")
        cfg = job.get_configuration()
        for st in list(cfg.get_all_settings()):
            cname = type(st).__name__
            if "BurnIn" in cname or "JPG" in cname or "WidgetRender" in cname:
                cfg.remove_setting(st)
        out = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        setp(out, output_directory=unreal.DirectoryPath(FRAMES), file_name_format="{frame_number}",
             output_resolution=unreal.IntPoint(int(SC["size"][0]), int(SC["size"][1])), zero_pad_frame_numbers=5,
             override_existing_output=True, use_custom_playback_range=True, custom_start_frame=int(a),
             custom_end_frame=int(b), handle_frame_count=0, auto_version=False)
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
        aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
        mode = str(r.get("anti_aliasing", "none")).lower()
        setp(aa, spatial_sample_count=int(r.get("spatial_samples", 8)), temporal_sample_count=int(r.get("temporal_samples", 1)),
             render_warm_up_count=int(r.get("warm_up_frames", 32)), engine_warm_up_count=int(r.get("engine_warm_up_frames", 8)),
             render_warm_up_frames=True)
        if mode == "none":
            setp(aa, override_anti_aliasing=True, anti_aliasing_method=enum("AntiAliasingMethod", "AAM_NONE"))
        elif mode == "tsr":
            setp(aa, override_anti_aliasing=True, anti_aliasing_method=enum("AntiAliasingMethod", "AAM_TSR"))
        cv = cfg.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
        for k, v in LOOK.get("cvars", {}).items():
            try:
                cv.add_or_update_console_variable(k, float(v))
            except Exception as e:
                note("console variable %s: %s" % (k, str(e).splitlines()[0][:120]), True)
        setp(cv, start_console_commands=["DisableAllScreenMessages"])
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineGameOverrideSetting)
        kinds = sorted(type(st).__name__ for st in cfg.get_all_settings())
        log("job %s: frames %d..%d, settings %s" % (job.get_editor_property("job_name"), a, b - 1, kinds))
        RESULT.setdefault("job_settings", kinds)
    # The same queue as a manifest file under Saved/MovieRenderPipeline, which is what the editor's own "render in
    # a new process" hands to -MoviePipelineConfig. It is the fallback if the queue could not be made as an asset.
    # save_queue_to_manifest_file always writes QueueManifest.utxt, so each job's copy gets its own name.
    manifest = None
    try:
        res = unreal.MoviePipelineEditorLibrary.save_queue_to_manifest_file(queue)
        written = str(res[1] if isinstance(res, tuple) else res)
        saved = os.path.abspath(str(unreal.Paths.project_saved_dir()))
        src = written if os.path.isabs(written) else os.path.join(saved, "MovieRenderPipeline", os.path.basename(written))
        if os.path.exists(src):
            import shutil
            shutil.copyfile(src, os.path.join(os.path.dirname(src), "%s.utxt" % qname))
            manifest = "MovieRenderPipeline/%s.utxt" % qname
        else:
            note("the queue manifest was reported at %s but is not there" % written, True)
    except Exception as e:
        note("no queue manifest: %s" % str(e).splitlines()[0][:160], True)
    if as_asset:
        EAL.save_loaded_asset(queue)
    RESULT["queue"] = dict(asset=(qpath + "." + qname) if as_asset else None, manifest=str(manifest) if manifest else None,
                           jobs=len(job_ranges()), frames_dir=FRAMES)
    log("render queue: %s" % RESULT["queue"])


def stage_save():
    subsystem("LevelEditorSubsystem").save_current_level()
    EAL.save_directory("/Game/Lpbf", only_if_is_dirty=True, recursive=True)
    log("saved")


def stage_relight():
    """Open the level that is already built and take out the light, so stage_light can put a new one in."""
    les = subsystem("LevelEditorSubsystem")
    if not les.load_level(LEVEL):
        raise RuntimeError("load_level(%s) returned False: build the level first" % LEVEL)
    eas = subsystem("EditorActorSubsystem")
    gone = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label() in ("Backdrop", "Ground", "Sky", "Sun", "Lens", "Fill") or a.get_actor_label().startswith("Glow"):
            eas.destroy_actor(a)
            gone += 1
    log("relight: %s opened, %d light actors removed" % (LEVEL, gone))


def extra_queues():
    """video-dec18 (issue 577): LPBF_QUEUES='{"_s1": "0:300", "_s4": "2100:3450", ...}' makes one more render queue
    per tag from the same build, each with its own frames folder (<frames root>/<name><tag>) and its own
    build_result<tag>.json, so render.sh NAME --tag TAG can render any of them, in parallel jobs."""
    global TAG, QUEUE_RANGES, FRAMES
    spec = json.loads(os.environ.get("LPBF_QUEUES") or "{}")
    if not spec:
        return
    tag0, frames0, queue0 = TAG, FRAMES, RESULT.get("queue")
    root = os.path.dirname(FRAMES.rstrip("/"))
    made = {}
    for tag, ranges in spec.items():
        TAG, FRAMES = tag, os.path.join(root, NAME + tag)
        QUEUE_RANGES = [tuple(int(x) for x in r.split(":")) for r in ranges.split(",")]
        stage_queue()
        made[tag] = RESULT["queue"]
        with open(os.path.join(BUNDLE, "build_result%s.json" % tag), "w") as fh:
            json.dump(dict(RESULT, extra_queue_of=tag0), fh, indent=1, default=str)
    stage_save()
    TAG, FRAMES, QUEUE_RANGES = tag0, frames0, None
    RESULT["queue"] = queue0
    RESULT["extra_queues"] = made
    log("extra queues: %s" % sorted(made))


def main():
    log("%s %s from %s (engine %s)" % ("relight" if RELIGHT else "build", NAME, BUNDLE,
                                       unreal.SystemLibrary.get_engine_version()))
    RESULT["engine"] = str(unreal.SystemLibrary.get_engine_version())
    RESULT["name"] = NAME
    RESULT["relight"] = RELIGHT
    RESULT["material_keys"] = MAT_KEYS
    st = {}

    def meshes():
        st["found"] = stage_meshes()

    def calibrate():
        a, P = stage_calibrate(st["found"])
        st["calib"] = None if uemath.is_identity(a, P) else (a, P)

    def materials():
        st["mats"] = stage_materials()

    def sequence():
        st["seq"], st["ticks"] = stage_sequence()

    def actors():
        stage_actors(st["seq"], st["ticks"], st["found"], st["mats"], st["calib"])

    def camera():
        stage_camera(st["seq"])

    if RELIGHT:
        stages = [("relight", stage_relight), ("materials", materials), ("light", stage_light), ("fill", stage_fill),
                  ("lightkeys", stage_lightkeys), ("save", stage_save), ("queue", stage_queue), ("save", stage_save)]
    else:
        stages = [("level", stage_level), ("meshes", meshes), ("calibrate", calibrate), ("materials", materials),
                  ("sequence", sequence), ("actors", actors), ("camera", camera), ("light", stage_light),
                  ("fill", stage_fill), ("lightkeys", stage_lightkeys), ("save", stage_save), ("queue", stage_queue),
                  ("save", stage_save)]
    try:
        for name, fn in stages:
            RESULT["stage"] = name
            fn()
        RESULT["ok"] = True
        RESULT["stage"] = "done"
        extra_queues()
    except Exception:
        RESULT["error"] = traceback.format_exc()
        log("FAILED at stage %s:\n%s" % (RESULT["stage"], RESULT["error"]))
    RESULT["seconds"] = round(time.time() - T0, 1)
    with open(os.path.join(BUNDLE, "build_result%s.json" % TAG), "w") as fh:
        json.dump(RESULT, fh, indent=1, default=str)
    log("result: ok=%s stage=%s, %d fallbacks, %.0f s" % (RESULT["ok"], RESULT["stage"], len(RESULT["fallbacks"]),
                                                          RESULT["seconds"]))


main()
