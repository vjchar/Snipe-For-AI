"""Simulator master map (greybox) -> assets/blender/simulator/SnipeForAI_MasterMap.blend + FBX per collection.

    lune run tools/roblox/export_sim_map              # writes the shared layout manifest first
    python3 tools/blender/build_sim_map.py [--render] [--no-fbx]

Source of truth: assets/manifests/simulator/SimulatorMap_layout.json, written by the Luau MapLayout from
src/simulator/shared/Config/MapConfig.luau. The Roblox runtime greybox and this .blend come from the same numbers;
change the map in MapConfig, never here or in the .blend.

Conventions (CLAUDE.md): 1 Blender unit = 1 stud, Blender Z up, Roblox = (x, z, -y). The canyon runs toward +Y in
Blender (-Z in Roblox). Every object has rotation 0 and scale 1 (dimensions are baked into the mesh), its origin at
its box centre (so the Roblox CFrame is the centre), and one of the prefixes SM_ (visible geometry), COL_ (invisible
collision), MK_ (markers), REF_ (reference only, never exported).

Faces that can never be seen (resting on or pressed against another solid box) are removed, so there are no
coincident faces and no wasted polygons. Pieces with the same size and the same removed faces share one mesh.
"""
import argparse
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LAYOUT = os.path.join(ROOT, "assets", "manifests", "simulator", "SimulatorMap_layout.json")
BLEND = os.path.join(ROOT, "assets", "blender", "simulator", "SnipeForAI_MasterMap.blend")
FBX_DIR = os.path.join(ROOT, "assets", "exports", "simulator")
ASSETS_MANIFEST = os.path.join(ROOT, "assets", "manifests", "simulator", "SimulatorMap_assets.json")
PREVIEW_DIR = os.path.join(ROOT, "assets", "previews", "simulator")

ROOT_COLLECTION = "SnipeForAI_MasterMap"
COLLECTIONS = ["PlayerArea", "PlayerPlots", "SnipingPlatform", "HuntingCanyon", "CanyonWalls", "Boundaries",
               "FutureExpansion"]
NOT_EXPORTED = {"FutureExpansion"}
TRI_LIMIT, SIZE_LIMIT = 20000, 2048
EPS = 1e-4


# ---------------------------------------------------------------- coordinates
def to_blender(v):
    """Roblox (x, y, z) -> Blender (x, -z, y)."""
    return (v["x"], -v["z"], v["y"])


def dims_to_blender(s):
    return (s["x"], s["z"], s["y"])


def to_roblox(v):
    return [round(v[0], 4), round(v[2], 4), round(-v[1], 4)]


# ---------------------------------------------------------------- naming
def place(part):
    """Layout part -> (collection, object name). Zone pieces go to HuntingCanyon/ZoneNN, walls to CanyonWalls."""
    path, name = part["path"], part["name"]
    seg = path.split("/")
    if seg[0] == "Courtyard" and seg[1:2] == ["Plots"]:
        plot = seg[2].split("_")[1]
        if part["className"] == "SpawnLocation":
            return "PlayerPlots", f"MK_SPAWN_PlayerPlots_{plot}"
        return "PlayerPlots", f"SM_Plot{plot}_{name}"
    if seg[0] == "Courtyard" and seg[1:2] == ["Facilities"]:
        return "PlayerArea", f"SM_Facility_{seg[2]}_{name}"
    if seg[0] == "Courtyard":
        return "PlayerArea", f"SM_{name}"
    if seg[0] == "SnipingPlatform":
        prefix = "COL_" if part["role"] == "barrier" else "SM_"
        return "SnipingPlatform", f"{prefix}SnipingPlatform_{name}"
    if seg[0] == "Canyon" and len(seg) == 3:
        zone = "Zone" + seg[2].split("_")[1]
        if name.startswith("Wall"):
            return "CanyonWalls", f"SM_{zone}_{name}"
        return zone, f"SM_{zone}_{name}"
    if seg[0] == "Canyon":
        return "CanyonWalls", f"SM_Canyon_{name}"
    if seg[0] == "ReservedZones":
        return "FutureExpansion", f"REF_Reserved_Zone{seg[1].split('_')[1]}"
    if seg[0] == "Boundaries":
        return "Boundaries", f"COL_{name}"
    raise ValueError(f"unmapped layout part {path}/{name}")


# ---------------------------------------------------------------- hidden faces
FACES = ("-x", "+x", "-y", "+y", "-z", "+z")  # Roblox axes; y is up


def box_of(p):
    c, s = p["position"], p["size"]
    return {a: (c[a] - s[a] / 2, c[a] + s[a] / 2) for a in "xyz"}


def hidden_faces(p, solids):
    """Faces of p fully covered by a touching solid box (so nobody can ever see them)."""
    b = box_of(p)
    hidden = set()
    for face in FACES:
        axis, side = face[1], face[0]
        plane = b[axis][1] if side == "+" else b[axis][0]
        others = [a for a in "xyz" if a != axis]
        for q in solids:
            if q is p:
                continue
            o = box_of(q)
            touch = o[axis][0] if side == "+" else o[axis][1]
            if abs(touch - plane) > EPS:
                continue
            if all(o[a][0] <= b[a][0] + EPS and o[a][1] >= b[a][1] - EPS for a in others):
                hidden.add(face)
                break
        if face == "-y" and abs(b["y"][0] - (-4)) < EPS:  # foundation bottoms are below everything
            hidden.add(face)
    return keep_full_bounds(hidden)


def keep_full_bounds(hidden):
    """Roblox sizes a MeshPart from its mesh bounds, so the faces left must still span the whole box: on every axis
    either some remaining face lies along it, or both of its end faces remain. Restore faces (bottom first) until so."""
    def ok(h):
        remaining = [f for f in FACES if f not in h]
        for axis in "xyz":
            along = any(f[1] != axis for f in remaining)
            ends = ("-" + axis) not in h and ("+" + axis) not in h
            if not (along or ends):
                return False
        return bool(remaining)
    hidden = set(hidden)
    for face in ("-y", "-x", "+x", "-z", "+z", "+y"):
        if ok(hidden):
            break
        hidden.discard(face)
    assert ok(hidden)
    return hidden


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0


def collection(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


_MATS = {}


def material(key, rgb, alpha=1.0):
    name = f"M_Sim_{key}"
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*[c / 255 for c in rgb], alpha)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*[(c / 255) ** 2.2 for c in rgb], 1)
    bsdf.inputs["Roughness"].default_value = 0.85
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
    _MATS[name] = m
    return m


_MESHES = {}
# Blender-space face for each Roblox face: Roblox (x, y, z) -> Blender (x, -z, y)
BL_FACE = {"-x": (0, -1), "+x": (0, 1), "-y": (2, -1), "+y": (2, 1), "-z": (1, 1), "+z": (1, -1)}


def box_mesh(dims, hidden, mat):
    key = (tuple(round(d, 4) for d in dims), tuple(sorted(hidden)), mat.name)
    if key in _MESHES:
        return _MESHES[key]
    me = bpy.data.meshes.new(f"ME_Box_{len(_MESHES):03d}")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(dims), verts=bm.verts)
    drop = []
    for f in bm.faces:
        n = f.normal
        for face in hidden:
            axis, sign = BL_FACE[face]
            if abs(n[axis] - sign) < 1e-3:
                drop.append(f)
    bmesh.ops.delete(bm, geom=drop, context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    _MESHES[key] = me
    return me


def build(layout):
    reset()
    scene = bpy.context.scene
    root = collection(ROOT_COLLECTION, scene.collection)
    cols = {n: collection(n, root) for n in COLLECTIONS}
    zone_ids = sorted({p["path"].split("/")[2] for p in layout["parts"] if p["path"].startswith("Canyon/Zones/")})
    for z in zone_ids:
        name = "Zone" + z.split("_")[1]
        cols[name] = collection(name, cols["HuntingCanyon"])

    solids = [p for p in layout["parts"] if p["canCollide"] and p["transparency"] < 1 and p["className"] == "Part"]
    records, markers = [], []
    for p in layout["parts"]:
        col_name, ob_name = place(p)
        loc = to_blender(p["position"])
        if ob_name.startswith("MK_"):
            ob = bpy.data.objects.new(ob_name, None)
            ob.empty_display_type = "ARROWS"
            ob.empty_display_size = 4
            ob.location = loc
            ob["marker_type"] = "SPAWN"
            ob["plot_id"] = p["attributes"].get("PlotId")
            cols[col_name].objects.link(ob)
            markers.append({"name": ob_name, "type": "SPAWN", "plot": p["attributes"].get("PlotId"),
                            "position": to_roblox(loc), "size": [p["size"]["x"], p["size"]["y"], p["size"]["z"]]})
            continue
        if p["role"] in ("barrier", "reserved"):  # invisible / ghost in Roblox: drawn as a faint tint here
            mat = material(p["role"].capitalize(), p["color"], alpha=0.2)
        else:
            mat = material(f"{p['material']}_{'_'.join(map(str, p['color']))}", p["color"])
        hidden = hidden_faces(p, solids) if ob_name.startswith("SM_") else set()
        me = box_mesh(dims_to_blender(p["size"]), hidden, mat)
        ob = bpy.data.objects.new(ob_name, me)
        ob.location = loc
        for k, v in p["attributes"].items():
            ob[k] = v
        ob["map_role"] = p["role"]
        if ob_name.startswith(("COL_", "REF_")):
            ob.display_type = "WIRE"
        cols[col_name].objects.link(ob)
        records.append((p, ob, col_name))
    return cols, records, markers


# ---------------------------------------------------------------- checks
def validate(records):
    errors = []
    for p, ob, _ in records:
        if not ob.name.startswith(("SM_", "COL_", "MK_", "REF_")):
            errors.append(f"{ob.name}: prefix")
        if tuple(ob.rotation_euler) != (0, 0, 0) or tuple(ob.scale) != (1, 1, 1):
            errors.append(f"{ob.name}: transforms not applied")
        tris = sum(len(f.vertices) - 2 for f in ob.data.polygons)
        if tris > TRI_LIMIT:
            errors.append(f"{ob.name}: {tris} tris")
        if max(ob.dimensions) > SIZE_LIMIT + EPS:
            errors.append(f"{ob.name}: {max(ob.dimensions)} studs")
        want = Vector(dims_to_blender(p["size"]))
        if (ob.dimensions - want).length > 1e-3:
            errors.append(f"{ob.name}: dimensions {tuple(ob.dimensions)} != layout {tuple(want)}")
        if any(len(f.vertices) > 4 for f in ob.data.polygons):
            errors.append(f"{ob.name}: n-gon")
    return errors


def export_fbx(cols, records):
    os.makedirs(FBX_DIR, exist_ok=True)
    files = {}
    for name in ["PlayerArea", "PlayerPlots", "SnipingPlatform", "CanyonWalls", "Boundaries"] + \
            sorted(c for c in cols if c.startswith("Zone")):
        obs = [ob for _, ob, col in records if col == name and ob.type == "MESH"]
        if not obs:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        path = os.path.join(FBX_DIR, f"{name}.fbx")
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={"MESH"},
            apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0,
            axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="FACE",
            use_triangles=True, add_leaf_bones=False, bake_anim=False, path_mode="STRIP",
            use_custom_props=False)
        files[name] = os.path.relpath(path, ROOT)
    bpy.ops.object.select_all(action="DESELECT")
    return files


def verify_fbx_roundtrip(files, records):
    """Re-import every FBX and compare each mesh's world size and centre with the layout (1 unit = 1 stud)."""
    want = {ob.name: (Vector(ob.dimensions), Vector(ob.location)) for _, ob, _ in records if ob.type == "MESH"}
    problems, checked = [], 0
    for path in files.values():
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, path))
        bpy.context.view_layer.update()
        for ob in set(bpy.data.objects) - before:
            base = ob.name.rsplit(".", 1)[0] if ob.name not in want else ob.name
            if ob.type == "MESH" and base in want:
                checked += 1
                corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
                size = Vector([max(c[i] for c in corners) - min(c[i] for c in corners) for i in range(3)])
                centre = sum(corners, Vector()) / 8
                dims, loc = want[base]
                if (size - dims).length > 0.01 or (centre - loc).length > 0.01:
                    problems.append(f"{base}: imported size {tuple(round(v, 3) for v in size)} "
                                    f"at {tuple(round(v, 3) for v in centre)}")
            bpy.data.objects.remove(ob)
    for coll in (bpy.data.meshes, bpy.data.materials):
        for d in [d for d in coll if d.users == 0]:
            coll.remove(d)
    return checked, problems


def write_manifest(layout, records, markers, files):
    meshes = []
    for p, ob, col in records:
        if ob.type != "MESH":
            continue
        meshes.append({
            "name": ob.name, "collection": col, "fbx": files.get(col),
            "exported": col not in NOT_EXPORTED,
            "tris": sum(len(f.vertices) - 2 for f in ob.data.polygons),
            "size": [p["size"]["x"], p["size"]["y"], p["size"]["z"]],
            "position": [p["position"]["x"], p["position"]["y"], p["position"]["z"]],
            "color": p["color"], "material": p["material"], "transparency": p["transparency"],
            "canCollide": p["canCollide"], "collisionFidelity": "Box", "role": p["role"],
            "layoutPath": f"{p['path']}/{p['name']}",
        })
    data = {"source": "assets/manifests/simulator/SimulatorMap_layout.json", "blend": os.path.relpath(BLEND, ROOT),
            "units": "studs, Roblox axes (Y up)", "meshes": meshes, "markers": markers,
            "totals": {"meshes": len(meshes), "exported_tris": sum(m["tris"] for m in meshes if m["exported"])}}
    with open(ASSETS_MANIFEST, "w") as f:
        json.dump(data, f, indent=2)
    return data


# ---------------------------------------------------------------- preview renders
def render_previews():
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    sc = bpy.context.scene
    # Headless container: Cycles on the CPU (Workbench/EEVEE need a GPU).
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.render.film_transparent = False
    world = sc.world or bpy.data.worlds.new("LGT_World")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.6, 0.68, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sun = bpy.data.objects.new("LGT_Sun", bpy.data.lights.new("LGT_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    sc.collection.objects.link(sun)
    for c in ("Boundaries",):
        bpy.data.collections[c].hide_render = True
    for ob in bpy.data.objects:
        if ob.name.startswith("COL_"):
            ob.hide_render = True

    def shot(name, loc, rot, lens=None, ortho=None, res=(1600, 900)):
        cam_data = bpy.data.cameras.new(name)
        if ortho:
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = ortho
        else:
            cam_data.lens = lens
        cam_data.clip_end = 20000
        cam = bpy.data.objects.new(f"CAM_{name}", cam_data)
        sc.collection.objects.link(cam)
        cam.location = loc
        cam.rotation_euler = rot
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.filepath = os.path.join(PREVIEW_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)
        return sc.render.filepath

    out = []
    # Player area, straight down (Blender +Y is toward the canyon).
    out.append(shot("SimMap_PlayerArea_Top", (0, -160, 600), (0, 0, 0), ortho=420, res=(1400, 1400)))
    # Whole map, straight down, rotated so the canyon runs left to right.
    out.append(shot("SimMap_Full_Top", (0, 3450, 1000), (0, 0, math.radians(90)), ortho=7700, res=(2400, 500)))
    # Player's view from the sniping platform (eye ~5 studs above the deck), looking down the canyon.
    out.append(shot("SimMap_PlatformView", (0, -20, 46), (math.radians(84), 0, 0), lens=24))
    # Three-quarter overview from behind the courtyard.
    out.append(shot("SimMap_Overview", (420, -720, 420), (math.radians(62), 0, math.radians(30)), lens=28))
    for ob in bpy.data.objects:
        ob.hide_render = False
    bpy.data.collections["Boundaries"].hide_render = False
    bpy.data.objects.remove(sun)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--no-fbx", action="store_true")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

    with open(LAYOUT) as f:
        layout = json.load(f)
    cols, records, markers = build(layout)
    errors = validate(records)
    if errors:
        raise SystemExit("validation failed:\n  " + "\n  ".join(errors))
    files = {} if args.no_fbx else export_fbx(cols, records)
    if files:
        checked, problems = verify_fbx_roundtrip(files, records)
        if problems:
            raise SystemExit("FBX round trip failed:\n  " + "\n  ".join(problems))
        print(f"FBX round trip: {checked} meshes re-imported at 1 unit = 1 stud, sizes and centres match")
    data = write_manifest(layout, records, markers, files)
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
    print(f"Saved {os.path.relpath(BLEND, ROOT)}: {data['totals']['meshes']} meshes "
          f"({len(_MESHES)} unique mesh blocks), {len(markers)} spawn markers, "
          f"{data['totals']['exported_tris']} exported tris, {len(files)} FBX files")
    if args.render:
        for p in render_previews():
            print("rendered", os.path.relpath(p, ROOT))
        bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)


if __name__ == "__main__":
    main()
