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
    cams = {}
    C = cams

    # s01 aerial dawn -------------------------------------------------------
    c = camera("cam_s01", (42, -44, 36), (0, 0, 4), 40)
    key_camera(c, F(0.0), (42, -44, 36), (0, 0, 4), 40)
    key_camera(c, F(2.0), (34, -38, 29), (0, 0, 3.5), 38)
    key_camera(c, F(4.0), (28, -33, 24), (0, 0, 3.0), 36)
    C["s01"] = c

    # s02 palisade track ----------------------------------------------------
    c = camera("cam_s02", (-10, -18, 2.2), (0, -8.5, 2.5), 38)
    key_camera(c, F(4.0), (-10, -18, 2.2), (0, -8.5, 2.5), 38)
    key_camera(c, F(7.5), (9, -16, 2.6), (0, -8.5, 2.8), 42)
    C["s02"] = c

    # s03 fire arrows -------------------------------------------------------
    c = camera("cam_s03", (-16, -30, 1.4), (0, -9, 2.6), 55)
    key_camera(c, F(7.5), (-16, -30, 1.4), (0, -9, 2.6), 55)
    key_camera(c, F(10.5), (-10, -25, 2.0), (0, -9, 2.8), 60)
    C["s03"] = c

    # s04 burning palisade --------------------------------------------------
    c = camera("cam_s04", (5.5, -14, 4.0), (0, -8, 2.8), 65)
    key_camera(c, F(10.5), (5.5, -14, 4.0), (0, -8, 2.8), 65)
    key_camera(c, F(14.0), (3.0, -11.0, 3.4), (0, -8, 3.0), 72)
    C["s04"] = c

    # s05 stone wall rises --------------------------------------------------
    c = camera("cam_s05", (-20, -23, 1.0), (-10, -12, 5.0), 35)
    key_camera(c, F(14.0), (-20, -23, 1.0), (-10, -12, 5.0), 35)
    key_camera(c, F(15.8), (-17, -22, 5.0), (-8, -12, 7.0), 35)
    key_camera(c, F(17.5), (-14, -21, 10.0), (-4, -12, 8.0), 35)
    C["s05"] = c

    # s06 ladders -----------------------------------------------------------
    c = camera("cam_s06", (-10, -24, 1.4), (-2, -12, 6.0), 35)
    key_camera(c, F(17.5), (-10, -24, 1.4), (-2, -12, 6.0), 35)
    key_camera(c, F(19.2), (-6, -22, 2.6), (0, -12, 7.0), 38)
    key_camera(c, F(21.0), (-2, -20, 4.4), (0, -12, 7.4), 40)
    C["s06"] = c

    # s07 stone teeth / close combat ---------------------------------------
    c = camera("cam_s07", (5, -17, 9.0), (0, -12, 9.2), 85)
    key_camera(c, F(21.0), (5, -17, 9.0), (0, -12, 9.2), 85)
    key_camera(c, F(22.6), (2.2, -16.0, 9.4), (0, -12, 9.4), 95)
    key_camera(c, F(24.5), (-2.0, -16.0, 9.2), (0, -12, 9.6), 90)
    C["s07"] = c

    # s08 sapping -----------------------------------------------------------
    c = camera("cam_s08", (-8.5, -18.0, .8), (-4.0, -12.0, 1.4), 50)
    key_camera(c, F(24.5), (-8.5, -18.0, .8), (-4.0, -12.0, 1.4), 50)
    key_camera(c, F(26.4), (-6.5, -16.8, .7), (-3.0, -12.0, 1.0), 55)
    key_camera(c, F(28.0), (-5.2, -15.8, .6), (-2.4, -12.0, .9), 65)
    C["s08"] = c

    # s09 wall collapse -----------------------------------------------------
    c = camera("cam_s09", (-21, -25, 2.4), (-5, -12, 4.0), 35)
    key_camera(c, F(28.0), (-21, -25, 2.4), (-5, -12, 4.0), 35)
    key_camera(c, F(29.6), (-17, -22, 3.2), (-5, -12, 4.5), 38)
    key_camera(c, F(31.5), (-13, -20, 4.0), (-5, -12, 4.5), 42)
    _bezier(c)
    _sha(c, 29.4, 30.4, .13, 2)
    C["s09"] = c

    # s10 moat overhead -----------------------------------------------------
    c = camera("cam_s10", (26, -26, 30), (0, 0, 0), 35)
    key_camera(c, F(31.5), (26, -26, 30), (0, 0, 0), 35)
    key_camera(c, F(33.2), (20, -22, 27), (0, 0, 0), 35)
    key_camera(c, F(35.0), (13, -17, 24), (0, 0, 0), 38)
    C["s10"] = c

    # s11 moat fills --------------------------------------------------------
    c = camera("cam_s11", (9, -21, 1.4), (0, -14, -.4), 40)
    key_camera(c, F(35.0), (9, -21, 1.4), (0, -14, -.4), 40)
    key_camera(c, F(36.6), (12, -19, 2.0), (0, -14, -.2), 45)
    key_camera(c, F(38.5), (6, -18, 1.2), (0, -14, -.1), 50)
    C["s11"] = c

    # s12 horizon / siege tower --------------------------------------------
    c = camera("cam_s12", (0, -31, 4.2), (0, -56, 1.0), 85)
    key_camera(c, F(38.5), (0, -31, 4.2), (0, -56, 1.0), 85)
    key_camera(c, F(40.2), (0, -30, 4.0), (0, -54, 2.0), 95)
    key_camera(c, F(42.0), (0, -29, 3.8), (0, -50, 3.0), 105)
    C["s12"] = c

    # s13 raise the wall ----------------------------------------------------
    c = camera("cam_s13", (-27, -31, 4.0), (0, -12, 8.0), 35)
    key_camera(c, F(42.0), (-27, -31, 4.0), (0, -12, 8.0), 35)
    key_camera(c, F(44.0), (-24, -30, 12.0), (0, -12, 9.0), 35)
    key_camera(c, F(46.0), (-20, -28, 20.0), (0, -12, 10.0), 38)
    C["s13"] = c

    # s14 round towers ------------------------------------------------------
    c = camera("cam_s14", (-25, -27, 7.5), (-12, -12, 10.0), 50)
    key_camera(c, F(46.0), (-25, -27, 7.5), (-12, -12, 10.0), 50)
    key_camera(c, F(47.6), (-22, -20, 10.0), (-12, -12, 10.5), 55)
    key_camera(c, F(49.5), (-14, -18, 9.0), (-12, -12, 10.5), 60)
    C["s14"] = c

    # s15 ram arrives -------------------------------------------------------
    c = camera("cam_s15", (10, -23, 1.3), (0, -15, 2.5), 35)
    key_camera(c, F(49.5), (10, -23, 1.3), (0, -15, 2.5), 35)
    key_camera(c, F(51.4), (7, -21, 1.8), (0, -15, 2.8), 38)
    key_camera(c, F(53.0), (3.5, -19, 2.4), (0, -15, 3.2), 42)
    C["s15"] = c

    # s16 gate breaks -------------------------------------------------------
    c = camera("cam_s16", (0, -9.2, 4.2), (0, -16, 4.0), 35)
    key_camera(c, F(53.0), (0, -9.2, 4.2), (0, -16, 4.0), 35)
    key_camera(c, F(54.4), (0, -9.8, 4.0), (0, -16, 4.0), 38)
    key_camera(c, F(56.5), (0, -10.8, 3.6), (0, -16, 3.8), 45)
    _bezier(c)
    _sha(c, 53.4, 55.2, .10, 2)
    C["s16"] = c

    # s17 portcullis / drawbridge ------------------------------------------
    c = camera("cam_s17", (0, -19, 2.4), (0, -12, 4.4), 35)
    key_camera(c, F(56.5), (0, -19, 2.4), (0, -12, 4.4), 35)
    key_camera(c, F(58.0), (1.5, -17.5, 2.8), (0, -12, 4.8), 38)
    key_camera(c, F(60.0), (2.8, -16.0, 3.2), (0, -12, 5.0), 42)
    C["s17"] = c

    # s18 blockade ----------------------------------------------------------
    c = camera("cam_s18", (36, -44, 20), (0, -24, 1), 35)
    key_camera(c, F(60.0), (36, -44, 20), (0, -24, 1.0), 35)
    key_camera(c, F(61.8), (32, -40, 18), (0, -24, 1.0), 38)
    key_camera(c, F(63.5), (28, -36, 16), (0, -24, 1.5), 42)
    C["s18"] = c

    # s19 months pass -------------------------------------------------------
    c = camera("cam_s19", (-8, -18, 10.2), (-12, -12, 9.4), 50)
    key_camera(c, F(63.5), (-8, -18, 10.2), (-12, -12, 9.4), 50)
    key_camera(c, F(65.5), (2, -18, 10.0), (-4, -12, 9.4), 50)
    key_camera(c, F(67.5), (12, -18, 9.8), (8, -12, 9.2), 50)
    C["s19"] = c

    # s20 well --------------------------------------------------------------
    c = camera("cam_s20", (-8.5, .5, 2.8), (-5, 3, 0.2), 50)
    key_camera(c, F(67.5), (-8.5, .5, 2.8), (-5, 3, 0.2), 50)
    key_camera(c, F(69.4), (-7.0, 1.6, 2.2), (-5, 3, -.1), 55)
    key_camera(c, F(71.5), (-6.0, 2.4, 1.5), (-5, 3, -.4), 60)
    C["s20"] = c

    # s21 granary -----------------------------------------------------------
    c = camera("cam_s21", (7, .5, 8.5), (7, 7, 2.0), 50)
    key_camera(c, F(71.5), (7, .5, 8.5), (7, 7, 2.0), 50)
    key_camera(c, F(73.2), (7, 2.0, 6.0), (7, 7, 1.6), 55)
    key_camera(c, F(75.0), (7, 3.5, 4.2), (7, 7, 1.2), 60)
    C["s21"] = c

    # s22 catapult ----------------------------------------------------------
    c = camera("cam_s22", (-25, -33, 1.4), (-19, -40, 3.0), 50)
    key_camera(c, F(75.0), (-25, -33, 1.4), (-19, -40, 3.0), 50)
    key_camera(c, F(76.2), (-24, -34, 1.6), (-19, -39, 4.0), 55)
    key_camera(c, F(78.5), (-23, -34, 2.0), (-19, -37, 6.0), 60)
    C["s22"] = c

    # s23 impact ------------------------------------------------------------
    c = camera("cam_s23", (-17, -23, 4.2), (-5, -12, 6.0), 35)
    key_camera(c, F(78.5), (-17, -23, 4.2), (-5, -12, 6.0), 35)
    key_camera(c, F(79.7), (-14, -20, 4.8), (-4, -12, 6.0), 38)
    key_camera(c, F(82.0), (-10, -18, 5.0), (-3, -12, 5.2), 45)
    _bezier(c)
    _sha(c, 79.1, 80.2, .12, 2)
    C["s23"] = c

    # s24 second wall -------------------------------------------------------
    c = camera("cam_s24", (-42, -44, 26), (0, 0, 4), 35)
    key_camera(c, F(82.0), (-42, -44, 26), (0, 0, 4), 35)
    key_camera(c, F(84.0), (-40, -42, 32), (0, 0, 4), 38)
    key_camera(c, F(86.0), (-34, -36, 38), (0, 0, 5), 42)
    C["s24"] = c

    # s25 final reveal ------------------------------------------------------
    c = camera("cam_s25", (44, -46, 30), (0, 0, 4), 35)
    key_camera(c, F(86.0), (44, -46, 30), (0, 0, 4), 35)
    key_camera(c, F(88.0), (36, -39, 26), (0, 0, 4), 38)
    key_camera(c, F(90.0), (27, -32, 21), (0, 0, 4), 45)
    C["s25"] = c

    # s26 builder hero ------------------------------------------------------
    c = camera("cam_s26", (0, -20, 14.5), (0, 9.5, 17.0), 85)
    key_camera(c, F(90.0), (0, -20, 14.5), (0, 9.5, 17.0), 85)
    key_camera(c, F(92.0), (0, -18, 15.0), (0, 9.5, 17.0), 95)
    key_camera(c, F(93.5), (0, -16, 15.3), (0, 9.5, 17.2), 105)
    C["s26"] = c

    # s27 question ----------------------------------------------------------
    c = camera("cam_s27", (0, -52, 26), (0, 0, 5), 50)
    key_camera(c, F(93.5), (0, -52, 26), (0, 0, 5), 50)
    key_camera(c, F(95.0), (0, -46, 23), (0, 0, 5), 55)
    key_camera(c, F(96.5), (0, -41, 21), (0, 0, 5), 60)
    C["s27"] = c

    # s28 loop / ember ------------------------------------------------------
    c = camera("cam_s28", (5.5, -13.5, 1.4), (0, -8.5, 2.2), 65)
    key_camera(c, F(96.5), (5.5, -13.5, 1.4), (0, -8.5, 2.2), 65)
    key_camera(c, F(98.0), (3.5, -11.5, 1.6), (0, -8.5, 2.4), 75)
    key_camera(c, F(99.0), (2.0, -10.5, 1.8), (0, -8.5, 2.4), 85)
    C["s28"] = c

    # markers + scene camera at frame 1
    import config
    for shot in config.SHOTS:
        _mark(scene, shot, C[shot["id"]])
    scene.camera = C["s01"]
    return C


def animate_environment(world):
    sky = world["sky"]
    bg = world["bg"]
    sun = world["lights"]["sun"]
    # key lighting states at the cuts.  Values are (time, elevation, azimuth, energy, colour, bg)
    states = [
        (0.0, 14, 25, 4.2, (1.0, .72, .48), .30),
        (7.5, 28, 40, 4.8, (1.0, .84, .66), .32),
        (10.5, -4, 60, .18, (0.55, .65, 1.0), .12),
        (14.0, 34, 55, 4.7, (1.0, .86, .70), .32),
        (31.5, 68, 20, 5.5, (1.0, .96, .88), .34),
        (38.5, 48, 80, 5.0, (1.0, .86, .66), .32),
        (49.5, 30, 100, 4.4, (1.0, .74, .48), .30),
        (56.5, 6, 120, 2.2, (1.0, .46, .26), .22),
        (60.0, -2, 140, .25, (.45, .58, 1.0), .12),
        (67.5, -5, 160, .12, (.35, .48, 1.0), .10),
        (71.5, 8, 190, 1.8, (1.0, .68, .44), .22),
        (75.0, 22, 210, 3.8, (1.0, .82, .62), .28),
        (79.5, 40, 230, 4.6, (1.0, .90, .74), .32),
        (82.0, 58, 250, 5.2, (1.0, .96, .86), .34),
        (86.0, 16, 270, 4.0, (1.0, .68, .40), .28),
        (90.0, 8, 285, 2.6, (1.0, .54, .30), .22),
        (96.5, 2, 300, .7, (.85, .55, .42), .16),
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
        base = 40 if i < 3 else 30
        for t, mult in [(0, .4), (7.5, .6), (10.5, 3.0), (14, .3), (31.5, .2),
                        (60, 2.5), (75, .5), (90, .2), (99, .3)]:
            ob.data.energy = base * mult
            ob.data.keyframe_insert("energy", frame=F(t))
    for i in range(3):
        ob = bpy.data.objects.get(f"camp_light_{i}")
        if not ob:
            continue
        for t, e in [(0, 0), (7.5, 120), (60, 260), (75, 90), (82, 0)]:
            ob.data.energy = e
            ob.data.keyframe_insert("energy", frame=F(t))


def camera_for_frame(cams):
    import config
    s = config.shot_at_global_frame(bpy.context.scene.frame_current - 1)
    return cams[s["id"]]
