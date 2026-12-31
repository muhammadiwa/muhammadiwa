#!/usr/bin/env python3
"""v7: reference image as full base layer; only real-data zones patched.
Everything outside patch zones is pixel-identical to the reference.
Data exceptions: language %, muse-lab/LERIVO descriptions, year 2026."""
import base64, io, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REF = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1216, 1696
INK = (32, 30, 28); MUT = (108, 102, 92); COB = (11, 63, 168); COR = (255, 74, 31)
LIN = (205, 198, 184)
LANGS = [("Python",37.4,COB),("JavaScript",24.5,COR),("HTML",8.7,(25,25,25)),
         ("Blade",8.4,(194,59,46)),("TypeScript",7.2,(59,111,212)),("CSS",4.3,(124,115,150))]
S = 3  # supersample for text
FR = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FM = "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf"
FB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FSB = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"
rng = np.random.default_rng(7)

base = Image.open(REF).convert("RGB")
assert base.size == (W, H), base.size
img = base.copy()

def paper_patch(box):
    """Replace box with local paper colour + grain, feathered edges."""
    x0, y0, x1, y1 = box
    # local paper colour: median of bright border pixels
    samples = []
    for x in range(x0, x1, 5):
        samples += [base.getpixel((x, max(0, y0-4))), base.getpixel((x, min(H-1, y1+4)))]
    for y in range(y0, y1, 5):
        samples += [base.getpixel((max(0, x0-4), y)), base.getpixel((min(W-1, x1+4), y))]
    bright = [s for s in samples if sum(s) > 640] or samples
    col = np.median(np.array(bright), axis=0)
    w, h = x1-x0, y1-y0
    arr = np.tile(col, (h, w, 1)).astype(float)
    # gentle vertical gradient matching paper light falloff
    arr += np.linspace(1.5, -1.5, h)[:, None, None]
    arr += rng.normal(0, 1.7, (h, w, 1))          # grain
    arr += rng.normal(0, 0.8, (h, w, 3))
    patch = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask); md.rectangle([3, 3, w-4, h-4], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(2.2))
    img.paste(patch, (x0, y0), mask)

# supersampled drawing layer
layer = Image.new("RGBA", (W*S, H*S), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
def font(path, size): return ImageFont.truetype(path, int(size*S))
def text(x, y, s, size=17, fill=INK, path=FR, anchor="la", tracking=0):
    f = font(path, size)
    if tracking:
        widths = [d.textlength(c, font=f) for c in s]
        total = sum(widths) + tracking*S*(len(s)-1)
        cx = x*S - (total if anchor == "ra" else total/2 if anchor == "ma" else 0)
        for c, cw in zip(s, widths):
            d.text((cx, y*S), c, font=f, fill=fill+(255,), anchor="la")
            cx += cw + tracking*S
        return total/S
    d.text((x*S, y*S), s, font=f, fill=fill+(255,), anchor=anchor)
    return d.textlength(s, font=f)/S
def rect(box, **kw):
    d.rounded_rectangle([v*S for v in box], radius=kw.pop("r", 0)*S, **kw)
def line(box, fill=LIN, w=1.2):
    d.line([v*S for v in box], fill=fill+(255,), width=int(w*S))
def ellipse(box, **kw):
    d.ellipse([v*S for v in box], **kw)

# ---------- 1. year tokens (digit zones only) ----------
paper_patch((240, 40, 548, 80))
text(262, 46, "PROFILE  —  2026  /  VOL. 01", 19, INK, FSB, tracking=2.4)
paper_patch((1156, 620, 1206, 724))
tmp = Image.new("RGBA", (90*S, 30*S), (0,0,0,0)); td = ImageDraw.Draw(tmp)
td.text((2*S, 4*S), "2026", font=font(FM, 16.5), fill=INK+(255,))
rot = tmp.rotate(-90, expand=True)
layer.alpha_composite(rot, (1166*S, 634*S))
paper_patch((505, 1120, 708, 1152))
text(702, 1127, "PROJECTS / 2023 — 2026", 14.5, MUT, FR, "ra", tracking=1.2)
paper_patch((578, 1428, 666, 1462))
text(660, 1436, "2026 — SOON", 15, INK, FR, "ra", tracking=0)
paper_patch((42, 1648, 478, 1684))
text(54, 1657, "© 2026 MUHAMMAD IWA — BUILT WITH INTENT IN JAKARTA", 14.5, MUT, FR, tracking=1.0)
paper_patch((998, 1594, 1170, 1624))
text(1162, 1600, "GH / MIWA / 2026 / IDN", 13.5, MUT, FR, "ra", tracking=0.8)

# ---------- 2. muse-lab real description + chips ----------
paper_patch((136, 1222, 472, 1308))
text(138, 1226, "Multi-agent platform — agents, rooms,", 17)
text(138, 1252, "MCP tools, approvals.", 17)
x = 138
for chip in ["Go", "React", "TypeScript", "PostgreSQL", "MCP"]:
    f = font(FR, 11.5); wch = 24 + d.textlength(chip, font=f)/S
    rect([x, 1280, x+wch, 1306], r=5, outline=LIN+(255,), width=int(1.1*S),
         fill=(252, 248, 240, 160))
    ellipse([x+8, 1290, x+15, 1297], fill=COR+(255,))
    text(x+19, 1287, chip, 11.5)
    x += wch + 6

# ---------- 3. LERIVO real description (chips untouched) ----------
paper_patch((136, 1390, 505, 1446))
text(138, 1396, "Private in development — speaking-first", 17)
text(138, 1422, "English learning with realtime AI voice.", 17)

# ---------- 4. languages real data, reference presentation ----------
paper_patch((1010, 1118, 1170, 1152))
text(1162, 1126, "BY BYTES · PUBLIC REPOS", 13.5, MUT, FR, "ra", tracking=1.2)
paper_patch((740, 1156, 1182, 1484))
bx, bw, by, bh = 752, 410, 1176, 50
total = sum(v for _, v, _ in LANGS); cx = bx
bar = Image.new("RGBA", (bw*S, bh*S), (0,0,0,0)); bd = ImageDraw.Draw(bar)
for name, val, c in LANGS:
    seg = bw*val/total
    bd.rectangle([(cx-bx)*S, 0, (cx-bx+seg)*S, bh*S], fill=c+(255,)); cx += seg
mask = Image.new("L", (bw*S, bh*S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw*S, bh*S], 10*S, fill=255)
layer.alpha_composite(Image.composite(bar, Image.new("RGBA", bar.size, (0,0,0,0)), mask),
                      (bx*S, by*S))
text(752, 1238, "Python 37.4%", 16)
text(918, 1238, "JavaScript 24.5%", 16)
text(1162, 1238, "HTML 8.7%", 16, INK, FR, "ra")
ly = 1272
for name, val, c in LANGS:
    ellipse([754, ly+4, 770, ly+20], fill=c+(255,))
    text(786, ly, name, 18)
    text(1162, ly, f"{val:.1f}%", 18, INK, FR, "ra")
    ly += 25
line([752, ly+4, 1162, ly+4])
text(752, ly+12, "Core stack: Go & TypeScript for agents,", 15.5, MUT)
text(752, ly+36, "Python for tooling, React Native for mobile.", 15.5, MUT)

layer = layer.resize((W, H), Image.LANCZOS)
img.paste(layer, (0, 0), layer)
img.save(os.path.join(OUT, "hero-v7.png"))

# ---------- SVG wrapper + subtle animation overlays (rest state = reference) ----------
buf = io.BytesIO(); img.save(buf, "PNG", optimize=True)
uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
@keyframes pulse{{0%{{r:9;opacity:.55}}100%{{r:24;opacity:0}}}}
@keyframes shine{{0%{{transform:translateX(-160px)}}55%,100%{{transform:translateX(560px)}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.pulse{{animation:pulse 2.2s ease-out infinite}}
.shine{{animation:shine 5s ease-in-out infinite}}
.spin{{transform-origin:126px 430px;animation:spin 40s linear infinite}}
</style>
<image href="{uri}" width="{W}" height="{H}"/>
<circle class="pulse" cx="84" cy="837" r="9" fill="none" stroke="#22c55e" stroke-width="2"/>
<clipPath id="bar"><rect x="752" y="1176" width="410" height="50" rx="10"/></clipPath>
<g clip-path="url(#bar)"><rect class="shine" x="700" y="1176" width="70" height="50"
 fill="#ffffff" opacity="0.14" transform="skewX(-18)"/></g>
<circle class="spin" cx="126" cy="430" r="97" fill="none" stroke="#ff4a1f"
 stroke-width="1.4" stroke-dasharray="3 9" opacity="0.35"/>
</svg>'''
open(os.path.join(OUT, "hero-v7.svg"), "w").write(svg)
open(os.path.join(OUT, "README-v7.md"), "w").write(
    "# Muhammad Iwa\n\n![profile](hero-v7.svg)\n\n"
    "- muse-lab: https://github.com/muhammadiwa/muse-lab\n"
    "- LERIVO — private, in development\n"
    "- LinkedIn: https://linkedin.com/in/muhammadiwa\n"
    "- Website: https://muhammadiwa.my.id\n")
print("ok png", os.path.getsize(os.path.join(OUT, "hero-v7.png")),
      "svg", os.path.getsize(os.path.join(OUT, "hero-v7.svg")))
