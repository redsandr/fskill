#!/usr/bin/env python3
"""Render every README demo into assets/. Requires Pillow.

    python tools/demos/render_all.py
"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, render  # noqa: E402

DEMOS = {"hero": "demo-hero.gif", "versi": "demo-versions.gif", "askboss": "demo-askboss.gif", "kas": "demo.gif", "rapat": "demo-meeting.gif",
         "konteks": "demo-context.gif", "migrasi": "demo-terminal-migration.gif"}

if __name__ == "__main__":
    for module, name in DEMOS.items():
        m = importlib.import_module(module)
        size = (getattr(m, "W", 1120), getattr(m, "H", 630))
        path, n = render(m.frame, m.END, ROOT / "assets" / name, size=size)
        print(f"{path.name}: {n} frames, {path.stat().st_size // 1024} KB")
    alternatif = importlib.import_module("alternatif")
    for scene in alternatif.SCENES.values():
        path, n = render(alternatif.make_frame(scene, "id"), alternatif.END, ROOT / "assets" / f"{scene['file']}.gif")
        print(f"{path.name}: {n} frames, {path.stat().st_size // 1024} KB")
