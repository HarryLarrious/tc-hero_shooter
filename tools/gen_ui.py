#!/usr/bin/env python3
"""Interface and effect assets: the marker textures the shaders paint on, the
interface font, and blanks for the parts of the vanilla HUD the game replaces.
Run: python3 tools/gen_ui.py"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gen_weapons import write

ROOT = pathlib.Path(__file__).resolve().parent.parent
HS, MC = ROOT / "pack/assets/hs", ROOT / "pack/assets/minecraft"


def marker(alpha):
    a = np.zeros((16, 16, 4), np.uint8)
    y, x = np.mgrid[0:16, 0:16]
    a[..., 0], a[..., 1], a[..., 2], a[..., 3] = 8 + 15 * x, 8 + 15 * y, 254, alpha
    return Image.fromarray(a, "RGBA")


def cursor():
    a = Image.new("RGBA", (12, 16))
    rows = ["X", "XX", "XWX", "XWWX", "XWWWX", "XWWWWX", "XWWWWWX", "XWWWWWWX", "XWWWWWWWX", "XWWWWWXXXX", "XWWXWWX", "XWX XWWX", "XX  XWWX", "X    XWWX", "     XWWX", "      XX"]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != " ":
                a.putpixel((x, y), (255, 255, 255, 255) if c == "W" else (20, 24, 34, 255))
    return a


def main():
    font, item = HS / "textures/font", HS / "textures/item"
    font.mkdir(parents=True, exist_ok=True)
    marker(255).save(font / "quad.png")
    cursor().save(font / "cursor.png")
    for kind, name in ((1, "barrier"), (2, "smoke"), (3, "field"), (4, "fire")):
        marker(250 + kind).save(item / f"fx_{name}.png")
        # no mipmaps worth speaking of: the shader reads the exact texels
        face = {"uv": [0, 0, 16, 16], "texture": "#0"}
        if name == "barrier":
            els = [{"from": [0, 0, 7.99], "to": [16, 16, 8.01], "faces": {"north": face, "south": face}}]
        elif name == "smoke":
            els = [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {f: face for f in ("north", "south", "east", "west", "up", "down")}}]
        else:
            els = [{"from": [0, 8, 0], "to": [16, 8.02, 16], "faces": {"up": face, "down": face}}]
        write(HS / f"models/item/fx_{name}.json", {"textures": {"0": f"hs:item/fx_{name}", "particle": f"hs:item/fx_{name}"}, "elements": els})
        write(HS / f"items/fx_{name}.json", {"model": {"type": "minecraft:model", "model": f"hs:item/fx_{name}"}})
    # q: a quad 16 units square, its middle on the text's; c: the cursor, its tip there; people: portraits 128 tall
    prov = [{"type": "bitmap", "file": "hs:font/quad.png", "height": 16, "ascent": 12, "chars": ["q"]},
            {"type": "bitmap", "file": "hs:font/quad.png", "height": 256, "ascent": 128, "chars": ["w"]},
            {"type": "bitmap", "file": "hs:font/cursor.png", "height": 16, "ascent": 4, "chars": ["c"]}]
    for ch, who in zip("ABCDE", ("ember", "gale", "lumen", "nimbus", "rook")):
        prov.append({"type": "bitmap", "file": f"hs:font/{who}.png", "height": 112, "ascent": 60, "chars": [ch]})
    prov.append({"type": "space", "advances": {" ": 4, "~": 300, "_": -1}})
    write(HS / "font/ui.json", {"providers": prov})
    write(HS / "items/blank.json", {"model": {"type": "minecraft:empty"}})
    blank = Image.new("RGBA", (9, 9))
    base = MC / "textures/gui/sprites/hud"
    hearts = [f"heart/{k}{b}" for k in ("container", "container_hardcore", "full", "half", "hardcore_full", "hardcore_half", "absorbing_full", "absorbing_half") for b in ("", "_blinking")]
    for n in hearts + ["food_empty", "food_half", "food_full", "food_empty_hunger", "food_half_hunger", "food_full_hunger", "armor_empty", "armor_half", "armor_full", "experience_bar_background", "experience_bar_progress"]:
        p = base / f"{n}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        blank.save(p)
    bars = MC / "textures/gui/sprites/boss_bar"
    bars.mkdir(parents=True, exist_ok=True)
    for n in ("white_background", "white_progress"):
        Image.new("RGBA", (182, 5)).save(bars / f"{n}.png")
    from gen_weapons import W
    for z in sorted({w[11][0] for w in W if w[11]}):
        swap = [{"sampler_name": "In", "target": "minecraft:main", "bilinear": True}]
        write(HS / f"post_effect/zoom_{round(z * 100)}.json", {"targets": {"swap": {}}, "passes": [
            {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": "hs:post/zoom", "inputs": swap, "output": "swap", "uniforms": {"ZoomConfig": [{"name": "Zoom", "type": "float", "value": z}]}},
            {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": "minecraft:post/blit", "inputs": [{"sampler_name": "In", "target": "swap"}], "output": "minecraft:main",
             "uniforms": {"BlitConfig": [{"name": "ColorModulate", "type": "vec4", "value": [1.0, 1.0, 1.0, 1.0]}]}}]})
    print("ui assets written")


if __name__ == "__main__":
    main()
