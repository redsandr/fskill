#!/usr/bin/env python3
"""Render every README demo into assets/, several at a time. Requires Pillow.

    python tools/demos/render_all.py
"""
import importlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from alternatif import SCENES, render_scene  # noqa: E402
from common import ROOT, render  # noqa: E402

DEMOS = {"mulai": "demo-start.gif", "hero": "demo-hero.gif", "versi": "demo-versions.gif",
         "askboss": "demo-askboss.gif", "kas": "demo.gif", "rapat": "demo-meeting.gif", "konteks": "demo-context.gif", "migrasi": "demo-terminal-migration.gif"}


def one(name):
    if name in SCENES:
        path, n = render_scene(name, ROOT / "assets")
    else:
        m = importlib.import_module(name)
        path, n = render(m.frame, m.END, ROOT / "assets" / DEMOS[name])
    return f"{path.name}: {n} frames, {path.stat().st_size // 1024} KB"


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        for line in pool.map(one, [*DEMOS, *SCENES]):
            print(line)
