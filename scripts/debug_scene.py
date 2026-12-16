"""CI diagnostic: report huge/central visible meshes and FX animation states."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import config
import render
import shots

sc, cams, w, cast = render._build("preview")
for c in bpy.data.collections:
    print(f"[coll] {c.name} objects={len(c.objects)} hide_render={c.hide_render}")
hosts = {"tall": set(), "blob": set()}
for t in (5.0, 12.0, 47.5, 76.0, 84.0):
    gf = int(round(t * config.FPS))
    sc.frame_set(gf + 1)
    sc.camera = shots.camera_for_frame(cams)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    cam = sc.camera
    print(f"[debug] t={t} gf={gf} cam={cam.name} loc={tuple(round(v,2) for v in cam.matrix_world.translation)}")
    for ob in sc.objects:
        if ob.type != "MESH":
            continue
        eo = ob.evaluated_get(dg)
        if eo.hide_render:
            continue
        corners = [eo.matrix_world @ Vector(c) for c in eo.bound_box]
        ps = [world_to_camera_view(sc, cam, c) for c in corners]
        if not all(p.z > 0 for p in ps):
            continue
        u0, u1 = min(p.x for p in ps), max(p.x for p in ps)
        v0, v1 = min(p.y for p in ps), max(p.y for p in ps)
        if u1 < 0 or u0 > 1 or v1 < 0 or v0 > 1:
            continue
        name = ob.name
        if (u1 - u0) < 0.08 and u1 > 0.15 and u0 < 0.85 and (v1 - v0) > 0.45 and name not in hosts["tall"]:
            hosts["tall"].add(name)
            par = ob.parent.name if ob.parent else "-"
            print(f"[tall] t={t} {name} parent={par} u=({u0:.2f},{u1:.2f}) v=({v0:.2f},{v1:.2f}) scale={tuple(round(v,3) for v in eo.scale)} loc={tuple(round(v,2) for v in eo.matrix_world.translation)}")
        mats = [m.name for m in ob.data.materials if m] if ob.data else []
        if name not in hosts["blob"] and (name.startswith(("smoke_", "impact_", "collapse_", "cat_boulder", "palm_")) or any(m in ("smoke", "water") for m in mats)):
            if 0.05 < (u0 + u1) / 2 < 0.95 and 0.05 < (v0 + v1) / 2 < 0.95:
                hosts["blob"].add(name)
                print(f"[round] t={t} {name} mats={mats} center=({(u0+u1)/2:.2f},{(v0+v1)/2:.2f}) size=({u1-u0:.2f},{v1-v0:.2f}) scale={tuple(round(v,3) for v in eo.scale)} loc={tuple(round(v,2) for v in eo.matrix_world.translation)}")
    if t in (5.0, 12.0, 76.0):
        for nm in ("flame_0", "flame_1", "flame_20", "fire_arrow_0", "flag_pole", "keep", "starter_house", "tent_0", "command_tent", "ladder_1", "cat_boulder"):
            ob = bpy.data.objects.get(nm)
            if ob is None:
                print(f"[obj] {nm} MISSING"); continue
            eo = ob.evaluated_get(dg)
            mats = [m.name for m in ob.data.materials if m] if ob.type == "MESH" and ob.data else []
            print(f"[obj] t={t} {nm} hide={eo.hide_render} scale={tuple(round(v,4) for v in eo.scale)} loc={tuple(round(v,2) for v in eo.matrix_world.translation)} mats={mats} parent={ob.parent.name if ob.parent else '-'}")
lc = bpy.context.view_layer.layer_collection.children.get("FX")
if lc:
    print(f"[fxcoll] exclude={lc.exclude} hide_viewport={lc.hide_viewport} coll_hide_render={lc.collection.hide_render}")
fm = bpy.data.materials.get("fire")
if fm and fm.node_tree:
    b = fm.node_tree.nodes.get("Principled BSDF")
    print(f"[firemat] alpha={b.inputs['Alpha'].default_value} emit_strength={b.inputs['Emission Strength'].default_value} emit={tuple(b.inputs['Emission Color'].default_value)}")
