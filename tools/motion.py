"""A small motion toolkit for the README demos: eased timing, colour blending, typing and smooth scroll.

Every demo is a pure function of time: draw(t) -> image. Motion comes from easing curves and from
blending colours toward the flat background instead of alpha layers, which keeps rendering fast and
the GIF palette clean. Requires Pillow.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]

INK = "#121513"
INK_2 = "#1b201d"
PAPER = "#f4f2e8"
CREAM = "#e9ebe0"
LIME = "#e1f998"
OLIVE = "#7d8b5f"
TERRA = "#c98b75"
MUTED = "#8c968a"
DIM = "#4a5048"
LINE = "#c9cfc2"

_FONT_DIRS = [Path.home() / "AppData/Local/Microsoft/Windows/Fonts", Path("C:/Windows/Fonts"),
              Path("/usr/share/fonts/truetype/dejavu"), Path("/Library/Fonts")]
_FAMILIES = {
    "sans": ["Inter_18pt-Regular.ttf", "segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf"],
    "medium": ["Inter_18pt-Medium.ttf", "segoeuisb.ttf", "segoeui.ttf", "DejaVuSans.ttf"],
    "bold": ["Inter_18pt-SemiBold.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"],
    "mono": ["consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"],
    "mono_bold": ["consolab.ttf", "DejaVuSansMono-Bold.ttf", "Menlo.ttc"],
    "serif": ["georgiai.ttf", "DejaVuSerif-Italic.ttf", "Georgia Italic.ttf"],
}
_cache = {}


def font(family, size):
    key = (family, size)
    if key not in _cache:
        for name in _FAMILIES[family]:
            for d in _FONT_DIRS:
                if (d / name).exists():
                    _cache[key] = ImageFont.truetype(str(d / name), size)
                    break
            if key in _cache:
                break
        else:
            _cache[key] = ImageFont.load_default()
    return _cache[key]


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def progress(t, start, dur, curve=ease_out):
    """0 before start, eased 0..1 over dur, 1 after."""
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return curve((t - start) / dur)


def rgb(c):
    if isinstance(c, tuple):
        return c
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    """Blend colour a toward b by k (0 keeps a)."""
    a, b, k = rgb(a), rgb(b), clamp(k)
    return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))


def lerp(a, b, k):
    return a + (b - a) * clamp(k)


def wrap(text, fnt, width):
    """Split text into lines that fit width pixels."""
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = f"{cur} {w}" if cur else w
        if fnt.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _shared_palette(draw_frame, seconds, size, colors):
    """One palette for the whole GIF, learnt from frames sampled across it, so frames can store only what changed."""
    samples = []
    t = 0.0
    while t < seconds:
        img = Image.new("RGB", size, INK)
        draw_frame(t, img, ImageDraw.Draw(img))
        samples.append(img.resize((size[0] // 4, size[1] // 4), Image.Resampling.NEAREST))
        t += 0.35
    cols = 10
    rows = -(-len(samples) // cols)
    w, h = samples[0].size
    mosaic = Image.new("RGB", (w * cols, h * rows), INK)
    for i, s in enumerate(samples):
        mosaic.paste(s, ((i % cols) * w, (i // cols) * h))
    return mosaic.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)


def render(draw_frame, seconds, path, fps=20, size=(1120, 630), colors=200):
    """Render draw_frame(t, image, draw) for every frame, merge identical frames, save as a GIF."""
    palette = _shared_palette(draw_frame, seconds, size, colors)
    frames, durations, last = [], [], None
    step = 1000 // fps
    for i in range(int(seconds * fps)):
        t = i / fps
        img = Image.new("RGB", size, INK)
        draw_frame(t, img, ImageDraw.Draw(img))
        q = img.quantize(palette=palette, dither=Image.Dither.NONE)
        raw = q.tobytes()
        if raw == last:
            durations[-1] += step
            continue
        last = raw
        frames.append(q)
        durations.append(step)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True,
                   disposal=1)
    return path, len(frames)
