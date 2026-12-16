"""Camera coverage, lighting timeline and timeline markers for the 99 s film."""
from __future__ import annotations

import math
import random

import bpy

import voxel as V
from mathutils import Vector
from voxel import camera, key_camera, aim
from world import F

D = math.radians


def _mark(scene, shot, cam):
    m = scene.timeline_markers.new(f"{shot['id']}_{shot['slug']}", frame=shot["start_frame"] + 1)
    m.camera = cam


def _bezier(cam):
    if cam.animation_data and cam.animation_data.action:
        for fc in cam.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def _sha(cam, t0, t1, amp=.05, step=2):
    """Add a tiny handheld/impact shake to the camera around t0..t1."""
    rnd = random.Random(int(t0 * 1000))
    fcs = {}
    if cam.animation_data and cam.animation_data.action:
        for fc in cam.animation_data.action.fcurves:
            if fc.data_path == "location":
                fcs[fc.array_index] = fc
    for f in range(F(t0), F(t1) + 1, step):
        base = Vector((fcs[i].evaluate(f) if i in fcs else cam.location[i] for i in range(3)))
        cam.location = base + Vector((rnd.uniform(-amp, amp), rnd.uniform(-amp, amp),
                                      rnd.uniform(-amp, amp) * .6))
        cam.keyframe_insert("location", frame=f)


def build_cameras(scene):
    import config
    cams = {}

    def make(sid, keys, shake=None):
        t0, loc0, tgt0, lens0 = keys[0]
        c = camera(f"cam_{sid}", loc0, tgt0, lens0)
        for t, loc, tgt, lens in keys:
            key_camera(c, F(t), loc, tgt, lens)
        _bezier(c)
        if shake:
            _sha(c, *shake)
        cams[sid] = c
        return c

    # 01 aerial dawn: whole mesa, lone wooden fort, enemy still far away
    make("s01", [(0, (78, -108, 36), (0, -2, 4.0), 28),
                 (2, (65, -92, 31), (0, -2, 4.0), 30),
                 (4, (52, -78, 27), (0, -2, 4.0), 33)])
    # 02 low track along the palisade
    make("s02", [(4, (15, -20, 2.8), (0, -8, 2.5), 30),
                 (5.8, (6, -20, 2.5), (0, -8, 2.5), 32),
                 (7.5, (-5, -19, 2.3), (0, -8, 2.7), 34)])
    # 03 fire arrows from the raider line
    make("s03", [(7.5, (0, -35, 2.6), (0, -9, 3.4), 35),
                 (9.0, (0, -32, 3.1), (0, -9, 3.7), 38),
                 (10.5, (0, -30, 3.4), (0, -9, 3.8), 40)])
    # 04 palisade burns
    make("s04", [(10.5, (12, -25, 2.3), (1.5, -9, 3.0), 34),
                 (12.2, (9, -23.5, 2.4), (0.5, -9, 3.2), 37),
                 (14.0, (6, -22, 2.6), (0, -9, 3.4), 40)])
    # 05 stone wall rises, crane up
    make("s05", [(14.0, (-32, -32, 2.4), (-8, -12, 5.0), 28),
                 (15.8, (-27, -29, 6.0), (-6, -12, 7.0), 28),
                 (17.5, (-23, -26, 12.0), (-4, -12, 8.0), 30)])
    # 06 long ladders
    make("s06", [(17.5, (-18, -27, 1.4), (0, -12, 6.0), 28),
                 (19.2, (-12, -25, 2.8), (-2, -12, 7.0), 30),
                 (21.0, (-7, -23, 4.6), (0, -12, 7.4), 32)])
    # 07 stone teeth / close combat on the parapet
    make("s07", [(21.0, (9.5, -16.0, 10.1), (0, -12, 9.3), 50),
                 (22.6, (7.5, -15.4, 10.3), (-0.5, -12, 9.5), 58),
                 (24.5, (-5.5, -16.5, 10.4), (-2, -12, 9.5), 60)])
    # 08 sapping at the base
    make("s08", [(24.5, (-12, -21, 1.0), (-4, -12, 1.2), 32),
                 (26.4, (-8, -18, 1.0), (-3, -12, 1.0), 40),
                 (28.0, (-6, -16, 0.9), (-2.5, -12, 0.9), 50)])
    # 09 collapse
    c = make("s09", [(28.0, (-36, -36, 4.5), (-4, -12, 4.0), 28),
                     (29.6, (-28, -30, 5.0), (-4, -12, 4.5), 30),
                     (31.5, (-22, -25, 5.0), (-4, -12, 4.5), 35)],
             shake=(29.3, 30.5, .14, 2))
    # 10 moat overhead
    make("s10", [(31.5, (44, -44, 48), (0, 0, 0), 35),
                 (33.2, (34, -34, 40), (0, 0, 0), 35),
                 (35.0, (26, -26, 34), (0, 0, 0), 38)])
    # 11 water fills the moat
    make("s11", [(35.0, (27, -10, 3.4), (15.5, 0, -1.0), 35),
                 (36.6, (22, -12, 2.4), (15.5, 0, -0.5), 40),
                 (38.5, (17, -14, 2.0), (15.5, 0, -0.2), 45)])
    # 12 siege tower on the horizon
    make("s12", [(38.5, (0, -64, 11.5), (-2, -26, 6.5), 42),
                 (40.2, (2, -60, 11.0), (-3, -27, 7.0), 46),
                 (42.0, (4, -55, 10.0), (-4, -28, 8.0), 50)])
    # 13 raise the wall
    make("s13", [(42.0, (-40, -44, 5.0), (0, -12, 9.0), 28),
                 (44.0, (-36, -40, 14.0), (0, -12, 9.5), 28),
                 (46.0, (-30, -34, 26.0), (0, -12, 10.0), 30)])
    # 14 round the corners
    make("s14", [(46.0, (-28, -30, 9.5), (-12, -12, 10.0), 50),
                 (47.6, (-20, -26, 11.0), (-12, -12, 10.5), 55),
                 (49.5, (-8, -24, 12.0), (-12, -12, 10.5), 65)])
    # 15 ram arrives
    make("s15", [(49.5, (18, -32, 2.0), (0, -15, 3.0), 28),
                 (51.4, (12, -27, 2.4), (0, -15, 3.2), 30),
                 (53.0, (7, -23, 2.8), (0, -15, 3.4), 35)])
    # 16 gate breaks, from inside
    make("s16", [(53.0, (2.4, -5.8, 3.4), (0, -17, 4.0), 32),
                 (54.4, (2.6, -6.6, 3.5), (0, -17, 4.0), 35),
                 (56.5, (3.0, -7.6, 3.6), (0, -18, 4.0), 40)],
         shake=(53.3, 55.2, .11, 2))
    # 17 iron portcullis + drawbridge
    make("s17", [(56.5, (0, -25, 2.2), (0, -12, 4.5), 35),
                 (58.0, (2, -22, 2.6), (0, -12, 4.8), 38),
                 (60.0, (4, -20, 3.0), (0, -12, 5.0), 42)])
    # 18 blockade
    make("s18", [(60.0, (54, -58, 26), (0, -24, 3.0), 35),
                 (61.8, (46, -50, 22), (0, -24, 3.0), 38),
                 (63.5, (38, -44, 19), (0, -24, 3.5), 42)])
    # 19 months pass, dolly along the parapet
    make("s19", [(63.5, (-22, -25, 11.4), (-12, -12, 9.4), 50),
                 (65.5, (0, -25, 11.0), (0, -12, 9.4), 50),
                 (67.5, (22, -25, 10.8), (12, -12, 9.2), 50)])
    # 20 well
    make("s20", [(67.5, (-14, -2, 3.2), (-5, 3, 0.9), 40),
                 (69.4, (-11.5, 0.2, 2.8), (-5, 3, 0.4), 44),
                 (71.5, (-9.0, 2.0, 2.2), (-5, 3, 0.0), 48)])
    # 21 granary
    make("s21", [(71.5, (7, -6, 8.0), (7, 6.5, 2.0), 32),
                 (73.2, (7, -2, 6.5), (7, 7, 1.8), 34),
                 (75.0, (7, 1.5, 5.0), (7, 7, 1.4), 36)])
    # 22 catapult
    make("s22", [(75.0, (-38, -52, 2.4), (-18, -38, 5.0), 24),
                 (76.2, (-36, -50, 2.8), (-18, -38, 6.0), 26),
                 (78.5, (-33, -47, 3.2), (-17, -37, 8.5), 28)])
    # 23 impact
    make("s23", [(78.5, (-28, -32, 4.5), (-5, -12, 6.0), 28),
                 (79.7, (-22, -27, 5.0), (-4, -12, 6.0), 30),
                 (82.0, (-17, -23, 5.5), (-3, -12, 5.2), 35)],
         shake=(79.1, 80.3, .13, 2))
    # 24 second wall
    make("s24", [(82.0, (-66, -66, 38), (0, 0, 5.0), 28),
                 (84.0, (-58, -58, 46), (0, 0, 5.0), 30),
                 (86.0, (-50, -52, 52), (0, 0, 6.0), 35)])
    # 25 final golden-hour orbit
    make("s25", [(86.0, (76, -86, 42), (0, 0, 5.0), 30),
                 (88.0, (64, -72, 36), (0, 0, 5.0), 30),
                 (90.0, (52, -60, 30), (0, 0, 5.0), 30)])
    # 26 builder hero
    make("s26", [(90.0, (-3.4, -3.6, 17.0), (0, 9.3, 16.9), 88),
                 (92.0, (-3.1, -2.8, 17.1), (0, 9.3, 16.9), 92),
                 (93.5, (-2.8, -2.0, 17.2), (0, 9.3, 16.95), 97)])
    # 27 the question
    make("s27", [(93.5, (0, -100, 38), (0, 0, 7.0), 34),
                 (95.0, (0, -91, 35), (0, 0, 7.0), 33),
                 (96.5, (0, -84, 32), (0, 0, 7.0), 32)])
    # 28 loop / ember on the charred beam
    make("s28", [(96.5, (9.0, -13.0, 2.3), (6.2, -10.4, 2.0), 65),
                 (98.0, (8.0, -12.4, 2.2), (6.2, -10.4, 2.1), 75),
                 (99.0, (7.0, -11.8, 2.1), (6.2, -10.4, 2.2), 85)])

    for shot in config.SHOTS:
        _mark(scene, shot, cams[shot["id"]])
    scene.camera = cams["s01"]
    return cams


def animate_environment(world):
    sky = world["sky"]
    bg = world["bg"]
    sun = world["lights"]["sun"]
    # key lighting states at the cuts.  Values are (time, elevation, azimuth, energy, colour, bg)
    states = [
        (0.0, 14, 25, 2.6, (1.0, .72, .48), .26),
        (7.5, 28, 40, 2.8, (1.0, .84, .66), .28),
        (10.5, -4, 60, .14, (.55, .65, 1.0), .10),
        (14.0, 34, -15, 2.7, (1.0, .86, .70), .26),
        (31.5, 62, 30, 3.1, (1.0, .96, .88), .28),
        (38.5, 48, 25, 2.8, (1.0, .86, .66), .27),
        (49.5, 30, 35, 2.5, (1.0, .74, .48), .26),
        (53.0, 18, 35, 2.0, (1.0, .66, .42), .24),
        (56.5, 6, 35, 1.3, (1.0, .46, .26), .20),
        (60.0, -2, 140, .22, (.45, .58, 1.0), .10),
        (67.5, -5, 160, .12, (.35, .48, 1.0), .09),
        (71.5, 8, 15, 1.1, (1.0, .68, .44), .22),
        (75.0, 22, -30, 2.4, (1.0, .82, .62), .24),
        (79.5, 38, -25, 2.9, (1.0, .90, .74), .28),
        (82.0, 46, -20, 3.2, (1.0, .96, .86), .30),
        (86.0, 14, 45, 3.3, (1.0, .72, .42), .28),
        (90.0, 9, 50, 2.6, (1.0, .58, .32), .24),
        (96.5, 2, 55, .50, (.85, .55, .42), .14),
    ]
    for t, elev, az, energy, color, strength in states:
        f = F(t)
        sky.sun_elevation = D(elev)
        sky.sun_rotation = D(az)
        sky.keyframe_insert("sun_elevation", frame=f)
        sky.keyframe_insert("sun_rotation", frame=f)
        sun.data.energy = energy
        sun.data.color = color
        sun.data.keyframe_insert("energy", frame=f)
        sun.data.keyframe_insert("color", frame=f)
        sun.rotation_euler = (D(90 - elev), 0, D(az))
        sun.keyframe_insert("rotation_euler", frame=f)
        bg.inputs["Strength"].default_value = strength
        bg.inputs["Strength"].keyframe_insert("default_value", frame=f)

    # fire lights pulse down in daylight, up at night
    for i, name in enumerate([f"fire_light_{k}" for k in range(5)]):
        ob = bpy.data.objects.get(name)
        if not ob:
            continue
        base = 250 if i < 3 else 90
        for t, mult in [(0, .25), (7.5, .3), (10.5, 3.0), (14, .12), (31.5, .05),
                        (60, 1.2), (75, .15), (90, .04), (99, .08)]:
            ob.data.energy = base * mult
            ob.data.keyframe_insert("energy", frame=F(t))
    for i in range(3):
        ob = bpy.data.objects.get(f"camp_light_{i}")
        if not ob:
            continue
        for t, e in [(0, 0), (7.5, 120), (60, 260), (75, 90), (82, 0)]:
            ob.data.energy = e
            ob.data.keyframe_insert("energy", frame=F(t))
    torch = world["lights"].get("gate_torch")
    if torch:
        for t, e in [(0, 0), (52.7, 0), (53.0, 190), (56.5, 170), (60.0, 80), (62.0, 0)]:
            torch.data.energy = e
            torch.data.keyframe_insert("energy", frame=F(t))


def camera_for_frame(cams):
    import config
    s = config.shot_at_global_frame(bpy.context.scene.frame_current - 1)
    return cams[s["id"]]
