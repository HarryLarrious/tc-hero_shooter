#!/usr/bin/env python3
"""The five characters: plain 64x64 player skins, painted here, and nothing
else. No custom models: the pack draws them on the rig's player-head parts.

Each skin comes in two sides, attack (orange) and defence (teal), told apart
by an armband, a shoulder and the trim. Also draws the menu's portraits and
build/characters.png, a sheet with every animation.
Run: python3 tools/gen_characters.py"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gen_clips as gc
import gen_weapons as gw
from render import box_faces, draw

ROOT = pathlib.Path(__file__).resolve().parent.parent
HS = ROOT / "pack/assets/hs"
SIDES = {"atk": (238, 128, 58), "def": (46, 178, 164)}
# part: (inner offset, outer offset, size)
UV = {"head": ((0, 0), (32, 0), (8, 8, 8)), "body": ((16, 16), (16, 32), (8, 12, 4)), "arm_r": ((40, 16), (40, 32), (4, 12, 4)),
      "arm_l": ((32, 48), (48, 48), (4, 12, 4)), "leg_r": ((0, 16), (0, 32), (4, 12, 4)), "leg_l": ((16, 48), (0, 48), (4, 12, 4))}


class Skin:
    def __init__(self, seed):
        self.a = np.zeros((64, 64, 4), np.uint8)
        self.r = np.random.default_rng(seed)

    def rect(self, part, face, outer=False):
        (ix, iy), (ox, oy), (w, h, d) = UV[part]
        x, y = (ox, oy) if outer else (ix, iy)
        return {"right": (x, y + d, d, h), "front": (x + d, y + d, w, h), "left": (x + d + w, y + d, d, h), "back": (x + 2 * d + w, y + d, w, h), "top": (x + d, y, w, d), "bottom": (x + d + w, y, w, d)}[face]

    def px(self, part, face, x0, y0, x1, y1, c, outer=False, noise=5, shade=0):
        """Fill x0..x1, y0..y1 (inclusive) of a face; shade darkens downwards."""
        X, Y, w, h = self.rect(part, face, outer)
        for y in range(max(0, y0), min(h - 1, y1) + 1):
            for x in range(max(0, x0), min(w - 1, x1) + 1):
                v = np.array(c, float) + self.r.normal(0, noise) - shade * y / h
                self.a[Y + y, X + x] = (*np.clip(v, 0, 255).astype(int), 255)
        return self

    def wrap(self, part, y0, y1, c, outer=False, faces=("right", "front", "left", "back"), **k):
        for f in faces:
            self.px(part, f, 0, y0, 7, y1, c, outer, **k)
        return self

    def all(self, part, c, outer=False, **k):
        self.wrap(part, 0, 11, c, outer, shade=k.pop("shade", 22), **k)
        self.px(part, "top", 0, 0, 7, 7, c, outer, **k)
        return self.px(part, "bottom", 0, 0, 7, 7, tuple(v * .7 for v in c), outer, **k)


def face(s, skin, eyes, brow, y=4):
    s.px("head", "front", 1, y, 2, y, (240, 240, 240), noise=0).px("head", "front", 5, y, 6, y, (240, 240, 240), noise=0)
    s.px("head", "front", 2, y, 2, y, eyes, noise=0).px("head", "front", 5, y, 5, y, eyes, noise=0)
    s.px("head", "front", 1, y - 1, 2, y - 1, brow, noise=2).px("head", "front", 5, y - 1, 6, y - 1, brow, noise=2)
    return s.px("head", "front", 3, y + 2, 4, y + 2, tuple(v * .72 for v in skin), noise=2)


def gloves(s, c, y=9):
    for p in ("arm_r", "arm_l"):
        s.wrap(p, y, 11, c).px(p, "bottom", 0, 0, 3, 3, c)
    return s


def boots(s, c, y=8):
    for p in ("leg_r", "leg_l"):
        s.wrap(p, y, 11, c).px(p, "bottom", 0, 0, 3, 3, tuple(v * .6 for v in c)).wrap(p, y, y, tuple(min(255, v * 1.35) for v in c), outer=True)
    return s


def side(s, team):
    """What marks the side: armband, right shoulder, belt buckle."""
    s.wrap("arm_l", 2, 4, team, outer=True, noise=3).wrap("arm_r", 0, 1, team, outer=True, noise=3).px("arm_r", "top", 0, 0, 3, 3, team, outer=True, noise=3)
    return s.px("body", "front", 3, 10, 4, 11, team, noise=2)


def ember(team):
    """Duelist: a furnace stoker's daughter in a scorched jacket."""
    s, skin, hair, coat = Skin(1), (150, 98, 68), (214, 74, 34), (92, 40, 34)
    s.all("head", skin, shade=10)
    face(s, skin, (232, 140, 40), (110, 40, 24))
    for f in ("right", "left", "back"):
        s.px("head", f, 0, 0, 7, 4 if f != "back" else 6, hair, noise=12)
    s.px("head", "front", 0, 0, 7, 1, hair, noise=12).px("head", "front", 0, 2, 0, 3, hair, noise=12).px("head", "front", 6, 2, 7, 2, hair, noise=12).px("head", "top", 0, 0, 7, 7, hair, noise=12)
    for f in ("front", "right", "left", "back"):
        s.px("head", f, 0, 1, 7, 1, (44, 40, 44), outer=True, noise=3)
    s.px("head", "front", 1, 0, 2, 1, (255, 190, 80), outer=True, noise=4).px("head", "front", 5, 0, 6, 1, (255, 190, 80), outer=True, noise=4)
    s.px("head", "back", 2, 5, 5, 7, hair, outer=True, noise=14).px("head", "top", 1, 1, 3, 5, (240, 110, 48), outer=True, noise=14)
    s.all("body", coat).px("body", "front", 3, 0, 4, 9, (40, 36, 40)).px("body", "front", 2, 0, 2, 9, (255, 150, 60), noise=6).px("body", "front", 5, 0, 5, 9, (255, 150, 60), noise=6)
    s.wrap("body", 9, 10, (36, 32, 36)).wrap("body", 0, 1, (120, 54, 42), outer=True)
    for p in ("arm_r", "arm_l"):
        s.all(p, coat).wrap(p, 6, 6, (255, 150, 60))
    for p in ("leg_r", "leg_l"):
        s.all(p, (48, 46, 54))
    s.wrap("leg_r", 3, 4, (120, 54, 42), outer=True)
    return side(boots(gloves(s, (34, 30, 34), 8), (62, 44, 36)), team)


def gale(team):
    """Duelist: a rigger who fell off airships until she stopped falling."""
    s, skin, hair, top = Skin(2), (238, 204, 178), (226, 232, 240), (226, 230, 236)
    s.all("head", skin, shade=8)
    face(s, skin, (70, 160, 200), (170, 180, 196))
    for f, y in (("right", 3), ("left", 5), ("back", 7)):
        s.px("head", f, 0, 0, 7, y, hair, noise=7)
    s.px("head", "top", 0, 0, 7, 7, hair, noise=7).px("head", "front", 0, 0, 7, 0, hair, noise=7).px("head", "front", 0, 1, 3, 1, hair, noise=7).px("head", "front", 0, 2, 1, 2, hair, noise=7)
    s.px("head", "back", 2, 1, 5, 7, (200, 212, 226), outer=True, noise=9).px("head", "front", 0, 0, 2, 2, hair, outer=True, noise=7).px("head", "top", 0, 3, 3, 7, hair, outer=True, noise=7)
    s.all("body", top).px("body", "front", 0, 4, 7, 4, (120, 196, 214)).px("body", "front", 1, 5, 6, 8, (66, 82, 104)).wrap("body", 9, 10, (66, 82, 104))
    s.px("body", "back", 1, 2, 6, 7, (66, 82, 104)).px("body", "back", 3, 1, 4, 9, (120, 196, 214))
    s.wrap("body", 0, 2, (92, 206, 214), outer=True, noise=8).px("body", "back", 5, 3, 6, 9, (92, 206, 214), outer=True, noise=8).px("body", "top", 0, 0, 7, 3, (92, 206, 214), outer=True, noise=8)
    for p in ("arm_r", "arm_l"):
        s.all(p, skin, shade=10).wrap(p, 0, 1, top).wrap(p, 6, 8, (66, 82, 104))
    for p in ("leg_r", "leg_l"):
        s.all(p, (70, 84, 104)).wrap(p, 4, 4, (120, 196, 214))
    return side(boots(gloves(s, (54, 64, 82), 9), (222, 226, 232), 7), team)


def lumen(team):
    """Initiator: a lighthouse keeper who took the lamp with him."""
    s, skin, coat, gold = Skin(3), (112, 76, 56), (38, 50, 92), (244, 196, 82)
    s.all("head", skin, shade=10)
    face(s, skin, (60, 40, 30), (40, 28, 24))
    s.px("head", "front", 1, 6, 6, 7, (46, 32, 28), noise=8).px("head", "front", 3, 6, 4, 6, (100, 56, 48))
    for f in ("right", "left", "back"):
        s.px("head", f, 0, 0, 7, 3, (34, 26, 26), noise=6)
    s.px("head", "top", 0, 0, 7, 7, (34, 26, 26), noise=6)
    s.px("head", "front", 0, 3, 7, 4, gold, outer=True, noise=8).px("head", "front", 1, 3, 6, 3, (255, 240, 180), outer=True, noise=4)
    for f in ("right", "left", "back"):
        s.px("head", f, 0, 3, 7, 3, (52, 54, 66), outer=True)
    s.wrap("head", 0, 1, coat, outer=True).px("head", "top", 0, 0, 7, 7, coat, outer=True).px("head", "front", 3, 0, 4, 1, gold, outer=True, noise=4)
    s.all("body", coat).px("body", "front", 3, 0, 4, 8, (226, 222, 210)).px("body", "front", 3, 2, 4, 5, gold, noise=8).wrap("body", 9, 9, gold)
    for x in (1, 6):
        s.px("body", "front", x, 1, x, 8, gold, noise=6)
    s.px("body", "back", 2, 2, 5, 6, gold, noise=6).px("body", "back", 3, 3, 4, 5, (255, 244, 200), noise=3)
    s.wrap("body", 9, 11, coat, outer=True, shade=14)
    for p in ("arm_r", "arm_l"):
        s.all(p, coat).wrap(p, 7, 7, gold)
    for p in ("leg_r", "leg_l"):
        s.all(p, (58, 60, 74)).wrap(p, 0, 3, coat, outer=True, shade=10)
    return side(boots(gloves(s, (206, 200, 186), 8), (40, 36, 44)), team)


def nimbus(team):
    """Controller: nobody has seen the face under the hood. Weather follows."""
    s, cloak, dark = Skin(4), (92, 88, 124), (30, 28, 42)
    s.all("head", dark, shade=6, noise=3)
    s.px("head", "front", 1, 4, 2, 4, (178, 160, 255), noise=0).px("head", "front", 5, 4, 6, 4, (178, 160, 255), noise=0).px("head", "front", 2, 3, 2, 3, (120, 104, 200), noise=0).px("head", "front", 5, 3, 5, 3, (120, 104, 200), noise=0)
    for f in ("right", "left", "back"):
        s.px("head", f, 0, 0, 7, 7, cloak, outer=True, shade=26, noise=6)
    s.px("head", "top", 0, 0, 7, 7, cloak, outer=True, noise=6).px("head", "front", 0, 0, 7, 1, cloak, outer=True, noise=6).px("head", "front", 0, 2, 0, 7, cloak, outer=True, noise=6).px("head", "front", 7, 2, 7, 7, cloak, outer=True, noise=6)
    s.all("body", (58, 54, 80)).px("body", "front", 2, 2, 5, 7, (44, 40, 62)).px("body", "front", 3, 3, 4, 4, (178, 160, 255), noise=6)
    s.wrap("body", 0, 2, cloak, outer=True, noise=6).px("body", "back", 0, 0, 7, 11, cloak, outer=True, shade=34, noise=6)
    for x in (0, 7):
        s.px("body", "front", x, 3, x, 11, cloak, outer=True, shade=20)
    for x in (1, 4, 6):
        s.px("body", "back", x, 4, x, 11, (74, 70, 104), outer=True)
    for p in ("arm_r", "arm_l"):
        s.all(p, (58, 54, 80)).wrap(p, 5, 8, cloak, outer=True, shade=12)
    for p in ("leg_r", "leg_l"):
        s.all(p, (46, 44, 62))
    return side(boots(gloves(s, (178, 160, 255), 10), (36, 34, 48)), team)


def rook(team):
    """Sentinel: a dockyard wall that learned to walk."""
    s, skin, plate, cloth = Skin(5), (214, 164, 130), (126, 136, 142), (74, 86, 62)
    s.all("head", skin, shade=8)
    face(s, skin, (76, 104, 70), (120, 70, 40), 3)
    s.px("head", "front", 0, 5, 7, 7, (146, 84, 44), noise=12).px("head", "front", 3, 5, 4, 5, (170, 100, 84)).px("head", "right", 0, 4, 7, 7, (146, 84, 44), noise=12).px("head", "left", 0, 4, 7, 7, (146, 84, 44), noise=12)
    s.wrap("head", 0, 2, plate, outer=True, noise=6).px("head", "top", 0, 0, 7, 7, plate, outer=True, noise=6).px("head", "back", 0, 0, 7, 5, plate, outer=True, noise=6).wrap("head", 2, 2, (84, 92, 98), outer=True)
    s.px("head", "top", 3, 0, 4, 7, (226, 178, 74), outer=True, noise=5).px("head", "front", 3, 0, 4, 1, (226, 178, 74), outer=True, noise=5).px("head", "back", 3, 0, 4, 4, (226, 178, 74), outer=True, noise=5)
    s.all("body", cloth).px("body", "front", 0, 0, 7, 7, plate, outer=True, shade=26, noise=6).px("body", "back", 0, 0, 7, 7, plate, outer=True, shade=26, noise=6)
    s.px("body", "front", 1, 6, 6, 6, (84, 92, 98), outer=True).px("body", "front", 3, 2, 4, 4, (226, 178, 74), outer=True, noise=5).wrap("body", 9, 10, (92, 62, 40))
    for p in ("arm_r", "arm_l"):
        s.all(p, cloth).wrap(p, 0, 3, plate, outer=True, noise=6).px(p, "top", 0, 0, 3, 3, plate, outer=True).wrap(p, 7, 9, plate, outer=True, noise=6)
    for p in ("leg_r", "leg_l"):
        s.all(p, (70, 66, 60)).wrap(p, 4, 6, plate, outer=True, noise=6)
    return side(boots(gloves(s, (92, 62, 40), 10), (60, 48, 40), 7), team)


CAST = {"ember": ember, "gale": gale, "lumen": lumen, "nimbus": nimbus, "rook": rook}
PARTS = {gc.HEAD: "head", gc.TORSO: "body", gc.ARM_R: "arm_r", gc.ARM_L: "arm_l", gc.LEG_R: "leg_r", gc.LEG_L: "leg_l"}


def figure(tex, pose, gun=None, guntex=None):
    """The rig in a pose, as the game draws it."""
    out = []
    for k, name in PARTS.items():
        r, at = pose[k]
        (ix, iy), (ox, oy), (w, h, d) = UV[name]
        for (x, y), grow in (((ix, iy), 0), ((ox, oy), .5 if k == gc.HEAD else .28)):
            lo = np.array([-w / 2 - grow, (0 if k == gc.HEAD else -h) - grow, -d / 2 - grow]) / 16
            hi = np.array([w / 2 + grow, (h if k == gc.HEAD else 0) + grow, d / 2 + grow]) / 16
            # the rig faces -z with its right side at +x
            uv = {"north": (x + d, y + d, x + d + w, y + d + h), "east": (x, y + d, x + d, y + d + h), "west": (x + d + w, y + d, x + 2 * d + w, y + d + h), "south": (x + 2 * d + w, y + d, x + 2 * d + 2 * w, y + d + h), "up": (x + d, y, x + d + w, y + d), "down": (x + d + w, y, x + d + 2 * w, y + d)}
            for f, c in box_faces(lo, hi).items():
                c = np.array(c, float)
                if f == "up":
                    c = c[[2, 3, 0, 1]]
                out.append((c @ r.T + at, tex, uv[f]))
    if gun:
        r, at = pose[gc.GUN]
        for c, t, u in gw.quads(gw.held(gun, gw.elements(gw.MODELS[gun])), guntex):
            c = (c / 16 - .5) @ np.diag([-1, 1, -1])               # item displays turn their item half round
            out.append((c * 2 * gc.GUN_SIZE @ r.T + at, t, u))
    return out


def armed(frame, kind, pitch=0, low=False):
    p = dict(frame)
    dy, dz = gc.SHOULDER["crouch" if low else "stand"]
    for k, (r, at) in gc.aim(kind, pitch).items():
        p[k] = r, np.add(at, (0, dy, dz))
    return p


def main():
    gt = gw.palette()
    (HS / "textures/entity").mkdir(parents=True, exist_ok=True)
    (HS / "textures/font").mkdir(parents=True, exist_ok=True)
    skins = {}
    for name, f in CAST.items():
        for sd, c in SIDES.items():
            a = f(c).a
            skins[name, sd] = a
            Image.fromarray(a, "RGBA").save(HS / f"textures/entity/{name}_{sd}.png")
            for part, y in (("head", .5), ("limb", 0)):       # the head sits on its pivot, limbs hang from theirs (tc-dungeon_quest)
                gw.write(HS / f"items/{name}_{sd}_{part}.json", {"model": {"type": "minecraft:special", "base": "minecraft:item/template_skull", "model": {"type": "minecraft:head", "kind": "player", "texture": f"hs:{name}_{sd}"},
                         "transformation": {"left_rotation": [1, 0, 0, 0], "right_rotation": [0, 0, 0, 1], "scale": [1, 1, 1], "translation": [.5, y, .5]}}})
    idle = gc.CLIPS["idle"][0][0]
    gun = {"ember": "corsair", "gale": "shade", "lumen": "terrier", "nimbus": "wraith", "rook": "verdict"}
    for name in CAST:                                       # portraits for the menus
        im = draw(figure(skins[name, "atk"], armed(idle, "rifle", 24), gun[name], gt), (112, 224), yaw=-28, pitch=8, scale=104, centre=(0, 1.0, -.1))
        im.save(HS / f"textures/font/{name}.png")

    sheet = Image.new("RGB", (1980, 1500), (28, 34, 46))
    d = ImageDraw.Draw(sheet)

    def put(x, y, im, label):
        sheet.paste(im, (x, y), im)
        d.text((x + 8, y + 4), label, fill=(230, 235, 240))
    for i, name in enumerate(CAST):
        put(i * 390, 10, draw(figure(skins[name, "atk"], armed(idle, "rifle"), gun[name], gt), (195, 330), yaw=-28, pitch=8, scale=150, centre=(0, 1, -.15)), f"{name}  attack")
        put(i * 390 + 190, 10, draw(figure(skins[name, "def"], armed(idle, "pistol"), "pip", gt), (195, 330), yaw=150, pitch=8, scale=150, centre=(0, 1, -.15)), "defence, back")
    x = 0
    y = 350
    for clip in ("walk_f", "walk_r", "crouch_f", "jump", "death"):
        fr = gc.CLIPS[clip][0]
        for i, f in enumerate(fr[:8]):
            low = clip.startswith("crouch")
            p = f if clip == "death" else armed(f, "rifle", 0, low)
            put(10 + i * 245, y, draw(figure(skins["gale", "def"], p, None if clip == "death" else "corsair", gt), (240, 220), yaw=-70 if clip != "walk_r" else -10, pitch=6, scale=96, centre=(0, .95, -.1)), f"{clip} {i}")
        y += 228
    for i, a in enumerate((-60, -30, 0, 30, 60)):
        pass
    sheet.save(ROOT / "build/characters.png")
    print(len(skins), "skins")


if __name__ == "__main__":
    main()
