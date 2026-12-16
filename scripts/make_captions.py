#!/usr/bin/env python3
"""Generate burned-in English ASS captions + SRT + the WHAT'S YOUR PLAN title card."""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import config

OUT = ROOT / "captions"
OUT.mkdir(exist_ok=True)
W, H, FPS = config.WIDTH, config.HEIGHT, config.FPS

GOLD = r"{\c&H3FD0FF&}"
WHITE = r"{\c&HFFFFFF&}"
HILITE = [
    "Fire arrows", "stone", "Long ladders", "stone teeth", "dig", "deep moat",
    "water", "wooden siege tower", "raise the wall", "towers", "battering ram",
    "iron portcullis", "drawbridge", "chains", "blockade", "well", "granaries",
    "wheat", "catapult", "second wall", "cannot be broken", "what's your plan",
    "wood burns", "first castle", "sheep pen", "Hide. Rise. Throw. Drop.",
]


def hl(text: str) -> str:
    # highlight first occurrence of each keyword (longest first) without nesting tags
    parts = [(m.start(), m.end(), m.group(0)) for m in []]
    taken = []
    low = text.lower()
    for kw in sorted(HILITE, key=len, reverse=True):
        i = low.find(kw.lower())
        if i < 0:
            continue
        if any(not (i + len(kw) <= a or i >= b) for a, b, _ in taken):
            continue
        taken.append((i, i + len(kw), kw))
    for a, b, kw in sorted(taken, reverse=True):
        text = text[:a] + GOLD + text[a:b] + WHITE + text[b:]
    return text


def ts_ass(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ts_srt(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600); m = int((t % 3600) // 60); s = int(t % 60); ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        s += 1; ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


HEADER = f"""[Script Info]
Title: The Castle — English
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,DejaVu Sans,64,&H00FFFFFF,&H0000D0FF,&H00101010,&H80000000,1,0,0,0,100,100,2,0,1,5,2.5,2,72,72,300,1
Style: CaptionSmall,DejaVu Sans,54,&H00FFFFFF,&H0000D0FF,&H00101010,&H80000000,1,0,0,0,100,100,1,0,1,4.5,2,2,72,72,290,1
Style: Title,DejaVu Serif,116,&H00FFFFFF,&H003FD0FF,&H00080808,&H99000000,1,0,0,0,100,100,3,0,1,7,4,5,60,60,60,1
Style: Kicker,DejaVu Sans,34,&H003FD0FF,&H003FD0FF,&H00080808,&H80000000,1,0,0,0,100,100,8,0,1,3,2,5,60,60,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

events = []
for ln in config.LINES:
    if ln["id"] in (27, 29):
        continue  # 27 is replaced by the full-screen question; 29 by the end tag
    cap = ln["caption"].replace("\n", r"\N")
    body = r"{\fad(160,200)}" + hl(cap)
    style = "Caption" if max(len(x) for x in ln["caption"].split("\n")) <= 34 else "CaptionSmall"
    events.append(f"Dialogue: 0,{ts_ass(ln['start'])},{ts_ass(ln['end'])},{style},,0,0,0,,{body}")

# opening kicker
events.append(
    "Dialogue: 1,0:00:00.45,0:00:03.55,Kicker,,0,0,0,,"
    r"{\an8\pos(540,250)\fad(450,500)\fsp6}HOW TO BUILD A CASTLE")
# title card for the question beat
events.append(
    "Dialogue: 2,0:00:93.95,0:00:96.55,Title,,0,0,0,,"
    r"{\an5\pos(540,760)\fad(380,300)\fscx112\fscy112\t(0,700,\fscx100\fscy100)}WHAT'S\NYOUR PLAN?")
events.append(
    "Dialogue: 2,0:00:94.25,0:00:96.55,Kicker,,0,0,0,,"
    r"{\an5\pos(540,975)\fad(500,300)\fsp4}IF YOU WERE THE ENEMY")
# end tag
events.append(
    "Dialogue: 1,0:00:97.84,0:00:98.98,CaptionSmall,,0,0,0,,"
    r"{\an5\pos(540,1620)\fad(250,250)\fsp2}AND DON'T FORGET... {\c&H3FD0FF&}WOOD BURNS.")
# thin gold rule under title
events.append(
    "Dialogue: 1,0:00:94.15,0:00:96.45,Kicker,,0,0,0,,"
    r"{\an5\pos(540,930)\fad(500,300)\p1}m 0 0 l 150 0 150 4 0 4{\p0}")

(OUT / "en.ass").write_text(HEADER + "\n".join(events) + "\n", encoding="utf-8")

# SRT (captions only, for accessibility / upload)
srt = []
for i, ln in enumerate(config.LINES, 1):
    srt.append(f"{i}\n{ts_srt(ln['start'])} --> {ts_srt(ln['end'])}\n{ln['caption']}\n")
(OUT / "en.srt").write_text("\n".join(srt), encoding="utf-8")
(OUT / "title_card.txt").write_text("WHAT'S YOUR PLAN?\nIF YOU WERE THE ENEMY\n", encoding="utf-8")
print(f"[captions] {len(events)} ASS events, {len(config.LINES)} SRT cues -> {OUT}")
