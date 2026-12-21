#!/usr/bin/env python3
"""The character rig's animations, R6 style: whole limbs that turn at the
shoulder and hip, no elbows or knees, legs that slide up into the body when
they pass under it.

The rig, its six parts and the joint maths are tc-dungeon_quest's
(src/rig/rig.tc and tools/gen_animations.py there). Feet at the origin, facing
-z, right side +x; a joint turns by Euler XYZ degrees and hangs off the torso.
+x swings a limb forward, and leans the torso back.

What differs from there: a frame is baked into the finished display matrices,
one action a part, and the arms are left out of the movement clips. They come
from aim tables instead, one pose per 10 degrees of look pitch, so everybody
sees where a gun really points.

Writes src/generated/clips.tc and build/clips.png.  Run: python3 tools/gen_clips.py"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from render import rot

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEAD, TORSO, ARM_R, ARM_L, LEG_R, LEG_L, GUN = range(7)
REST = {TORSO: (0, 1.125, 0), HEAD: (0, .375, 0), ARM_R: (.375, .375, 0), ARM_L: (-.375, .375, 0), LEG_R: (.125, -.375, 0), LEG_L: (-.125, -.375, 0)}
SCALE = {HEAD: (1, 1, 1), TORSO: (1, 1.5, .5), ARM_R: (.5, 1.5, .5), ARM_L: (.5, 1.5, .5), LEG_R: (.5, 1.5, .5), LEG_L: (.5, 1.5, .5), GUN: (2, 2, 2)}
LEG = .75
STAND, CROUCH = 1.8, 1.5          # where riders sit on a player: the top of the hitbox
GUN_SIZE = .56                    # of the half-size held models, so a rifle is about a block long


def euler(x, y, z):
    return rot("x", x) @ rot("y", y) @ rot("z", z)


def pose(torso=(0, 0, 0), at=(0, 0, 0), legs=((0, 0, 0), (0, 0, 0)), lift=(0, 0), slide=((0, 0), (0, 0)), arms=((0, 0, 0), (0, 0, 0)), neck=(0, 0, 0)):
    """World (rotation, anchor) of every part. The legs reach for the floor by
    themselves: a hip moves up until its foot is `lift` above the ground."""
    tr = euler(*torso)
    tp = np.array(REST[TORSO], float) + at
    out = {TORSO: (tr, tp + tr @ (0, .375, 0)), HEAD: (euler(*neck), tp + tr @ REST[HEAD])}
    for k, a in zip((ARM_R, ARM_L), arms):
        out[k] = tr @ euler(*a), tp + tr @ REST[k]
    for k, a, up, sl in zip((LEG_R, LEG_L), legs, lift, slide):
        r = euler(*a)                                   # legs keep to the world, so feet stay flat under a leaning body
        hip = tp + tr @ REST[k] + (sl[0], 0, sl[1])
        foot = hip + r @ (0, -LEG, 0)
        out[k] = r, hip + (0, up - foot[1], 0)
    return out


def cycle(n, f):
    return [f(i / n * 2 * math.pi) for i in range(n)]


def walk(fwd, side, swing=36, bob=.045, lean=-4):
    """A step cycle travelling fwd/side (-1..1), right foot first."""
    def frame(t):
        s, c = math.sin(t), math.cos(t)
        a = swing * s
        legs = tuple((q * a * fwd, 0, q * a * side * .72) for q in (1, -1))
        up = (max(0, c) * .13, max(0, -c) * .13)
        return pose(torso=(lean * (fwd if fwd else .4), 7 * s * (fwd or .3), -3 * side), at=(0, bob * abs(c) - .01, 0), legs=legs, lift=up)
    return cycle(8, frame)


def crouch(fwd=0, side=0, down=.36):
    """Low on split legs; moving, they trade places."""
    def frame(t):
        s, c = math.sin(t), math.cos(t)
        if not (fwd or side):
            return pose(torso=(-13, 0, 0), at=(0, -down - .008 * s, .05), legs=((52, 0, 6), (-46, 0, -6)))
        a = 50 * s
        legs = tuple((q * a * fwd + (12 * q if side else 0), 0, q * a * side * .8) for q in (1, -1))
        return pose(torso=(-14, 5 * s * fwd, -3 * side), at=(0, -down + .02 * abs(c), .05), legs=legs, lift=(max(0, c) * .1, max(0, -c) * .1))
    return cycle(4 if not (fwd or side) else 8, frame)


CLIPS = {   # name: (frames, ticks a frame, loops, riding height)
    "idle": (cycle(4, lambda t: pose(torso=(-1, 0, 0), at=(0, -.006 + .006 * math.sin(t), 0), legs=((5, 0, 4), (-6, 0, -4)))), 10, 1, STAND),
    "walk_f": (walk(1, 0), 2, 1, STAND), "walk_b": (walk(-1, 0, 30), 2, 1, STAND), "walk_r": (walk(0, 1, 32), 2, 1, STAND), "walk_l": (walk(0, -1, 32), 2, 1, STAND),
    "crouch": (crouch(), 10, 1, CROUCH), "crouch_f": (crouch(1), 3, 1, CROUCH), "crouch_b": (crouch(-1), 3, 1, CROUCH), "crouch_r": (crouch(0, 1), 3, 1, CROUCH), "crouch_l": (crouch(0, -1), 3, 1, CROUCH),
    # take off: a dip, a knee driven up, then hanging in the air
    "jump": ([pose(torso=(-10, 0, 0), at=(0, -.12, 0), legs=((24, 0, 3), (-20, 0, -3))), pose(torso=(4, -6, 0), at=(0, .06, 0), legs=((46, 0, 4), (-22, 0, -4)), lift=(.30, .10)),
              pose(torso=(2, -4, 0), at=(0, .03, 0), legs=((38, 0, 5), (-26, 0, -5)), lift=(.24, .13))], 2, 0, STAND),
    "fall": (cycle(4, lambda t: pose(torso=(-3, 3 * math.sin(t), 0), at=(0, .02, 0), legs=((22 + 8 * math.sin(t), 0, 7), (-20 + 8 * math.sin(t), 0, -7)), lift=(.16, .1))), 3, 1, STAND),
    "land": ([pose(torso=(-12, 0, 0), at=(0, -.24, .02), legs=((40, 0, 7), (-34, 0, -7))), pose(torso=(-5, 0, 0), at=(0, -.1, 0), legs=((22, 0, 5), (-20, 0, -5))), pose(legs=((5, 0, 4), (-6, 0, -4)))], 2, 0, STAND),
    # shot: thrown back, flat on the floor
    "death": ([pose(torso=(8 + 82 * e, 0, 5 * e), at=(0, -.96 * e ** 1.6, .5 * e), legs=((70 * e, 0, 8 * e), (58 * e, 0, -12 * e)), lift=(.12 + .2 * math.sin(e * 3.1), .12 + .1 * math.sin(e * 3.1)), arms=((150 * e, 0, 30 * e), (120 * e, 0, -44 * e)), neck=(60 * e, 0, 0))
               for e in (.12, .35, .65, .92, 1.0)], 2, 0, STAND),
}
# the arms follow the body: how far it drops and leans in each stance
SHOULDER = {"stand": (0, 0), "crouch": (-.36 - .02, -.14)}
FIST = .65                        # down the arm from the shoulder


def aim(kind, pitch):
    """Arms and gun for a look pitch (+ = down), before the stance offset."""
    up = 90 - pitch
    in_r, in_l, off_r, off_l = {"rifle": (13, 40, (-.02, -.03, .05), (.12, -.05, -.16)), "pistol": (24, 24, (-.03, 0, -.02), (.03, 0, -.02)), "knife": (6, 0, (0, 0, 0), (0, 0, 0))}[kind]
    if kind == "knife":
        up_l, up = 14, 62 - pitch * .7
    else:
        up_l = up - (4 if kind == "rifle" else 0)
    r = {ARM_R: (rot("y", in_r) @ rot("x", up), np.add((.375, 1.5, 0), off_r)), ARM_L: (rot("y", -in_l) @ rot("x", up_l), np.add((-.375, 1.5, 0), off_l))}
    fist = r[ARM_R][1] + r[ARM_R][0] @ (0, -FIST, 0)
    tilt = -pitch if kind != "knife" else -pitch * .7 + 18
    r[GUN] = rot("x", tilt), fist
    return r


PITCHES = list(range(-80, 81, 10))


def matrix(k, r, at, ride, held=1.0):
    """The display's matrix, row by row, three rows. Part k is pushed 1024 * k
    blocks down for the shader to find (the head as 6, the gun as 7)."""
    m = r @ np.diag(SCALE[k] if k != GUN else (2 * GUN_SIZE,) * 3)
    push = 1024 * {HEAD: 6, GUN: 7}.get(k, k)
    t = (at[0], at[1] - ride - push, at[2])
    return [v for row in range(3) for v in (*m[row], t[row])]


def text(k, r, at, ride):
    return ",".join([str(k)] + [("%.3f" % v).rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < .0005 else ("%.3f" % v).rstrip("0").rstrip(".") for v in matrix(k, r, at, ride)])


def main():
    out = ["// Generated by tools/gen_clips.py; don't edit.\n"]
    out.append("/** Movement clips: \"ticks a frame,loops\", then a frame each, \"part,12 matrix numbers;...\". */\nfunction clipText(name: str): list[str] {")
    for name, (frames, step, loop, ride) in CLIPS.items():
        parts = (TORSO, LEG_R, LEG_L) if name != "death" else (HEAD, TORSO, ARM_R, ARM_L, LEG_R, LEG_L)
        rows = [f"{step},{loop}"] + [";".join(text(k, *f[k], ride) for k in parts) for f in frames]
        out.append(f'    if (name == "{name}") {{\n        return [\n' + "".join(f'            "{r}",\n' for r in rows) + "        ];\n    }")
    out.append("    return [];\n}\n")
    out.append("/** Names of the movement clips. */\nfunction clipNames(): list[str] {\n    return [" + ", ".join(f'"{n}"' for n in CLIPS) + "];\n}\n")
    out.append("/** Aim tables: head, arms and gun for look pitch -80, -70 ... 80, standing. */\nfunction aimText(kind: str): list[str] {")
    head = lambda p: [(HEAD, (rot("x", -max(-55, min(55, p))), (0, 1.5, 0)))]
    for kind in ("rifle", "pistol", "knife"):
        out.append(f'    if (kind == "{kind}") {{\n        return [\n' + "".join('            "' + ";".join(text(k, *v, STAND) for k, v in head(p) + sorted(aim(kind, p).items())) + '",\n' for p in PITCHES) + "        ];\n    }")
    out.append("    return [];\n}\n")
    dy, dz = SHOULDER["crouch"]
    out.append(f"/** How head, arms and gun move with the shoulders when crouched (x, y, z), riding height included. */\nfunction crouchArms(): vec {{\n    return vec(0, {dy + STAND - CROUCH:.3f}, {dz});\n}}\n")
    (ROOT / "src/generated").mkdir(parents=True, exist_ok=True)
    (ROOT / "src/generated/clips.tc").write_text("\n".join(out))
    print(len(CLIPS), "clips,", (ROOT / "src/generated/clips.tc").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
