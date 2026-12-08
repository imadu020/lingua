#!/usr/bin/env python3
"""LINGUA — brand assets: logo.svg, favicon set, OG image.
The mark is the site motif: a point of light (gold core + one ring).
Colour: #FFC400 on near-black #05070A. Run: python3 tools/make_assets.py"""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "img")
os.makedirs(IMG, exist_ok=True)
GOLD = (255, 196, 0)
INK = (5, 7, 10)

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#05070A"/><circle cx="32" cy="32" r="16" fill="none" stroke="#FFC400" stroke-width="3.5"/><circle cx="32" cy="32" r="7" fill="#FFC400"/><circle cx="47" cy="17" r="2.6" fill="#FFC400"/></svg>
"""
with open(os.path.join(IMG, "logo.svg"), "w") as f:
    f.write(LOGO_SVG)
with open(os.path.join(IMG, "favicon.svg"), "w") as f:
    f.write(LOGO_SVG)

def mark(size):
    """Render the tile mark at `size` px with supersampling."""
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = int(S * 14 / 64)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=INK + (255,))
    cx = cy = S / 2
    ring_r = S * 16 / 64
    d.ellipse([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
              outline=GOLD + (255,), width=max(2, int(S * 3.5 / 64)))
    cr = S * 7 / 64
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=GOLD + (255,))
    sx, sy, sr = S * 47 / 64, S * 17 / 64, S * 2.6 / 64
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=GOLD + (255,))
    return im.resize((size, size), Image.LANCZOS)

mark(512).save(os.path.join(IMG, "icon-512.png"))
mark(192).save(os.path.join(IMG, "icon-192.png"))
mark(180).save(os.path.join(IMG, "apple-touch-icon.png"))
mark(48).save(os.path.join(IMG, "favicon-48.png"))
mark(32).save(os.path.join(IMG, "favicon-32.png"))
mark(16).save(os.path.join(IMG, "favicon-16.png"))
mark(256).save(os.path.join(IMG, "favicon.ico"),
               sizes=[(16, 16), (32, 32), (48, 48)])

# ---------- OG image: the dotted night globe, drawn from real land data ----------
W, H = 1200, 630
og = Image.new("RGB", (W, H), INK)
d = ImageDraw.Draw(og)
land = json.load(open(os.path.join(ROOT, "assets", "data", "land.json")))
idx = json.load(open(os.path.join(ROOT, "assets", "data", "index.json")))["rows"]
random.seed(42)

def project(lon, lat, clon, cx, cy, R):
    la, lo = math.radians(lat), math.radians(lon - clon)
    cl = math.cos(math.radians(8))
    x = math.cos(la) * math.sin(lo)
    y = math.sin(la) * cl - math.cos(la) * math.cos(lo) * math.sin(math.radians(8))
    vis = math.cos(la) * math.cos(lo)
    if vis < 0.02:
        return None
    return (cx + R * x, cy - R * y, vis)

cx, cy, R = 880, 315, 265
for lon, lat in land:
    p = project(lon, lat, 10, cx, cy, R)
    if p:
        b = int(38 + 60 * p[2])
        d.ellipse([p[0] - 1.6, p[1] - 1.6, p[0] + 1.6, p[1] + 1.6],
                  fill=(b, int(b * 1.15), int(b * 1.5)))
lit = [r for r in idx if r[3] is not None]
random.shuffle(lit)
for r in lit[:900]:
    p = project(r[4], r[3], 10, cx, cy, R)
    if p:
        s = 2.6 if r[8] and r[8] > 1000000 else 1.7
        d.ellipse([p[0] - s, p[1] - s, p[0] + s, p[1] + s], fill=GOLD)

def font(sz, bold=True):
    p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
         else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(p, sz)

d.ellipse([78, 118, 92, 132], fill=GOLD)
d.text((110, 96), "LINGUA", font=font(64), fill=(245, 247, 250))
d.text((80, 190), "Hear the Earth speak.", font=font(44), fill=GOLD)
d.text((80, 262), "Every language on Earth — one living atlas.", font=font(27, False),
       fill=(198, 206, 216))
d.text((80, 540), "Data: Glottolog 5.4 (CC BY 4.0) · Wikidata (CC0)", font=font(20, False),
       fill=(120, 130, 145))
og.save(os.path.join(ROOT, "assets", "og.png"))
print("assets written to", IMG, "+ og.png")
