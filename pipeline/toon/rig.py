"""Cartoon character rig for the 'toon' comedy style (original designs, drawn with cairo).

Big heads, thick ink outlines, expressive faces and posable arms. Units: a standing
character is 820 units tall at s=1, feet at (x, floor). `facing` +1 looks screen-right.

Emotions: neutral happy laugh shocked angry sad smug deadpan confused nervous
Poses:    rest hips point explain shrug phone facepalm cheer think hold type
"""
from __future__ import annotations

import math

import cairo

from ..draw import hex_rgb

INK = "#17141C"
EMOTIONS = ("neutral", "happy", "laugh", "shocked", "angry", "sad", "smug", "deadpan", "confused", "nervous")

# hand target relative to the shoulder, in "outward" coordinates (+x = away from the body)
# for the gesture arm ("g", the one on the facing side) and the other arm ("o").
POSES = {
    "rest":     {"g": (22, 245), "o": (22, 245)},
    "hips":     {"g": (-20, 215), "o": (-20, 215)},
    "point":    {"g": (245, 30), "o": (22, 245)},
    "explain":  {"g": (150, 95), "o": (22, 245)},
    "shrug":    {"g": (135, 40), "o": (135, 40)},
    "phone":    {"g": (2, -112), "o": (22, 245)},
    "facepalm": {"g": (-92, -128), "o": (22, 245)},
    "cheer":    {"g": (70, -215), "o": (70, -215)},
    "think":    {"g": (-62, -78), "o": (-40, 150)},
    "hold":     {"g": (-50, 140), "o": (-50, 140)},
    "type":     {"g": (-10, 175), "o": (-10, 175)},
}
L1, L2 = 128.0, 122.0      # upper arm, forearm


def rgb(ctx, h, a=1.0):
    r, g, b = hex_rgb(h)
    ctx.set_source_rgba(r, g, b, a)


def fill_ink(ctx, colour, lw, a=1.0):
    rgb(ctx, colour, a)
    ctx.fill_preserve()
    rgb(ctx, INK, a)
    ctx.set_line_width(lw)
    ctx.stroke()


def ellipse(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def blend_pose(a: str, b: str, k: float) -> dict:
    pa, pb = POSES.get(a, POSES["rest"]), POSES.get(b, POSES["rest"])
    return {s: (pa[s][0] + (pb[s][0] - pa[s][0]) * k, pa[s][1] + (pb[s][1] - pa[s][1]) * k) for s in "go"}


def _elbow(sx, sy, hx, hy, out_sign):
    dx, dy = hx - sx, hy - sy
    d = max(1e-3, math.hypot(dx, dy))
    if d > L1 + L2 - 1:
        k = (L1 + L2 - 1) / d
        hx, hy, dx, dy, d = sx + dx * k, sy + dy * k, dx * k, dy * k, L1 + L2 - 1
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, L1 * L1 - a * a))
    mx, my = sx + dx * a / d, sy + dy * a / d
    px, py = -dy / d, dx / d
    e1 = (mx + px * h, my + py * h)
    e2 = (mx - px * h, my - py * h)
    ex, ey = e1 if (e1[0] - e2[0]) * out_sign >= 0 else e2
    return ex, ey, hx, hy


def _arm(ctx, look, sx, sy, target, out_sign, s, wobble=(0.0, 0.0)):
    hx = sx + out_sign * target[0] + wobble[0]
    hy = sy + target[1] + wobble[1]
    ex, ey, hx, hy = _elbow(sx, sy, hx, hy, out_sign)
    sleeve = look.get("sleeve", look["shirt"])
    for col, w in ((INK, 50 + 13), (sleeve, 50)):
        rgb(ctx, col)
        ctx.set_line_width(w)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(sx, sy)
        ctx.line_to(ex, ey)
        ctx.line_to(hx, hy)
        ctx.stroke()
    ctx.arc(hx, hy, 25, 0, 2 * math.pi)
    fill_ink(ctx, look.get("hand", look["skin"]), 6.5)
    return hx, hy


def draw(ctx, look: dict, x: float, floor: float, s: float, t: float = 0.0, *, talking: bool = False,
         mouth: float = 0.0, emotion: str = "neutral", pose: dict | None = None, facing: int = 1,
         look_x: float = 0.0, blink: bool = False, seated: bool = False, hop: float = 0.0,
         prop: str | None = None) -> dict:
    """Draw one character; returns anchor points (head centre, hand) in canvas units."""
    if look.get("kind") == "spreadsheet":
        return _sheet(ctx, look, x, floor, s, t, talking, mouth, emotion, pose, facing, blink, hop)
    pose = pose or POSES["rest"]
    breathe = 1 + 0.012 * math.sin(t * 2.1 + x * 0.01)
    bob = (7 * abs(math.sin(t * 7.5))) if talking else 0
    ctx.save()
    ctx.translate(x, floor - hop)
    ctx.scale(s, s)
    # squash & stretch on a hop
    if hop:
        k = min(1.0, hop / (60 * s))
        ctx.scale(1 - 0.06 * k, 1 + 0.08 * k)
    anchors = {}
    if not seated:
        _legs(ctx, look)
    ctx.save()
    ctx.translate(0, -250)
    ctx.scale(1, breathe)
    ctx.translate(0, 250)
    _torso(ctx, look)
    sh_y = -470
    other = -facing
    hands = {}
    wob = (0.0, 14 * math.sin(t * 6.3)) if talking else (0.0, 0.0)
    hands["o"] = _arm(ctx, look, other * 92, sh_y, pose["o"], other, s)
    ctx.restore()
    if look.get("hair_style") == "braid":
        _braid(ctx, look, facing, t)
    # head
    ctx.save()
    tilt = (0.035 * math.sin(t * 3.1)) if talking else 0.012 * math.sin(t * 0.9 + x)
    ctx.translate(0, -505 - bob)
    ctx.rotate(tilt)
    ctx.translate(0, 505)
    _head(ctx, look, emotion, mouth if talking else 0.0, look_x, blink, t)
    ctx.restore()
    anchors["head"] = (x, floor - hop - 640 * s)
    # gesture arm drawn over the head when it crosses in front (phone, facepalm, think)
    ctx.save()
    ctx.translate(0, -250)
    ctx.scale(1, breathe)
    ctx.translate(0, 250)
    hands["g"] = _arm(ctx, look, facing * 92, sh_y, pose["g"], facing, s, wob)
    if prop:
        _prop(ctx, prop, *hands["g"], facing)
    ctx.restore()
    ctx.restore()
    anchors["hand"] = (x + hands["g"][0] * s, floor - hop + hands["g"][1] * s)
    return anchors


def _legs(ctx, look):
    trouser = look.get("trouser", "#2B2F3A")
    for side in (-1, 1):
        for col, w in ((INK, 60 + 13), (trouser, 60)):
            rgb(ctx, col)
            ctx.set_line_width(w)
            ctx.set_line_cap(cairo.LINE_CAP_BUTT)
            ctx.move_to(side * 44, -270)
            ctx.line_to(side * 50, -40)
            ctx.stroke()
        rrect(ctx, side * 50 - 40 + side * 10, -58, 82, 50, 24)
        fill_ink(ctx, look.get("shoes", "#3A2A22"), 6.5)


def _torso(ctx, look):
    shirt = look["shirt"]
    kurta = look.get("kurta", False)
    bottom = -170 if kurta else -250
    ctx.move_to(-104, -470)
    ctx.curve_to(-118, -380, -112, -300, -100 - (18 if kurta else 0), bottom)
    ctx.line_to(100 + (18 if kurta else 0), bottom)
    ctx.curve_to(112, -300, 118, -380, 104, -470)
    ctx.curve_to(60, -500, -60, -500, -104, -470)
    ctx.close_path()
    fill_ink(ctx, shirt, 6.5)
    if look.get("waistcoat"):
        ctx.move_to(-96, -455)
        ctx.line_to(-28, -330)
        ctx.line_to(-12, bottom + 4)
        ctx.line_to(-96, bottom + 4)
        ctx.close_path()
        ctx.move_to(96, -455)
        ctx.line_to(28, -330)
        ctx.line_to(12, bottom + 4)
        ctx.line_to(96, bottom + 4)
        ctx.close_path()
        fill_ink(ctx, look["waistcoat"], 5)
    # collar
    ctx.move_to(-40, -492)
    ctx.line_to(0, -440)
    ctx.line_to(40, -492)
    rgb(ctx, INK)
    ctx.set_line_width(6)
    ctx.stroke()
    if look.get("tie"):
        ctx.move_to(-14, -452)
        ctx.line_to(14, -452)
        ctx.line_to(22, -300)
        ctx.line_to(0, -272)
        ctx.line_to(-22, -300)
        ctx.close_path()
        fill_ink(ctx, look["tie"], 5)
    if look.get("lanyard"):
        rgb(ctx, look["lanyard"])
        ctx.set_line_width(9)
        ctx.move_to(-46, -488)
        ctx.line_to(0, -360)
        ctx.line_to(46, -488)
        ctx.stroke()
        rrect(ctx, -30, -372, 60, 78, 8)
        fill_ink(ctx, "#FFFFFF", 5)
        rgb(ctx, look["lanyard"])
        ctx.rectangle(-22, -362, 44, 16)
        ctx.fill()
    if look.get("dupatta"):
        ctx.move_to(-100, -478)
        ctx.curve_to(-40, -420, 40, -420, 104, -476)
        ctx.line_to(112, -360)
        ctx.curve_to(60, -330, 20, -380, -100, -440)
        ctx.close_path()
        fill_ink(ctx, look["dupatta"], 5)
    if not kurta:   # belt line
        rgb(ctx, INK)
        ctx.set_line_width(6)
        ctx.move_to(-100, -262)
        ctx.line_to(100, -262)
        ctx.stroke()
    # neck
    rrect(ctx, -30, -530, 60, 56, 14)
    fill_ink(ctx, look["skin"], 6)


def _braid(ctx, look, facing, t):
    """A plait over the shoulder on the side away from the gesture arm, with a hair tie."""
    side = -facing
    sway = 4 * math.sin(t * 1.7)
    x0, y0 = side * 92, -560
    for k in range(6):
        cx = x0 + side * (8 + k * 3) + sway * k / 5
        cy = y0 + 34 + k * 38
        ellipse(ctx, cx, cy, 30 - k * 1.6, 26)
        fill_ink(ctx, look["hair"], 5.5)
    ty = y0 + 34 + 6 * 38 - 6
    tx = x0 + side * 26 + sway
    ellipse(ctx, tx, ty, 18, 10)
    fill_ink(ctx, look.get("hair_tie", "#F4C542"), 4.5)
    ctx.move_to(tx - 16, ty + 6)
    ctx.curve_to(tx - 20, ty + 40, tx + 20, ty + 40, tx + 16, ty + 6)
    ctx.close_path()
    fill_ink(ctx, look["hair"], 5)


def _hair_back(ctx, look):
    st = look.get("hair_style", "short")
    hair = look["hair"]
    if st == "long":
        ctx.move_to(-132, -640)
        ctx.curve_to(-150, -800, 150, -800, 132, -640)
        ctx.curve_to(140, -560, 150, -480, 120, -440)
        ctx.line_to(-120, -440)
        ctx.curve_to(-150, -480, -140, -560, -132, -640)
        ctx.close_path()
        fill_ink(ctx, hair, 6.5)
    elif st == "bun":
        ctx.arc(0, -782, 52, 0, 2 * math.pi)
        fill_ink(ctx, hair, 6.5)
    elif st == "braid":
        ctx.move_to(-124, -650)
        ctx.curve_to(-140, -800, 140, -800, 124, -650)
        ctx.curve_to(128, -600, 118, -560, 96, -540)
        ctx.line_to(-96, -540)
        ctx.curve_to(-118, -560, -128, -600, -124, -650)
        ctx.close_path()
        fill_ink(ctx, hair, 6.5)
    elif st == "ponytail":
        ctx.move_to(90, -720)
        ctx.curve_to(190, -720, 200, -560, 150, -500)
        ctx.curve_to(160, -580, 130, -650, 80, -660)
        ctx.close_path()
        fill_ink(ctx, hair, 6.5)


def _hair_front(ctx, look):
    st = look.get("hair_style", "short")
    hair = look["hair"]
    if st == "braid":
        for side in (-1, 1):
            ctx.move_to(0, -762)
            ctx.curve_to(side * 70, -770, side * 118, -730, side * 116, -650)
            ctx.curve_to(side * 100, -700, side * 50, -718, 0, -745)
            ctx.close_path()
            fill_ink(ctx, hair, 6)
        rgb(ctx, INK)
        ctx.set_line_width(5)
        ctx.move_to(0, -762)
        ctx.line_to(0, -742)
        ctx.stroke()
    elif st in ("long", "bun", "ponytail"):
        ctx.move_to(-114, -660)
        ctx.curve_to(-120, -800, 120, -800, 114, -660)
        ctx.curve_to(90, -720, 30, -735, -10, -722)
        ctx.curve_to(-50, -735, -95, -715, -114, -660)
        ctx.close_path()
        fill_ink(ctx, hair, 6.5)
    elif st == "short":
        ctx.move_to(-114, -660)
        ctx.curve_to(-125, -800, 110, -820, 116, -660)
        ctx.curve_to(100, -715, 60, -728, 20, -724)
        ctx.curve_to(-10, -750, -60, -738, -114, -660)
        ctx.close_path()
        fill_ink(ctx, hair, 6.5)
    elif st == "spiky":
        ctx.move_to(-116, -660)
        pts = [(-120, -735), (-80, -720), (-62, -800), (-20, -745), (10, -820), (40, -748), (80, -800),
               (92, -720), (130, -730), (116, -660)]
        for px, py in pts:
            ctx.line_to(px, py)
        ctx.curve_to(80, -722, -80, -722, -116, -660)
        ctx.close_path()
        fill_ink(ctx, hair, 6.5)
    elif st == "bald":
        for side in (-1, 1):
            ctx.move_to(side * 104, -690)
            ctx.curve_to(side * 132, -670, side * 130, -600, side * 106, -585)
            ctx.curve_to(side * 112, -620, side * 100, -660, side * 104, -690)
            ctx.close_path()
            fill_ink(ctx, hair, 5)
        rgb(ctx, "#FFFFFF", 0.55)
        ellipse(ctx, -38, -730, 26, 12)
        ctx.fill()
    elif st == "curly":
        for k in range(9):
            a = math.pi * (1.05 + 0.9 * k / 8)
            ctx.arc(112 * math.cos(a), -640 + 122 * math.sin(a) + 6, 34, 0, 2 * math.pi)
            fill_ink(ctx, hair, 5)


def _head(ctx, look, emotion, mo, look_x, blink, t):
    skin = look["skin"]
    _hair_back(ctx, look)
    for side in (-1, 1):   # ears
        ctx.arc(side * 110, -628, 24, 0, 2 * math.pi)
        fill_ink(ctx, skin, 6)
    ellipse(ctx, 0, -640, 114, 124)
    fill_ink(ctx, skin, 7)
    if emotion in ("happy", "laugh", "angry") or look.get("blush"):
        rgb(ctx, "#FF6B6B", 0.30 if emotion != "angry" else 0.45)
        for side in (-1, 1):
            ellipse(ctx, side * 70, -598, 24, 14)
            ctx.fill()
    _hair_front(ctx, look)
    _eyes(ctx, look, emotion, look_x, blink)
    # nose
    rgb(ctx, INK)
    ctx.set_line_width(5)
    ctx.move_to(-4, -630)
    ctx.curve_to(-14, -605, 2, -598, 12, -604)
    ctx.stroke()
    _mouth(ctx, emotion, mo, t)
    if look.get("moustache"):
        ctx.move_to(-62, -585)
        ctx.curve_to(-40, -612, -8, -608, 0, -596)
        ctx.curve_to(8, -608, 40, -612, 62, -585)
        ctx.curve_to(40, -592, 14, -584, 0, -586)
        ctx.curve_to(-14, -584, -40, -592, -62, -585)
        ctx.close_path()
        fill_ink(ctx, look["moustache"], 4)
    if look.get("glasses"):
        rgb(ctx, INK)
        ctx.set_line_width(6.5)
        for side in (-1, 1):
            rrect(ctx, side * 44 - 34, -684, 68, 58, 22)
            ctx.stroke()
        ctx.move_to(-10, -662)
        ctx.line_to(10, -662)
        ctx.stroke()
        rgb(ctx, "#FFFFFF", 0.25)
        for side in (-1, 1):
            ctx.move_to(side * 44 - 18, -672)
            ctx.line_to(side * 44 - 4, -650)
            ctx.stroke()
    if look.get("headset"):
        rgb(ctx, INK)
        ctx.set_line_width(14)
        ctx.arc(0, -650, 132, math.pi * 1.08, math.pi * 1.92)
        ctx.stroke()
        rrect(ctx, 108, -668, 34, 70, 12)
        fill_ink(ctx, "#2E3440", 5)
        rgb(ctx, INK)
        ctx.set_line_width(7)
        ctx.move_to(126, -600)
        ctx.curve_to(120, -560, 70, -555, 46, -572)
        ctx.stroke()
    if emotion == "nervous":
        _drop(ctx, 118, -720, 18, "#7CC8FF")
    if emotion == "sad":
        _drop(ctx, -52, -606 + (t * 120) % 60, 12, "#7CC8FF")
    if emotion == "angry":
        rgb(ctx, "#E53935")
        ctx.set_line_width(7)
        for a, b in ((-0.4, 0.4), (1.17, 1.97)):
            ctx.arc(70, -740, 18, a * math.pi, b * math.pi)
            ctx.stroke()


def _drop(ctx, x, y, r, col):
    ctx.move_to(x, y - r * 1.8)
    ctx.curve_to(x + r, y - r * 0.4, x + r, y + r, x, y + r)
    ctx.curve_to(x - r, y + r, x - r, y - r * 0.4, x, y - r * 1.8)
    ctx.close_path()
    fill_ink(ctx, col, 4)


def _eyes(ctx, look, emo, look_x, blink):
    ey = -652
    big = 1.3 if emo == "shocked" else 1.0
    for side in (-1, 1):
        ex = side * 44
        if emo == "laugh" or (blink and emo != "shocked"):
            rgb(ctx, INK)
            ctx.set_line_width(7)
            if emo == "laugh":
                ctx.arc(ex, ey + 6, 18, math.pi * 1.1, math.pi * 1.9)
            else:
                ctx.move_to(ex - 20, ey)
                ctx.line_to(ex + 20, ey)
            ctx.stroke()
        else:
            ellipse(ctx, ex, ey, 25 * big, 29 * big)
            fill_ink(ctx, "#FFFFFF", 5)
            pr = 7 if emo == "shocked" else 12
            px = ex + look_x * 9 * (1 if emo != "confused" else side)
            ctx.arc(px, ey + 4, pr, 0, 2 * math.pi)
            rgb(ctx, INK)
            ctx.fill()
            rgb(ctx, "#FFFFFF")
            ctx.arc(px + pr * 0.35, ey + 4 - pr * 0.4, pr * 0.32, 0, 2 * math.pi)
            ctx.fill()
            lid = {"smug": 0.45, "deadpan": 0.55, "angry": 0.3, "sad": 0.25}.get(emo, 0)
            if lid:
                ctx.save()
                ellipse(ctx, ex, ey, 25, 29)
                ctx.clip()
                tilt = {"angry": side * -10, "sad": side * 10}.get(emo, 0)
                ctx.move_to(ex - 30, ey - 30)
                ctx.line_to(ex + 30, ey - 30)
                ctx.line_to(ex + 30, ey - 30 + 58 * lid - tilt)
                ctx.line_to(ex - 30, ey - 30 + 58 * lid + tilt)
                ctx.close_path()
                rgb(ctx, look["skin"])
                ctx.fill()
                ctx.restore()
                rgb(ctx, INK)
                ctx.set_line_width(5)
                ctx.move_to(ex - 26, ey - 30 + 58 * lid + tilt)
                ctx.line_to(ex + 26, ey - 30 + 58 * lid - tilt)
                ctx.stroke()
        # brows
        by = ey - 46 * big
        inner, outer = {"angry": (14, -10), "sad": (-12, 6), "shocked": (-14, -14), "smug": (0, 0),
                        "confused": ((-14, -14) if side < 0 else (8, 8)), "nervous": (-6, 4),
                        "deadpan": (4, 4), "laugh": (-6, -6), "happy": (-4, -8)}.get(emo, (0, -4))
        if emo == "smug" and side > 0:
            inner, outer = (-16, -18)
        rgb(ctx, look.get("brow", INK))
        ctx.set_line_width(11)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(side * 20, by + inner)
        ctx.line_to(side * 66, by + outer)
        ctx.stroke()


def _mouth(ctx, emo, mo, t):
    mx, my = 0, -572
    rgb(ctx, INK)
    ctx.set_line_width(6.5)
    if mo > 0.05 or emo in ("shocked", "laugh"):
        open_ = max(mo, 0.8 if emo in ("shocked", "laugh") else 0)
        w = 30 if emo == "shocked" else 44
        h = 10 + 34 * open_
        if emo in ("happy", "laugh"):
            ctx.move_to(mx - w, my - 6)
            ctx.line_to(mx + w, my - 6)
            ctx.curve_to(mx + w, my + h, mx - w, my + h, mx - w, my - 6)
        elif emo == "angry":
            rrect(ctx, mx - w, my - h / 2, 2 * w, h, 10)
        else:
            ellipse(ctx, mx, my, w * (0.7 if emo != "shocked" else 1), h / 2 + 2)
        ctx.close_path()
        fill_ink(ctx, "#6A1B24", 5.5)
        if emo == "angry":   # gritted teeth
            rgb(ctx, "#FFFFFF")
            ctx.rectangle(mx - w + 5, my - h / 2 + 5, 2 * w - 10, h - 10)
            ctx.fill()
            rgb(ctx, INK)
            ctx.set_line_width(3)
            for k in range(-2, 3):
                ctx.move_to(mx + k * w / 3, my - h / 2 + 5)
                ctx.line_to(mx + k * w / 3, my + h / 2 - 5)
            ctx.move_to(mx - w + 5, my)
            ctx.line_to(mx + w - 5, my)
            ctx.stroke()
        elif h > 22:   # tongue
            ctx.save()
            ellipse(ctx, mx, my, w * 0.7, h / 2)
            ctx.clip()
            rgb(ctx, "#E86A7A")
            ellipse(ctx, mx, my + h * 0.38, w * 0.5, h * 0.3)
            ctx.fill()
            ctx.restore()
        return
    if emo in ("happy",):
        ctx.arc(mx, my - 22, 36, math.pi * 0.2, math.pi * 0.8)
    elif emo == "smug":
        ctx.move_to(mx - 30, my)
        ctx.curve_to(mx - 5, my + 8, mx + 20, my + 4, mx + 38, my - 14)
    elif emo in ("sad", "angry"):
        ctx.arc(mx, my + 26, 30, math.pi * 1.2, math.pi * 1.8)
    elif emo == "deadpan":
        ctx.move_to(mx - 26, my)
        ctx.line_to(mx + 26, my)
    elif emo in ("nervous", "confused"):
        ctx.move_to(mx - 30, my)
        for k in range(1, 7):
            ctx.line_to(mx - 30 + k * 10, my + (6 if k % 2 else -6))
    else:
        ctx.arc(mx, my - 16, 26, math.pi * 0.25, math.pi * 0.75)
    ctx.stroke()


def _prop(ctx, prop, hx, hy, facing):
    if prop == "phone":
        rrect(ctx, hx - 20, hy - 46, 40, 76, 9)
        fill_ink(ctx, "#2A2F3A", 5)
    elif prop == "paper":
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(-0.1 * facing)
        ctx.rectangle(-46, -70, 92, 120)
        fill_ink(ctx, "#FFFFFF", 5)
        rgb(ctx, "#9AA3B5")
        ctx.set_line_width(4)
        for k in range(5):
            ctx.move_to(-32, -48 + k * 20)
            ctx.line_to(32 - (20 if k == 4 else 0), -48 + k * 20)
        ctx.stroke()
        ctx.restore()
    elif prop == "laptop":
        # open laptop held up, screen to camera: one app window with a big red X
        rrect(ctx, hx - 88, hy - 128, 176, 116, 10)
        fill_ink(ctx, "#2E3440", 5)
        ctx.rectangle(hx - 76, hy - 116, 152, 92)
        rgb(ctx, "#EAF4FF")
        ctx.fill()
        ctx.rectangle(hx - 76, hy - 116, 152, 22)
        rgb(ctx, "#3D7BFF")
        ctx.fill()
        ctx.rectangle(hx + 52, hy - 116, 24, 22)
        rgb(ctx, "#E53935")
        ctx.fill()
        rgb(ctx, "#FFFFFF")
        ctx.set_line_width(3.5)
        ctx.move_to(hx + 58, hy - 110)
        ctx.line_to(hx + 70, hy - 100)
        ctx.move_to(hx + 70, hy - 110)
        ctx.line_to(hx + 58, hy - 100)
        ctx.stroke()
        rgb(ctx, "#9AA3B5")
        ctx.set_line_width(4)
        for k in range(3):
            ctx.move_to(hx - 62, hy - 80 + k * 18)
            ctx.line_to(hx + 40 - k * 22, hy - 80 + k * 18)
        ctx.stroke()
        rrect(ctx, hx - 98, hy - 14, 196, 20, 6)
        fill_ink(ctx, "#B8C0CC", 5)
    elif prop == "mug":
        rrect(ctx, hx - 26, hy - 40, 52, 58, 8)
        fill_ink(ctx, "#FFFFFF", 5)
        rgb(ctx, INK)
        ctx.set_line_width(6)
        ctx.arc(hx + 30 * facing, hy - 12, 14, -math.pi / 2, math.pi / 2)
        ctx.stroke()


def _sheet(ctx, look, x, floor, s, t, talking, mo, emo, pose, facing, blink, hop):
    """FINAL_FINAL_REAL.xlsx: a spreadsheet with little arms and legs."""
    pose = pose or POSES["rest"]
    green = look.get("shirt", "#1E7B45")
    body = {"skin": "#FFFFFF", "shirt": green, "hand": "#FFFFFF"}
    ctx.save()
    ctx.translate(x, floor - hop - (5 * abs(math.sin(t * 8)) if talking else 0))
    ctx.scale(s, s)
    for side in (-1, 1):
        rgb(ctx, INK)
        ctx.set_line_width(14)
        ctx.move_to(side * 50, -240)
        ctx.line_to(side * 56, -40)
        ctx.stroke()
        ellipse(ctx, side * 64, -30, 36, 20)
        fill_ink(ctx, "#E8EEF5", 5)
    w, h, top = 300, 380, -620
    rrect(ctx, -w / 2, top, w, h, 22)
    fill_ink(ctx, "#FFFFFF", 7)
    ctx.save()
    rrect(ctx, -w / 2, top, w, h, 22)
    ctx.clip()
    rgb(ctx, green)
    ctx.rectangle(-w / 2, top, w, 66)
    ctx.fill()
    rgb(ctx, green, 0.35)
    ctx.set_line_width(3)
    for k in range(1, 7):
        ctx.move_to(-w / 2, top + 66 + k * 45)
        ctx.line_to(w / 2, top + 66 + k * 45)
    for k in range(1, 4):
        ctx.move_to(-w / 2 + k * w / 4, top + 66)
        ctx.line_to(-w / 2 + k * w / 4, top + h)
    ctx.stroke()
    ctx.restore()
    rgb(ctx, "#FFFFFF")
    from ..draw import draw_text
    draw_text(ctx, "X", -w / 2 + 34, top + 33, 40, "black", "#FFFFFF", "cc")
    # face sits on the grid
    ctx.save()
    ctx.translate(0, 120)
    _eyes(ctx, {"skin": "#FFFFFF"}, emo, 0.0, blink)
    _mouth(ctx, emo, mo if talking else 0.0, t)
    ctx.restore()
    # loading spinner when sad / shocked (it is not responding)
    if emo in ("sad", "shocked", "nervous"):
        for k in range(8):
            a = k / 8 * 2 * math.pi + t * 5
            rgb(ctx, "#FFFFFF", 0.2 + 0.8 * k / 8)
            ctx.arc(w / 2 - 40 + 16 * math.cos(a), top + 33 + 16 * math.sin(a), 5, 0, 2 * math.pi)
            ctx.fill()
    for side, key in ((facing, "g"), (-facing, "o")):
        tgt = pose[key]
        hx, hy = side * 150 + side * tgt[0] * 0.6, -470 + tgt[1] * 0.6
        rgb(ctx, INK)
        ctx.set_line_width(14)
        ctx.move_to(side * 148, -470)
        ctx.line_to(hx, hy)
        ctx.stroke()
        ctx.arc(hx, hy, 20, 0, 2 * math.pi)
        fill_ink(ctx, "#FFFFFF", 5)
    ctx.restore()
    return {"head": (x, floor - hop - 450 * s), "hand": (x, floor - 470 * s)}
