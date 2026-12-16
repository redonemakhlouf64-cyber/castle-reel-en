"""Single source of truth for timing, English narration, captions and render presets.

Pure Python (no bpy) so it can be imported by tests, the narration/audio
generators, caption maker and the finalizer on any host.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FPS = 30
WIDTH = 1080
HEIGHT = 1920
DURATION_S = 99.0
TOTAL_FRAMES = 2970  # 99.0 s * 30 fps

# ---------------------------------------------------------------------------
# Cinematic shot list.  The reference is one continuous game-camera capture;
# this reconstruction deliberately covers the same beats with motivated film
# language: aerial reveal, low-angle hero shots, tracking, macro inserts,
# slow-motion impacts, inside-the-gate angles, cranes and final orbit.
# ---------------------------------------------------------------------------
SHOT_DEFS = [
    # id, slug, start, end, description
    ("s01", "aerial_dawn",        0.000,  4.000, "Aerial dawn reveal: lone house and wooden fence on a desert mesa; drone orbit, sun rising."),
    ("s02", "palisade_track",     4.000,  7.500, "Low tracking shot along the wooden palisade; villagers and the builder at work."),
    ("s03", "fire_arrows",        7.500, 10.500, "Raiders on the ridge loose fire arrows; slow-motion streaks across frame."),
    ("s04", "palisade_burning",  10.500, 14.000, "Night. The palisade burns; embers, smoke, silhouetted defenders."),
    ("s05", "stone_rise",        14.000, 17.500, "Time-lapse: the stone wall rises block by block; crane up from the base."),
    ("s06", "ladders",           17.500, 21.000, "Raiders carry long ladders, plant them and climb; low-angle wall shot."),
    ("s07", "stone_teeth",       21.000, 24.500, "Crenellations: defender hides, rises, throws, drops; tight close-ups."),
    ("s08", "sapping",           24.500, 28.000, "Enemy abandons the ladders and digs under the wall; claustrophobic tunnel."),
    ("s09", "wall_collapse",     28.000, 31.500, "The undermined wall collapses in a wave of dust; camera shake."),
    ("s10", "moat_dig",          31.500, 35.000, "Overhead: workers cut a deep moat ring around the castle."),
    ("s11", "moat_fill",         35.000, 38.500, "Water floods the moat; low reflection shots; raiders hesitate."),
    ("s12", "siege_horizon",     38.500, 42.000, "Telephoto horizon shot: a wooden siege tower rolls out of the heat haze."),
    ("s13", "raise_wall",        42.000, 46.000, "The wall is raised higher; cranes and scaffolding; dust and shouted orders."),
    ("s14", "round_towers",      46.000, 49.500, "Masons finish round corner towers; slow orbit, chisel inserts."),
    ("s15", "ram_arrives",       49.500, 53.000, "Battering ram on wheels reaches the gate; drums; low angle."),
    ("s16", "gate_breaks",       53.000, 56.500, "Slow-motion impacts; the gate splinters; inside-the-gate camera."),
    ("s17", "portcullis",        56.500, 60.000, "Iron portcullis drops; drawbridge rises on chains; sparks and dust."),
    ("s18", "blockade",          60.000, 63.500, "Wide enemy camp: tents, fires, no attack; the waiting begins."),
    ("s19", "months_pass",       63.500, 67.500, "Time passes: guards on the wall, empty bowls, changing light."),
    ("s20", "well",              67.500, 71.500, "Inside the courtyard: a well is dug; water glints at the bottom."),
    ("s21", "granary",           71.500, 75.000, "Granary fills with wheat; overhead symmetry; hope returns."),
    ("s22", "catapult",          75.000, 78.500, "Catapult arm releases; a boulder bigger than a cart arcs toward the castle."),
    ("s23", "impact",            78.500, 82.000, "Impact: stone explodes, wall cracks, dust wave; camera shake."),
    ("s24", "second_wall",       82.000, 86.000, "A second, larger wall rises around the first; epic crane reveal."),
    ("s25", "final_reveal",      86.000, 90.000, "Golden-hour orbit of the completed castle, farms, market and banners."),
    ("s26", "builder_hero",      90.000, 93.500, "The builder on the highest tower, cloak in the wind, looks to the horizon."),
    ("s27", "question",          93.500, 96.500, "Castle wide; title card: WHAT'S YOUR PLAN? Slow push-in."),
    ("s28", "loop",              96.500, 99.000, "Match cut back to the wooden wall detail; an ember; loop to the opening."),
]

# English adaptation.  The reference's Darija narration is preserved in
# meaning and order: wooden wall -> fire arrows -> stone wall -> ladders ->
# crenellations -> undermining -> moat -> siege tower -> higher wall + round
# towers -> battering ram -> portcullis + drawbridge -> blockade -> well +
# granary -> catapult -> second wall -> the question to the audience.
LINES = [
    {"id": 1,  "start": 0.20,  "end": 3.80,  "text": "If you built a wooden wall around your house, on top of a mountain...",
     "caption": "If you built a wooden wall\naround your house..."},
    {"id": 2,  "start": 4.10,  "end": 7.20,  "text": "Congratulations. You just built your first castle.",
     "caption": "Congratulations.\nYou just built your first castle."},
    {"id": 3,  "start": 7.60,  "end": 10.20, "text": "It looks like a sheep pen. But it's a castle.",
     "caption": "It looks like a sheep pen.\nBut it's a castle."},
    {"id": 4,  "start": 10.60, "end": 13.80, "text": "The enemy didn't like it. Fire arrows. In minutes, your wall is charcoal.",
     "caption": "The enemy didn't like it.\nFire arrows. In minutes, charcoal."},
    {"id": 5,  "start": 14.10, "end": 17.20, "text": "So you swear off wood. You rebuild in stone.",
     "caption": "So you swear off wood.\nYou rebuild in stone."},
    {"id": 6,  "start": 17.60, "end": 20.70, "text": "The enemy gets smart. Long ladders, straight up the wall.",
     "caption": "The enemy gets smart.\nLong ladders, straight up the wall."},
    {"id": 7,  "start": 21.10, "end": 24.30, "text": "So you carve stone teeth along the top. Hide. Rise. Throw. Drop.",
     "caption": "Stone teeth along the top.\nHide. Rise. Throw. Drop."},
    {"id": 8,  "start": 24.70, "end": 27.80, "text": "But then they do something you didn't expect. They dig.",
     "caption": "But then they do something\nyou didn't expect. They dig."},
    {"id": 9,  "start": 28.10, "end": 31.20, "text": "Under the wall. Until it falls.",
     "caption": "Under the wall.\nUntil it falls."},
    {"id": 10, "start": 31.60, "end": 34.80, "text": "So you cut a deep moat, and fill it with water.",
     "caption": "So you cut a deep moat,\nand fill it with water."},
    {"id": 11, "start": 35.10, "end": 38.20, "text": "Let them dig now.",
     "caption": "Let them dig now."},
    {"id": 12, "start": 38.60, "end": 41.80, "text": "Then you see it coming from the horizon...",
     "caption": "Then you see it coming\nfrom the horizon..."},
    {"id": 13, "start": 42.10, "end": 45.70, "text": "A wooden siege tower. On wheels. Taller than your wall.",
     "caption": "A wooden siege tower.\nTaller than your wall."},
    {"id": 14, "start": 46.10, "end": 49.20, "text": "So you raise the wall, and round the corners into towers.",
     "caption": "Raise the wall.\nRound the corners into towers."},
    {"id": 15, "start": 49.60, "end": 52.80, "text": "Because a sharp corner is the first thing to break.",
     "caption": "A sharp corner is\nthe first thing to break."},
    {"id": 16, "start": 53.10, "end": 56.20, "text": "Then they bring a tree trunk. A battering ram. Boom. Boom.",
     "caption": "A tree trunk. A battering ram.\nBoom. Boom."},
    {"id": 17, "start": 56.60, "end": 59.70, "text": "Until the gate gives way.",
     "caption": "Until the gate gives way."},
    {"id": 18, "start": 60.10, "end": 63.20, "text": "So you drop an iron portcullis, and raise a drawbridge on chains.",
     "caption": "An iron portcullis.\nA drawbridge on chains."},
    {"id": 19, "start": 63.60, "end": 67.20, "text": "The enemy changes the game. No attack. Just a blockade.",
     "caption": "No attack. Just a blockade."},
    {"id": 20, "start": 67.60, "end": 71.20, "text": "Months pass. Food and water run low. So you dig a well inside the walls...",
     "caption": "Months pass. Food and water run low.\nSo you dig a well..."},
    {"id": 21, "start": 71.60, "end": 74.80, "text": "...and build granaries with enough wheat for a year.",
     "caption": "...and granaries with\nenough wheat for a year."},
    {"id": 22, "start": 75.10, "end": 78.20, "text": "Wait as long as you like.",
     "caption": "Wait as long as you like."},
    {"id": 23, "start": 78.60, "end": 81.80, "text": "His last card: a catapult, throwing rocks bigger than a car.",
     "caption": "His last card: a catapult.\nRocks bigger than a car."},
    {"id": 24, "start": 82.10, "end": 85.80, "text": "So you build a second wall, around the first.",
     "caption": "So you build a second wall,\naround the first."},
    {"id": 25, "start": 86.10, "end": 89.50, "text": "If one falls, the other still stands.",
     "caption": "If one falls,\nthe other still stands."},
    {"id": 26, "start": 90.10, "end": 93.20, "text": "Congratulations. Now you have a castle that cannot be broken.",
     "caption": "A castle that\ncannot be broken."},
    {"id": 27, "start": 93.60, "end": 96.30, "text": "But if you were the enemy... what's your plan?",
     "caption": "If you were the enemy...\nwhat's your plan?"},
    {"id": 28, "start": 96.60, "end": 97.80, "text": "Tell me in the comments.",
     "caption": "Tell me in the comments."},
    {"id": 29, "start": 97.90, "end": 99.00, "text": "And don't forget... wood burns.",
     "caption": "And don't forget...\nwood burns."},
]

SHOTS = []
for _i, (_id, _slug, _t0, _t1, _desc) in enumerate(SHOT_DEFS):
    _f0, _f1 = int(round(_t0 * FPS)), int(round(_t1 * FPS))
    SHOTS.append({
        "index": _i + 1, "id": _id, "slug": _slug,
        "start_s": _t0, "end_s": _t1,
        "start_frame": _f0, "end_frame": _f1,
        "frames": _f1 - _f0, "description": _desc,
    })
assert SHOTS[0]["start_frame"] == 0
assert SHOTS[-1]["end_frame"] == TOTAL_FRAMES
for _a, _b in zip(SHOTS, SHOTS[1:]):
    assert _a["end_frame"] == _b["start_frame"], (_a["id"], _b["id"])

SHOT_BY_ID = {s["id"]: s for s in SHOTS}
SHOT_BY_SLUG = {s["slug"]: s for s in SHOTS}


def shot_at_global_frame(global_frame: int) -> dict:
    for s in SHOTS:
        if s["start_frame"] <= global_frame < s["end_frame"]:
            return s
    raise IndexError(global_frame)


def render_plan(preset: str = "final") -> dict:
    presets = {
        "preview": {"width": 540, "height": 960, "samples": 6},
        "standard": {"width": 1080, "height": 1920, "samples": 16},
        "final": {"width": 1080, "height": 1920, "samples": 32},
        "4k": {"width": 2160, "height": 3840, "samples": 24},
    }
    p = presets[preset]
    return {
        "width": p["width"], "height": p["height"], "samples": p["samples"],
        "fps": FPS, "frame_count": TOTAL_FRAMES, "duration_seconds": DURATION_S,
        "preset": preset, "shots": SHOTS, "lines": LINES,
    }


def save_json(path, data) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
