"""A small z-buffered renderer, so models, skins and poses can be checked
without the game. Everything is a list of textured quads:
(corners 4x3, texture HxWx4 uint8, uv rect x0,y0,x1,y1 in texels), corners in
the order top-left, top-right, bottom-right, bottom-left of the texture."""
import math

import numpy as np
from PIL import Image

LIGHT = np.array([0.35, 0.85, 0.55]) / np.linalg.norm([0.35, 0.85, 0.55])


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


def box_faces(lo, hi):
    """The six faces of a box: name -> corners as seen from outside."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    return {
        "north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
        "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
        "west": [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
        "east": [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
        "up": [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        "down": [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
    }


def draw(quads, size, yaw=30, pitch=15, scale=None, centre=None, bg=(0, 0, 0, 0), ss=2):
    """An orthographic picture. yaw 0 looks at the north (-z) side."""
    w, h = size[0] * ss, size[1] * ss
    view = rot("x", pitch) @ rot("y", yaw)
    pts = np.array([q[0] for q in quads], float) @ view.T
    if centre is None:
        centre = (pts.reshape(-1, 3).min(0) + pts.reshape(-1, 3).max(0)) / 2
    else:
        centre = view @ np.array(centre, float)
    if scale is None:
        span = np.ptp(pts.reshape(-1, 3), axis=0)
        scale = min(size[0] * .92 / span[0], size[1] * .92 / span[1])
    k = scale * ss
    img = np.zeros((h, w, 4), float)
    img[:] = bg
    zb = np.full((h, w), np.inf)
    for (corners, tex, uv), p in zip(quads, pts):
        n = np.cross(p[1] - p[0], p[3] - p[0])
        if n[2] <= 1e-9:                  # seen from -z: facing away
            continue
        world = np.cross(np.subtract(corners[1], corners[0]), np.subtract(corners[3], corners[0]))
        shade = 0.62 + 0.38 * max(0.0, float(np.dot(-world / (np.linalg.norm(world) or 1), LIGHT * [1, 1, -1])))
        sx = w / 2 - (p[:, 0] - centre[0]) * k
        sy = h / 2 - (p[:, 1] - centre[1]) * k
        x0, x1 = max(0, int(sx.min())), min(w - 1, int(sx.max()) + 1)
        y0, y1 = max(0, int(sy.min())), min(h - 1, int(sy.max()) + 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        e1 = np.array([sx[1] - sx[0], sy[1] - sy[0]])
        e2 = np.array([sx[3] - sx[0], sy[3] - sy[0]])
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9:
            continue
        dx, dy = gx - sx[0], gy - sy[0]
        a = (dx * e2[1] - dy * e2[0]) / det
        b = (dy * e1[0] - dx * e1[1]) / det
        on = (a >= 0) & (a <= 1) & (b >= 0) & (b <= 1)
        z = p[0, 2] + a * (p[1, 2] - p[0, 2]) + b * (p[3, 2] - p[0, 2])
        u = np.clip((uv[0] + a * (uv[2] - uv[0])), min(uv[0], uv[2]), max(uv[0], uv[2]) - 1e-3).astype(int)
        v = np.clip((uv[1] + b * (uv[3] - uv[1])), min(uv[1], uv[3]), max(uv[1], uv[3]) - 1e-3).astype(int)
        c = tex[np.clip(v, 0, tex.shape[0] - 1), np.clip(u, 0, tex.shape[1] - 1)]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        on &= (z < sub) & (c[..., 3] > 25)
        sub[on] = z[on]
        px = img[y0:y1 + 1, x0:x1 + 1]
        px[on, :3] = c[on][:, :3] * shade
        px[on, 3] = 255
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    return im.resize(size, Image.LANCZOS) if ss > 1 else im
