#!/usr/bin/env python3
"""Check and build the resource pack.

    python3 tools/build_pack.py             check, then build/zephyr-<hash>.zip
    python3 tools/build_pack.py --publish   also put the zip on the pack-dist branch,
                                            push it and point src/game/pack.tc at it

The check parses every json, looks for bad file names, and compiles every shader
with glslc under the define sets the 26.3 client uses. The zip's name has a hash
of its contents: clients and DiamondFire's proxy keep a pack by its URL, so a
changed pack must have a new one."""
import concurrent.futures
import hashlib
import io
import itertools
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK = ROOT / "pack"
REPO = "HarryLarrious/tc-hero_shooter"
OIT = {"OIT": "", "OIT_WAVELET_RANK": "2", "OIT_COEFF_COUNT": "8", "OIT_COEFF_ATTACHMENT_COUNT": "2"}
STAGES = [{}, {**OIT, "OIT_ALPHA_ONLY": "", "OIT_DEPTH_BOUNDS": ""}, {**OIT, "OIT_ALPHA_ONLY": "", "OIT_TRANSMITTANCE": ""}, {**OIT, "OIT_ACCUMULATE": ""}]
FLAGS = {"text": ["IS_GUI", "IS_SEE_THROUGH", "IS_GRAYSCALE"], "item": ["GLINT", "GLINT_SPECIAL"], "entity": ["NO_OVERLAY", "EMISSIVE", "PER_FACE_LIGHTING", "NO_CARDINAL_LIGHTING"]}


def files():
    return sorted(p for p in PACK.rglob("*") if p.is_file())


def vanilla():
    for p in (os.environ.get("MC_VANILLA"), "~/Projects/mcp_servers/minecraft-source/store/26.3/resources/assets/minecraft/shaders/include"):
        if p and pathlib.Path(p).expanduser().is_dir():
            return pathlib.Path(p).expanduser()
    sys.exit("set MC_VANILLA to the 26.3 client's assets/minecraft/shaders/include")


def check():
    bad = []
    for p in files():
        rel = p.relative_to(PACK).as_posix()
        if not re.fullmatch(r"[a-z0-9_./-]+", rel):
            bad.append(f"{rel}: bad name")
        if p.suffix in (".json", ".mcmeta"):
            try:
                json.loads(p.read_text())
            except ValueError as e:
                bad.append(f"{rel}: {e}")
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        fix = lambda s: re.sub(r"#include <([a-z0-9_.-]+):", r"#include <\1/", s)
        for ns, src in (("minecraft", vanilla()), ("hs", PACK / "assets/hs/shaders/include")):
            for p in src.rglob("*.glsl"):
                out = t / ns / p.relative_to(src)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(fix(p.read_text()))
        jobs = []
        for p in sorted((PACK / "assets/minecraft/shaders/core").iterdir()) + sorted((PACK / "assets/hs/shaders/post").iterdir()):
            src = t / p.name
            src.write_text(fix(p.read_text()))
            flags = FLAGS.get(p.stem, [])
            for n in range(len(flags) + 1):
                for on in itertools.combinations(flags, n):
                    for st, cut in itertools.product(STAGES, (None, "0.1")):
                        d = {**{f: "" for f in on}, **st, "RENDERPEARL_DEPTH_IS_ZERO_TO_ONE": ""}
                        if cut:
                            d["ALPHA_CUTOUT"] = cut
                        jobs.append((p, src, d))

        def run(job):
            p, src, d = job
            r = subprocess.run(["glslc", "-fshader-stage=" + ("vert" if p.suffix == ".vsh" else "frag"), "--target-env=vulkan1.2", "-fauto-bind-uniforms", "-O0", "-I", str(t),
                                *(f"-D{k}={v}" if v else f"-D{k}" for k, v in d.items()), str(src), "-o", os.devnull], capture_output=True, text=True)
            return (p.name, len(d), " ".join(d), r.stderr.strip()) if r.returncode else None
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
            fails = [f for f in pool.map(run, jobs) if f]
        seen = set()
        for name, _, d, err in sorted(fails, key=lambda f: (f[0], f[1])):
            if name not in seen:
                seen.add(name)
                bad.append(f"{name} fails with {d}\n{err[:1500]}")
        print(f"{len(files())} files, {len(jobs)} shader variants, {len(bad)} problems")
    if bad:
        sys.exit("\n".join(bad))


def build():
    h = hashlib.sha1()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files():
            rel, data = p.relative_to(PACK).as_posix(), p.read_bytes()
            h.update(rel.encode() + b"\0" + data)
            i = zipfile.ZipInfo(rel, (1980, 1, 1, 0, 0, 0))
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(i, data)
    out = ROOT / f"build/zephyr-{h.hexdigest()[:12]}.zip"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(buf.getvalue())
    print(out.relative_to(ROOT), len(buf.getvalue()), "bytes")
    return out


def git(*a, **k):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, **k)
    if r.returncode and k.get("check") is not False:
        sys.exit(f"git {a[0]}: {r.stderr.decode()}")
    return r.stdout.decode().strip()


def publish(z):
    subprocess.run(["git", "fetch", "-q", "origin", "pack-dist"], cwd=ROOT, capture_output=True)
    parent = subprocess.run(["git", "rev-parse", "-q", "--verify", "origin/pack-dist"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory() as t:
        env = {**os.environ, "GIT_INDEX_FILE": t + "/index"}
        git("read-tree", parent or "--empty", env=env)
        git("update-index", "--add", "--cacheinfo", f"100644,{git('hash-object', '-w', str(z))},{z.name}", env=env)
        tree = git("write-tree", env=env)
    if not parent or git("rev-parse", f"{parent}^{{tree}}") != tree:
        c = git("commit-tree", tree, "-m", f"Pack {z.name}", *(["-p", parent] if parent else []))
        git("push", "-q", "origin", f"{c}:refs/heads/pack-dist")
    url = f"https://raw.githubusercontent.com/{REPO}/pack-dist/{z.name}"
    f = ROOT / "src/game/pack.tc"
    if f.exists():
        f.write_text(re.sub(r'return "https://raw[^"]*";', f'return "{url}";', f.read_text()))
    print(url)


if __name__ == "__main__":
    check()
    zipped = build()
    if "--publish" in sys.argv:
        publish(zipped)
