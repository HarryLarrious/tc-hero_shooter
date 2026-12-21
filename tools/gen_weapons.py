#!/usr/bin/env python3
"""The arsenal: stats, models and spray patterns.

Prices, fire rates, magazines, reloads, first-shot spread, zoom, pellets and
damage by range are VALORANT's published values (valorant-api.com, fetched
2026-12-21). Models and names are this game's own. What isn't published
anywhere, movement error and how recoil climbs per bullet, is our tuning:
see MOVE and spray().

Writes pack/assets/hs/{items,models/item,textures/item}, src/generated/weapons.tc
and build/weapons.png.   Run: python3 tools/gen_weapons.py"""
import json
import math
import pathlib
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from render import box_faces, draw, rot

ROOT = pathlib.Path(__file__).resolve().parent.parent
HS = ROOT / "pack/assets/hs"

# ------------------------------------------------------------------- stats
# id, name, class, cost, shots/s, magazine, reserve, reload s, equip s, first-shot spread,
# pellets, ADS (zoom, shots/s, spread, burst) or None, ranges [(to metres, head, body, leg)]
P, S, G, R, N, H = "sidearm", "smg", "shotgun", "rifle", "sniper", "heavy"
W = [
    ("pip", "Pip", P, 0, 6.75, 12, 36, 1.75, .75, .4, 1, None, [(30, 78, 26, 22), (50, 66, 22, 18)]),
    ("stub", "Stub", P, 300, 3, 2, 6, 1.75, .75, 4, 15, None, [(7, 22, 11, 9), (15, 12, 6, 5), (50, 6, 3, 2)]),
    ("rattle", "Rattle", P, 450, 10, 15, 45, 1.5, 1, .65, 1, None, [(20, 78, 26, 22), (50, 63, 21, 17)]),
    ("hush", "Hush", P, 500, 6.75, 13, 39, 1.5, .75, .3, 1, None, [(30, 105, 30, 25), (50, 87, 25, 21)]),
    ("drifter", "Drifter", P, 600, 5.1, 8, 24, 1.5, .75, .275, 1, None, [(10, 152, 39, 33), (30, 128, 39, 33), (50, 112, 34, 28)]),
    ("magnate", "Magnate", P, 800, 4, 6, 24, 2.25, 1, .25, 1, None, [(30, 159, 55, 46), (50, 145, 50, 42)]),
    ("hornet", "Hornet", S, 1100, 16, 20, 60, 2.25, .75, .65, 1, (1.15, 8.47, .35, 4), [(15, 67, 27, 22), (50, 57, 23, 19)]),
    ("shade", "Shade", S, 1600, 13.333, 30, 90, 2.25, .75, .4, 1, (1.15, 12, .25, 1), [(15, 78, 26, 22), (30, 66, 22, 18), (50, 60, 20, 17)]),
    ("mule", "Mule", G, 850, 1.1, 5, 10, 2.5, 1, 3, 15, None, [(8, 34, 17, 14), (12, 26, 13, 11), (50, 18, 9, 7)]),
    ("verdict", "Verdict", G, 1850, 3.5, 5, 15, 2.2, 1, 2.5, 12, None, [(10, 34, 17, 14), (15, 20, 10, 8), (50, 14, 7, 5)]),
    ("terrier", "Terrier", R, 2050, 10, 24, 72, 2.5, 1, .3, 1, (1.25, 6.316, .3, 3), [(50, 115, 35, 29)]),
    ("picket", "Picket", R, 2250, 5.25, 12, 36, 2.5, 1, .1, 1, (1.5, 5.25, 0, 1), [(50, 195, 65, 48)]),
    ("wraith", "Wraith", R, 2900, 11, 30, 90, 2.5, 1, .2, 1, (1.25, 9.9, .11, 1), [(20, 156, 39, 33), (50, 140, 35, 29)]),
    ("corsair", "Corsair", R, 2900, 9.75, 25, 75, 2.5, 1, .25, 1, (1.25, 8.775, .1575, 1), [(50, 160, 40, 34)]),
    ("rampart", "Rampart", R, 2900, 7, 18, 54, 2.5, 1, .15, 1, (2, 7, .04, 1), [(50, 200, 50, 42)]),
    ("longbow", "Longbow", N, 950, 1.5, 5, 15, 2.5, 1.25, 1, 1, (3.5, 1.2, 0, 1), [(50, 202, 101, 85)]),
    ("twinshot", "Twinshot", N, 2400, 2.75, 2, 10, 3.8, 1.25, 3.5, 1, (3.5, 2.75, 0, 1), [(50, 238, 140, 119)]),
    ("skylance", "Skylance", N, 4700, .6, 5, 10, 3.7, 1.5, 5, 1, (2.5, .6, 0, 1), [(50, 255, 150, 120)]),
    ("grinder", "Grinder", H, 1600, 13, 50, 100, 3.25, 1.25, 1, 1, (1.15, 13, .9, 1), [(30, 75, 30, 25), (50, 70, 28, 23)]),
    ("leviathan", "Leviathan", H, 3200, 12, 100, 200, 5, 1.25, .8, 1, (1.15, 15.6, .79, 1), [(30, 95, 38, 32), (50, 77, 31, 26)]),
]
# metres a second on foot (primaries slow you, the knife is fastest)
SPEED = {P: 5.73, S: 5.73, G: 5.06, R: 5.4, N: 5.4, H: 5.13}
# our tuning: spread added in degrees while (moving, crouch-moving, in the air), and what crouching multiplies the rest by
MOVE = {P: (2.0, .6, 7, .85), S: (2.4, .8, 8, .85), G: (.4, .2, 2.5, 1), R: (5.0, 1.4, 11, .85), N: (7, 3, 14, .9), H: (5.5, 1.6, 11, .7)}
# our tuning: how far a spray climbs (degrees), over how many bullets, how far it then sways, spread gained a bullet and its cap
CLIMB = {P: (3.0, 8, .8, .1, .9), S: (4.2, 11, 1.7, .045, .7), G: (2.4, 4, .3, 0, 0), R: (5.6, 11, 2.1, .05, .8), N: (3, 3, .2, 0, 0), H: (5.2, 14, 1.9, .04, .7)}
KICK = {"wraith": .86, "corsair": 1.08, "terrier": .8, "picket": .7, "rampart": .85, "rattle": 1.4, "hornet": 1.05, "shade": .85, "magnate": 1.5}


def spray(wid, kind, mag):
    """Where bullet n of a held spray goes, in degrees (up, right). It climbs
    first with barely any sideways drift, then flattens out and sways from
    side to side: the T shape. The game mirrors the sway at random, so the
    climb can be learned and the top can't."""
    top, over, sway, _, _ = CLIMB[kind]
    top *= KICK.get(wid, 1)
    rnd = random.Random(wid)
    phase, out = rnd.uniform(.75, 1.15), []
    for n in range(min(mag, 32)):
        t = min(1.0, n / over)
        up = top * (t * t * (3 - 2 * t) * .75 + t * .25) + (rnd.uniform(-.14, .14) if n > over else 0)
        late = max(0.0, n - over * .55)
        side = sway * math.sin(late * .42 * phase) * min(1, late / 5) + (.16 * math.sin(n * 1.7) if n else 0)
        out.append((round(up, 2), round(side, 2)))
    return out


# ------------------------------------------------------------------ models
PAL = {"frame": (38, 42, 52), "frame2": (58, 64, 78), "steel": (128, 136, 150), "pale": (214, 219, 226), "dark": (22, 24, 30), "copper": (206, 122, 72),
       "teal": (52, 158, 146), "gold": (226, 178, 74), "violet": (118, 92, 190), "red": (206, 62, 60), "glow": (124, 236, 232), "lens": (64, 132, 190), "wood": (124, 78, 48)}
KEYS = list(PAL)
CELL = 16


def palette():
    """One 16 px tile a colour: a soft top-lit gradient with a worn edge."""
    im = np.zeros((64, 64, 4), np.uint8)
    rnd = np.random.default_rng(8)
    for n, k in enumerate(KEYS):
        x, y = n % 4 * CELL, n // 4 * CELL
        g = np.linspace(12, -12, CELL)[:, None, None] + rnd.normal(0, 2.2, (CELL, CELL, 1))
        g[0] += 14
        im[y:y + CELL, x:x + CELL, :3] = np.clip(np.array(PAL[k]) + g, 0, 255)
        im[y:y + CELL, x:x + CELL, 3] = 255
    return im


class Gun:
    """Boxes in model units (16 to a block); the barrel points to -z."""

    def __init__(self):
        self.b = []

    def box(self, c, z0, z1, y0, y1, half, x=8, turn=None):
        self.b.append((c, (x - half, y0, z0), (x + half, y1, z1), turn))
        return self

    def sides(self, c, z0, z1, y0, y1, half, t=.08):
        for s in (-1, 1):
            self.box(c, z0, z1, y0, y1, t, 8 + s * half)
        return self

    def tube(self, c, z0, z1, y, r):
        self.box(c, z0, z1, y - r, y + r, r * .62)
        return self.box(c, z0, z1, y - r * .62, y + r * .62, r)

    def grip(self, c, z, y, length=4.2, lean=-17, accent=None):
        t = ("x", lean, (8, y, z + 1))
        self.box(c, z, z + 2.1, y - length, y + .2, .72, turn=t).box("dark", z - .1, z + 2.3, y - length - .3, y - length, .8, turn=t)
        if accent:
            self.box(accent, z + .5, z + 1.6, y - length * .7, y - length * .35, .78, turn=t)
        return self

    def guard(self, z0, z1, y):
        return self.box("dark", z0, z1, y - 1.7, y - 1.45, .28).box("dark", z0, z0 + .28, y - 1.7, y, .28).box("steel", z1 - 1.5, z1 - 1.2, y - 1.2, y, .16)

    def mag(self, c, z, y, length, depth=2, lean=0, accent=None, half=.58):
        t = ("x", lean, (8, y, z + depth / 2)) if lean else None
        self.box(c, z, z + depth, y - length, y, half, turn=t).box("dark", z - .15, z + depth + .15, y - length - .3, y - length, half * 1.15, turn=t)
        if accent:
            self.box(accent, z + depth * .3, z + depth * .7, y - length * .8, y - length * .25, half + .05, turn=t)
        return self

    def irons(self, front, back, y, c="glow"):
        self.box("dark", front, front + .3, y, y + .7, .12).box(c, front + .28, front + .36, y + .42, y + .66, .1)
        for s in (-1, 1):
            self.box("dark", back, back + .4, y, y + .65, .16, 8 + s * .36)
        return self

    def dot(self, z, y, c="red"):
        self.box("dark", z, z + 2.6, y, y + .35, .6).box("frame2", z + .2, z + .55, y + .35, y + 1.9, .1, 7.35).box("frame2", z + .2, z + .55, y + .35, y + 1.9, .1, 8.65)
        return self.box("frame2", z + .2, z + .55, y + 1.8, y + 2, .75).box("lens", z + .34, z + .4, y + .35, y + 1.8, .58).box(c, z + .42, z + .47, y + 1.02, y + 1.14, .06)

    def scope(self, z0, z1, y, r=.75, c="dark"):
        self.tube(c, z0 + 1.6, z1 - 1.2, y, r).tube(c, z0, z0 + 1.7, y, r * 1.45).tube(c, z1 - 1.3, z1, y, r * 1.25)
        self.tube("lens", z0 - .08, z0, y, r * 1.2).tube("glow", z1, z1 + .06, y, r * .95)
        for z in (z0 + 2.6, z1 - 2.6):
            self.box("steel", z, z + .6, y - r - .9, y - r + .1, .42)
        return self.box("frame2", (z0 + z1) / 2 - .5, (z0 + z1) / 2 + .5, y + r, y + r + .55, .45)

    def stock(self, kind, z, y, c, accent=None):
        if kind == "solid":
            self.box(c, z, z + 6.4, y - 2.6, y, .7).box("dark", z + 6.4, z + 7, y - 3.2, y + .2, .78)
            self.box(c, z + 3, z + 6.4, y - 3.1, y - 2.5, .6)
        elif kind == "bone":
            self.box(c, z, z + 6.4, y - .8, y, .5).box(c, z + 1, z + 6.4, y - 3, y - 2.4, .42, turn=("x", 10, (8, y - 2.7, z + 1))).box("dark", z + 6.2, z + 7, y - 3.6, y + .2, .76)
        elif kind == "wire":
            for s in (-1, 1):
                self.box("steel", z, z + 5.6, y - .5, y - .15, .13, 8 + s * .5)
            self.box("dark", z + 5.4, z + 6, y - 2.8, y + .1, .7)
        if accent:
            self.sides(accent, z + 1.4, z + 4.6, y - .65, y - .35, .72 if kind == "solid" else .52)
        return self


def pistol(accent, slide="frame2", length=10.4, tall=1.7, can=0, frame="frame", mag=0):
    g, z0 = Gun(), 13 - length
    g.box(slide, z0, 13, 9, 9 + tall, .78).box("steel", z0 + .1, 12.9, 9 + tall, 9.14 + tall, .5).box(frame, z0 + 1, 12.8, 7.9, 9, .7)
    g.sides(accent, z0 + .6, z0 + 3.4, 9 + tall * .3, 9 + tall * .55, .8).sides("dark", 10.4, 12.3, 9.2, 8.8 + tall, .8, .05)
    g.tube("dark", z0 - .5, z0, 9 + tall * .55, .42)
    if can:
        g.tube("dark", z0 - can, z0 - .2, 9 + tall * .55, .8).tube(accent, z0 - can * .4, z0 - can * .4 + .4, 9 + tall * .55, .84)
    g.irons(z0 + .4, 12.2, 9.14 + tall, "glow").guard(6, 9.4, 8).grip(frame, 9.6, 8.1, 4.4, -15, accent)
    return g.mag("steel", 10.7, 4.6, mag, 1.5) if mag else g


def revolver():
    g = Gun().box("frame2", 5.4, 12.4, 8, 10.4, .72).tube("steel", -2.4, 5.6, 9.8, .56).box("gold", -2.2, 5.4, 10.2, 10.6, .3).box("frame2", -1.6, 5.4, 8.8, 9.4, .4)
    g.tube("steel", 6, 9.2, 9, 1.15).sides("dark", 6.4, 8.8, 8.8, 9.2, 1.16, .04).box("gold", 12.2, 13.2, 9.6, 10.9, .22).irons(-2.2, 11.4, 10.5, "gold")
    return g.guard(8.6, 11.6, 8).grip("wood", 11.4, 8.4, 4.6, -26, "gold")


def drifter():
    g = pistol("violet", "steel", 12, 2, frame="frame2")
    return g.box("dark", 2.2, 6, 7.2, 7.95, .55).sides("violet", 7, 9.8, 8.2, 8.6, .74)


def stub():
    g = Gun().box("frame2", 5.6, 12.4, 7.9, 10.2, .95).box("copper", 5.8, 12.2, 10.2, 10.4, .6)
    for s in (-1, 1):
        g.b += [(c, tuple(np.add(a, (s * .52, 0, 0))), tuple(np.add(b_, (s * .52, 0, 0))), t) for c, a, b_, t in Gun().tube("steel", -1.6, 5.8, 9.4, .5).tube("dark", -1.7, -1.55, 9.4, .36).b]
    return g.box("wood", .4, 5.4, 7.7, 8.8, .9).guard(8.4, 11.4, 7.9).grip("wood", 11.2, 8.2, 4.4, -28, "copper").irons(-1.2, 11, 10.2, "gold")


def smg(accent, can=0, straight=True, stock="wire", length=11):
    g, z0 = Gun(), 13.6 - length
    g.box("frame", z0, 13.6, 8, 10.4, .88).box("frame2", z0 + .3, 13.2, 10.4, 10.75, .55).sides(accent, z0 + 1, z0 + 5, 9.7, 10.05, .9).sides("dark", 7.4, 10, 9, 9.7, .9, .05)
    g.box("frame2", z0 - 1.6, z0 + 4.4, 7.4, 8.1, .66)
    if can:
        g.tube("dark", z0 - can, z0, 9.3, 1.02).tube(accent, z0 - can + .5, z0 - can + 1, 9.3, 1.06)
    else:
        g.tube("steel", z0 - 2.4, z0, 9.3, .45).tube("dark", z0 - 3.8, z0 - 2.3, 9.3, .64)
    g.mag("frame2", 5, 8, 5.2 if straight else 4.6, 1.6, 0 if straight else 10, accent).guard(7.6, 10.8, 8).grip("frame", 10.8, 8.1, 4.2, -16)
    return g.stock(stock, 13.6, 10, "frame2", None).irons(z0 + .4, 12, 10.75, "glow")


def shotgun(accent, body, drum=False):
    g = Gun().box("frame", 4.6, 13.6, 7.8, 10.4, .92).box("frame2", 4.8, 13.4, 10.4, 10.7, .55).tube("steel", -12, 4.8, 9.6, .72).tube("dark", -12.1, -11.9, 9.6, .52)
    if drum:
        g.tube("frame2", -9, 4.8, 8.2, .55).box(body, -6, 3, 7.2, 8.8, .95).tube("frame2", 4.8, 7.6, 5.9, 2).tube(accent, 4.7, 4.8, 5.9, 1.2).stock("bone", 13.6, 9.6, body, accent)
    else:
        g.tube("steel", -10, 4.8, 8, .56).box(body, -7, 0, 7.1, 8.8, 1).stock("solid", 13.4, 9.6, body)
        for i in range(6):
            g.sides("dark", -6.5 + i * 1.05, -6.1 + i * 1.05, 7.4, 8.5, 1.01, .04)
    return g.sides("dark", 6.4, 9.6, 9, 9.9, .94, .05).sides(accent, 10.2, 12.8, 9.7, 10, .94).guard(9.4, 12.6, 7.8).grip(body, 12.2, 8.2, 4, -24).irons(-11.6, 11.8, 10.7 if False else 10.4, "gold")


def rifle(accent, body="frame", fore="frame2", can=0, barrel=5.4, maglen=5, lean=12, stock="solid", sight="dot", slab=0, zfore=-5):
    g = Gun().box(body, 3, 14, 7.8, 10.4, .92).box("frame2", 3.4, 13.6, 10.4, 10.7, .55).box(fore, zfore, 3, 8, 10.3, .98).box("frame2", zfore + .4, 3, 7.5, 8, .7)
    for i in range(int((3 - zfore) // 1.7)):
        g.sides("dark", zfore + .7 + i * 1.7, zfore + 1.7 + i * 1.7, 8.7, 9.3, 1, .04)
    g.sides(accent, zfore + .3, 2.8, 9.75, 10.05, 1).sides(accent, 10.4, 13.6, 8.2, 8.6, .94).sides("dark", 6, 9.2, 9, 9.8, .94, .05)
    if can:
        g.tube("dark", zfore - can, zfore, 9.2, 1).tube(accent, zfore - can + .6, zfore - can + 1.1, 9.2, 1.04).tube("dark", zfore - can - .05, zfore - can, 9.2, .4)
    else:
        g.tube("steel", zfore - barrel, zfore, 9.2, .48).tube("dark", zfore - barrel - 2, zfore - barrel, 9.2, .74).sides("steel", zfore - barrel - 1.6, zfore - barrel - .5, 9, 9.4, .75, .04)
    if slab:
        g.box(accent, -2, 9, 10.7, 10.7 + slab, .3)
    g.box("frame", 5.4, 8.4, 6.8, 7.9, .8).mag("frame2", 5.8, 7.2, maglen, 2.3, lean, accent).guard(8.8, 11.8, 7.8).grip(body, 11.7, 8, 4.2, -17)
    g.stock(stock, 14, 10, body if stock == "solid" else fore, accent)
    top = 10.7 + slab
    return g.dot(6.2, top, "red") if sight == "dot" else g.scope(3.4, 11.4, top + 1.6, .7) if sight == "scope" else g.irons(zfore + .4, 12.6, top, "glow")


def sniper(accent, body, barrel=16, double=False, bolt=True, big=False):
    g = Gun().box(body, -3, 14, 7.6, 9.2, .95).box("frame2", 3, 13.4, 9.2, 10.4, .72)
    ys = (9.9, 8.7) if double else (9.6,)
    for y in ys:
        g.tube("steel", max(-15.8, 3 - barrel), 3, y, .62 if big else .5)
    end = max(-15.8, 3 - barrel)
    if big:
        g.box("dark", end, end + 2.6, 8.7, 10.5, .95).sides("steel", end + .6, end + 1.9, 9.2, 10, .97, .04).box("frame", 6, 9.8, 5.4, 7.6, .74)
    if bolt:
        g.box("steel", 11.4, 12, 9.4, 9.9, .8, 9.3).box("dark", 11.2, 12.2, 8.6, 9.5, .32, 10)
    g.sides(accent, -2.4, 4.8, 8.3, 8.6, .97).scope(2, 13, 12.1, .85 if big else .7).stock("solid", 14, 9.4, body, accent).guard(9.4, 12.4, 7.6)
    return g.grip(body, 12.3, 7.9, 4, -22)


def heavy(accent, belt=False):
    g = Gun().box("frame", 1.6, 14, 7.4, 10.8, 1.15).box("frame2", 2, 13.6, 10.8, 11.2, .7).tube("steel", -11, 1.8, 9.4, .7).tube("dark", -13.4, -10.8, 9.4, .95)
    g.box("frame2", -6.4, 1.8, 8, 10.4, 1.1)
    for i in range(5):
        g.sides("dark", -6 + i * 1.5, -5.1 + i * 1.5, 8.7, 9.8, 1.12, .04)
    g.sides(accent, 3, 12.8, 9.9, 10.3, 1.17).box("dark", -1, 5, 11.6, 12, .35).box("dark", -1, -.6, 11, 11.8, .3).box("dark", 4.6, 5, 11, 11.8, .3)
    if belt:
        g.box("frame2", 3.4, 8.6, 3.6, 7.4, 1.7).sides(accent, 4, 8, 4.4, 4.9, 1.72)
        for i in range(4):
            g.box("gold", 4.2 + i * 1, 4.8 + i * 1, 7.4, 8.6, .3, 9.35)
    else:
        g.tube("frame2", 3.6, 7.6, 5.4, 2.1).tube(accent, 3.5, 3.6, 5.4, 1.2)
    for s in (-1, 1):
        g.box("steel", -9, -1.6, 7.2, 7.5, .14, 8 + s * .8)
    return g.guard(9, 12.2, 7.4).grip("frame", 11.9, 7.8, 4.2, -17).stock("solid", 14, 10.2, "frame2", accent).irons(-10.4, 12.4, 11.2, "glow")


MODELS = {
    "pip": pistol("copper"), "stub": stub(), "rattle": pistol("red", "frame", 9.6, 1.9, mag=2.6), "hush": pistol("teal", "frame", 10.4, 1.6, can=6.5),
    "drifter": drifter(), "magnate": revolver(), "hornet": smg("gold", length=9.4), "shade": smg("teal", can=6, straight=False, stock="bone"),
    "mule": shotgun("copper", "wood"), "verdict": shotgun("red", "frame2", True), "terrier": rifle("gold", stock="bone", barrel=4.4, maglen=4.4, zfore=-2.4),
    "picket": rifle("pale", "wood", "wood", barrel=8, maglen=2.8, lean=0, sight="iron", zfore=-5), "wraith": rifle("teal", can=8, lean=8, zfore=-3.4),
    "corsair": rifle("copper", fore="wood", barrel=5.6, maglen=5.6, lean=18), "rampart": rifle("violet", "frame2", "frame", barrel=6.4, maglen=3.6, lean=4, slab=.5, sight="scope", zfore=-6),
    "longbow": sniper("gold", "wood", 14), "twinshot": sniper("red", "frame2", 15, double=True, bolt=False), "skylance": sniper("teal", "frame", 19, big=True),
    "grinder": heavy("copper"), "leviathan": heavy("violet", True),
    "knife": Gun().box("pale", -3.4, 5.6, 8.6, 9.8, .16).box("pale", -4.8, -3.2, 8.9, 9.6, .14, turn=("x", 14, (8, 9.6, -3.4))).box("teal", -2, 5, 9.72, 9.9, .2).box("frame2", 5.6, 6.3, 8, 10.4, .5).box("frame", 6.3, 10.8, 8.5, 9.9, .48).box("copper", 10.8, 11.5, 8.4, 10, .56),
    # the charge: a drill spike that bites into the floor on three struts
    "charge": Gun().tube("steel", 7, 9, 1.4, .5).box("frame", 6.4, 9.6, 3, 9, 1.6).box("frame2", 6, 10, 9, 10.6, 2).box("violet", 7.2, 8.8, 4, 8.2, 1.66).box("violet", 6.34, 9.66, 4.6, 5.2, 1).box("violet", 6.34, 9.66, 6.6, 7.2, 1)
    .box("pale", 7.4, 8.6, 10.6, 13.4, .6).box("dark", 6.8, 9.2, 13.4, 14.2, 1.2).box("steel", 7.6, 8.4, 0, 3.4, .4, 8).box("steel", 7.6, 8.4, 0, 6, .4, 4.8, ("z", -22, (4.8, 0, 8))).box("steel", 7.6, 8.4, 0, 6, .4, 11.2, ("z", 22, (11.2, 0, 8)))
    .box("steel", 11, 11.8, 0, 6, .4, 8, ("x", -22, (8, 0, 11.4))),
}


# the Rampart's scope tube would fill the window: aimed, it has a frame sight instead
AIMED = {"rampart": rifle("violet", "frame2", "frame", barrel=6.4, maglen=3.6, lean=4, slab=.5, zfore=-6)}


def uv(c, w, h):
    n = KEYS.index(c)
    x, y = n % 4 * 4, n // 4 * 4                # 0..16 texture units, 4 a tile
    return [x + .05, y + .05, round(x + min(3.95, max(.25, w * .45)), 3), round(y + min(3.95, max(.25, h * .45)), 3)]


def elements(g):
    out = []
    for c, a, b, turn in g.b:
        w, h, l = (b[i] - a[i] for i in range(3))
        size = {"north": (w, h), "south": (w, h), "east": (l, h), "west": (l, h), "up": (w, l), "down": (w, l)}
        e = {"from": [round(v, 3) for v in a], "to": [round(v, 3) for v in b], "faces": {f: {"uv": uv(c, *s), "texture": "#0"} for f, s in size.items()}}
        if c in ("glow", "red"):
            e["light_emission"] = 12
        if turn:
            e["rotation"] = {"axis": turn[0], "angle": turn[1], "origin": [round(v, 3) for v in turn[2]]}
        assert all(-16 <= v <= 32 for v in e["from"] + e["to"]), (c, a, b)
        out.append(e)
    return out


# where the right hand holds each gun (model units): the rig's fist goes there
def fist(k):
    return (8, 9.2, 8.6) if k == "knife" else (8, 6.4, 13) if W_KIND.get(k) in (R, G, N, H) else (8, 6.2, 11.4)


W_KIND = {w[0]: w[2] for w in W}


def hand_display(k):
    small = W_KIND.get(k) == P or k == "knife"
    hip = {"rotation": [0, 3, 0] if k != "knife" else [8, 18, 0], "translation": [.6, 2.2 if small else 1.6, -1 if small else -1.4], "scale": [.72] * 3}
    none = {"scale": [0, 0, 0]}
    return {"firstperson_righthand": hip, "firstperson_lefthand": none, "thirdperson_righthand": none, "thirdperson_lefthand": none,
            "gui": {"rotation": [0, 90, 0], "scale": [.44 if not small else .7] * 3}, "ground": {"translation": [0, 2, 0], "scale": [.6] * 3}, "fixed": {"rotation": [0, 90, 0], "scale": [.8] * 3}}


def held(k, els):
    """The rig's copy: half size, the fist at the origin, turned to face the way the rig does."""
    g, out = fist(k), []
    f = lambda v: [round(8 - (v[0] - g[0]) * .5, 3), round(8 + (v[1] - g[1]) * .5, 3), round(8 - (v[2] - g[2]) * .5, 3)]
    swap = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "up", "down": "down"}
    for e in els:
        a, b = f(e["from"]), f(e["to"])
        n = {**e, "from": [min(p, q) for p, q in zip(a, b)], "to": [max(p, q) for p, q in zip(a, b)], "faces": {swap[s]: v for s, v in e["faces"].items()}}
        if "rotation" in e:
            n["rotation"] = {"axis": e["rotation"]["axis"], "angle": -e["rotation"]["angle"], "origin": f(e["rotation"]["origin"])}
        out.append(n)
    return out


def quads(els, tex):
    out = []
    for e in els:
        for f, c in box_faces(e["from"], e["to"]).items():
            c = np.array(c, float)
            if "rotation" in e:
                o = np.array(e["rotation"]["origin"])
                c = (c - o) @ rot(e["rotation"]["axis"], e["rotation"]["angle"]).T + o
            u = [v * 4 for v in e["faces"][f]["uv"]]
            out.append((c, tex, u))
    return out


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def main():
    tex = palette()
    (HS / "textures/item").mkdir(parents=True, exist_ok=True)
    Image.fromarray(tex, "RGBA").save(HS / "textures/item/arsenal.png")
    skin = {"0": "hs:item/arsenal", "particle": "hs:item/arsenal"}
    for k, g in MODELS.items():
        els = elements(g)
        disp = hand_display(k) if k != "charge" else {"gui": {"rotation": [30, 45, 0], "scale": [.8] * 3}, "firstperson_righthand": {"translation": [1, 2, 0], "scale": [.45] * 3}, "thirdperson_righthand": {"scale": [0, 0, 0]}, "ground": {"scale": [.6] * 3}}
        write(HS / f"models/item/{k}.json", {"textures": skin, "elements": els, "display": disp})
        write(HS / f"items/{k}.json", {"model": {"type": "minecraft:model", "model": f"hs:item/{k}"}, "hand_animation_on_swap": True})
        if k != "charge":
            write(HS / f"models/item/{k}_held.json", {"textures": skin, "elements": held(k, els)})
            write(HS / f"items/{k}_held.json", {"model": {"type": "minecraft:model", "model": f"hs:item/{k}_held"}})
            ads = json.loads(json.dumps(disp))
            # the height of its sight goes to the middle of the window (the hand sits .56, -.52, -.72 blocks off it)
            sight = {"picket": 11.24, "rampart": 12.28, "hornet": 11.29, "shade": 11.29, "grinder": 11.74, "leviathan": 11.74}.get(k, 11.78)
            ads["firstperson_righthand"] = {"rotation": [0, 0, 0], "translation": [-8.96, round(8.32 - (sight - 8) * .72, 2), -1], "scale": [.72] * 3}
            # aimed, a sight is an open frame: item models can't be see-through glass
            aimed = AIMED.get(k, g)
            clear = Gun()
            clear.b = [b for b in aimed.b if b[0] != "lens"]
            write(HS / f"models/item/{k}_ads.json", {"textures": skin, "elements": elements(clear), "display": ads})
            write(HS / f"items/{k}_ads.json", {"model": {"type": "minecraft:model", "model": f"hs:item/{k}_ads"}, "hand_animation_on_swap": False})

    # the plot's tables
    lists = lambda f: "[" + ", ".join(json.dumps(f(w)) for w in W) + "]"
    out = ["// Generated by tools/gen_weapons.py; don't edit. Weapon n is entry n of every list.\n"]

    def table(name, typ, f, doc):
        out.append(f"/** {doc} */\nfunction {name}(): list[{typ}] {{\n    return {lists(f)};\n}}\n")
    table("gunIds", "str", lambda w: w[0], "Model names.")
    table("gunNames", "str", lambda w: w[1], "Names shown to players.")
    table("gunKinds", "str", lambda w: w[2], "Classes: sidearm, smg, shotgun, rifle, sniper, heavy.")
    table("gunCosts", "num", lambda w: w[3], "Prices.")
    table("gunMags", "num", lambda w: w[5], "Magazine sizes.")
    table("gunReserves", "num", lambda w: w[6], "Spare rounds.")
    out.append('/** One gun, as "ticks between shots,reload ticks,equip ticks,first-shot spread,pellets,metres a second,\n'
               '    zoom,ADS ticks between shots,ADS spread,ADS burst,moving,crouch-moving,air spread,crouch factor,spread a bullet,its cap". */\n'
               "function gunSpecs(): list[str] {\n    return [")
    for w in W:
        ads = w[11] or (0, w[4], w[9], 1)
        mv, cl = MOVE[w[2]], CLIMB[w[2]]
        v = [20 / w[4], w[7] * 20, w[8] * 20, w[9], w[10], SPEED[w[2]], ads[0], 20 / ads[1], ads[2], ads[3], *mv, cl[3], cl[4]]
        out.append('        "' + ",".join(f"{x:.3f}".rstrip("0").rstrip(".") for x in v) + f'",  // {w[1]}')
    out.append("    ];\n}\n")
    out.append('/** Damage by range, "to metres,head,body,leg;...". */\nfunction gunRanges(): list[str] {\n    return [')
    out += ['        "' + ";".join(",".join(map(str, r)) for r in w[12]) + f'",  // {w[1]}' for w in W]
    out.append("    ];\n}\n")
    out.append('/** Spray patterns, degrees "up,right;..." a bullet. */\nfunction gunSprays(): list[str] {\n    return [')
    out += ['        "' + ";".join(f"{a:g},{b:g}" for a, b in spray(w[0], w[2], w[5])) + f'",  // {w[1]}' for w in W]
    out.append("    ];\n}\n")
    (ROOT / "src/generated").mkdir(parents=True, exist_ok=True)
    (ROOT / "src/generated/weapons.tc").write_text("\n".join(out))

    (ROOT / "build").mkdir(exist_ok=True)
    sheet = Image.new("RGB", (5 * 380, 5 * 210), (30, 36, 48))
    d = ImageDraw.Draw(sheet)
    names = {w[0]: f"{w[1]}  {w[3]}" for w in W}
    for i, (k, g) in enumerate(MODELS.items()):
        im = draw(quads(elements(g), tex), (360, 170), yaw=70, pitch=14)
        sheet.paste(im, (i % 5 * 380 + 10, i // 5 * 210 + 30), im)
        d.text((i % 5 * 380 + 12, i // 5 * 210 + 8), names.get(k, k), fill=(230, 235, 240))
    for i, k in enumerate(("wraith", "corsair", "shade")):       # spray patterns, as seen on a wall
        w = next(w for w in W if w[0] == k)
        ox, oy = 2 * 380 + 90 + i * 330 + 200, 5 * 210 - 20
        for n, (u, r) in enumerate(spray(k, w[2], w[5])):
            d.ellipse((ox + r * 26 - 3, oy - u * 24 - 3, ox + r * 26 + 3, oy - u * 24 + 3), fill=(255, 90 + n * 5, 80))
        d.text((ox - 60, oy - 190), f"{w[1]} spray", fill=(230, 235, 240))
    sheet.save(ROOT / "build/weapons.png")
    print(len(W), "guns,", sum(len(g.b) for g in MODELS.values()), "boxes")


if __name__ == "__main__":
    main()
