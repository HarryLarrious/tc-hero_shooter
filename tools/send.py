#!/usr/bin/env python3
"""Send the code to the plot, only what changed since the last send (all of it
with --all), and take away what the source no longer has. Remembers what is on
the plot in build/sent.json. Needs the Terracotta client mod and its scripts."""
import asyncio
import base64
import gzip
import hashlib
import importlib.util
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = pathlib.Path(os.environ.get("TC_SCRIPTS", "~/.claude/skills/terracotta/scripts")).expanduser()
STATE = ROOT / "build/sent.json"


def main():
    r = subprocess.run([SCRIPTS / "tc-check.sh", "--templates", ROOT], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    now = {}
    for t in r.stdout.split():
        b = json.loads(gzip.decompress(base64.b64decode(t)))["blocks"][0]
        now[f'{b["block"]}:{b.get("data") or b.get("action")}'] = t
    mark = {k: hashlib.sha1(gzip.decompress(base64.b64decode(t))).hexdigest() for k, t in now.items()}
    old = json.loads(STATE.read_text()) if STATE.exists() and "--all" not in sys.argv else {}
    send = [t for k, t in now.items() if old.get(k) != mark[k]]
    gone = [k.split(":", 1)[1] for k in old if k not in now and k.startswith("func:")]
    if not send and not gone:
        print("nothing changed")
        return
    spec = importlib.util.spec_from_file_location("tc_send", SCRIPTS / "tc-send.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    code = asyncio.run(mod.send(send, gone))
    if code == 0:
        STATE.parent.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(mark))
        print(f"{len(send)} of {len(now)} templates sent")
    sys.exit(code)


if __name__ == "__main__":
    main()
