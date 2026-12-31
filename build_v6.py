#!/usr/bin/env python3
"""v6: portrait+logo extracted from reference image; layout redrawn to reference coords.
Also builds static corrected whole-reference hero. Data real; year 2026."""
import base64, io, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REF = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1216, 1744
IVORY = (247, 242, 232)
INK = "#191919"; COBALT = "#0b3fa8"; CORAL = "#ff4a1f"; MUTED = "#5c574d"
LINE = "#c9c2b2"; GREEN = "#22c55e"
SERIF = "'Playfair Display','Noto Serif Display',Georgia,'Times New Roman',serif"
SANS = "'Inter','Noto Sans',Helvetica,Arial,sans-serif"
LANGS = [("Python",37.4,COBALT),("JavaScript",24.5,CORAL),("HTML",8.7,"#191919"),
         ("Blade",8.4,"#c23b2e"),("TypeScript",7.2,"#3b6fd4"),("CSS",4.3,"#7c7396")]
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_SANS_M = "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf"

ref = Image.open(REF).convert("RGB")

def paper_mask(crop, thresh=26, soft=46):
    """Make near-paper pixels transparent so extracted art blends into ivory canvas."""
    crop = crop.convert("RGBA")
    px = crop.load()
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = px[x, y]
            d = max(abs(r-IVORY[0]), abs(g-IVORY[1]), abs(b-IVORY[2]))
            if d <= thresh:
                px[x, y] = (r, g, b, 0)
            elif d < soft:
                px[x, y] = (r, g, b, int(255*(d-thresh)/(soft-thresh)))
    return crop

# ---- extract portrait region (circle, coral ellipse, halftone, FIG caption) ----
PX0, PY0, PX1, PY1 = 628, 138, 1216, 932
portrait = ref.crop((PX0, PY0, PX1, PY1)).copy()
pd = ImageDraw.Draw(portrait)
# erase IDN coordinate text (redrawn in SVG) top strip right
pd.rectangle([330, 0, portrait.width, 26], fill=IVORY)
# erase vertical-text year segment "2025" (redrawn rotated in SVG)
pd.rectangle([536, 476, 588, 572], fill=IVORY)
portrait = paper_mask(portrait)
portrait.save(os.path.join(OUT, "portrait-ref.png"))

# ---- extract GitHub logo+wordmark ----
logo = paper_mask(ref.crop((36, 30, 206, 96)))
logo.save(os.path.join(OUT, "logo-ref.png"))

# ---- extract name typography + badge from reference (natural, no textLength) ----
name1 = paper_mask(ref.crop((40, 138, 768, 340)))
name1.save(os.path.join(OUT, "name-muhammad-ref.png"))
name2 = paper_mask(ref.crop((225, 340, 700, 648)))
name2.save(os.path.join(OUT, "name-iwa-ref.png"))
badge = paper_mask(ref.crop((30, 335, 222, 525)))
badge.save(os.path.join(OUT, "badge-ref.png"))

def datauri(im):
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

# ================= static corrected whole-reference hero =================
st = ref.copy()
sd = ImageDraw.Draw(st)
def patch(box):
    x0, y0, x1, y1 = box
    # sample local paper from border pixels
    samples = []
    for x in range(x0, x1, 7):
        samples.append(ref.getpixel((x, max(0, y0-3)))); samples.append(ref.getpixel((x, min(H-1, y1+3))))
    col = tuple(sorted(s[i] for s in samples)[len(samples)//2] for i in range(3))
    sd.rectangle(box, fill=(248,243,234))
    return col
def F(path, size): return ImageFont.truetype(path, size)
def txt(x, y, s, size=19, bold=False, fill=(25,25,25), anchor="la", med=False):
    sd.text((x, y), s, font=F(FONT_SANS_B if bold else FONT_SANS_M if med else FONT_SANS, size),
            fill=fill, anchor=anchor)
COB = (11, 63, 168); COR = (255, 74, 31); MUT = (92, 87, 77); LIN = (201, 194, 178)

# years 2025 -> 2026 (small patches, redrawn)
patch((248, 44, 545, 76)); txt(262, 47, "PROFILE  —  2026  /  VOL. 01", 19, med=True)
patch((1162, 622, 1206, 714))
tmp = Image.new("RGBA", (90, 26), (0,0,0,0)); td = ImageDraw.Draw(tmp)
td.text((2, 2), "2026", font=F(FONT_SANS, 17), fill=(25,25,25))
st.paste(tmp.rotate(-90, expand=True), (1172, 632), tmp.rotate(-90, expand=True))
sd = ImageDraw.Draw(st)
patch((516, 1128, 706, 1152)); txt(700, 1131, "PROJECTS / 2023 — 2026", 15, fill=MUT, anchor="ra")
patch((556, 1430, 706, 1462)); txt(700, 1434, "2026 — SOON", 16, anchor="ra")
patch((42, 1648, 475, 1678)); txt(54, 1652, "© 2026 MUHAMMAD IWA — BUILT WITH INTENT IN JAKARTA", 15, fill=MUT)
patch((1000, 1594, 1170, 1626)); txt(1162, 1598, "GH / MIWA / 2026 / IDN", 14, fill=MUT, anchor="ra")

# muse-lab description + chips (real)
patch((138, 1218, 540, 1320))
txt(150, 1224, "Multi-agent platform — agents, rooms,", 19)
txt(150, 1250, "MCP tools, approvals.", 19)
x = 150
for chip in ["Go", "React", "TypeScript", "PostgreSQL", "MCP"]:
    wch = 28 + int(sd.textlength(chip, font=F(FONT_SANS, 13)))
    sd.rounded_rectangle([x, 1282, x+wch, 1310], 5, outline=LIN, width=1)
    sd.ellipse([x+9, 1292, x+17, 1300], fill=COR)
    txt(x+22, 1288, chip, 13)
    x += wch + 6
patch((562, 1218, 706, 1302)); txt(700, 1222, "OPEN SOURCE", 14, fill=MUT, anchor="ra"); txt(700, 1248, "github.com/muhammadiwa/muse-lab", 15, anchor="ra"); txt(700, 1274, "2026 — ONGOING", 16, anchor="ra")
# LERIVO description (real)
patch((138, 1390, 540, 1446))
txt(150, 1396, "Private in development — speaking-first", 19)
txt(150, 1422, "English learning with realtime AI voice.", 19)
# languages block (real data, reference presentation)
patch((744, 1158, 1170, 1480))
txt(752, 1128, "", 15)  # noop keep header from ref
bx, bw, by, bh = 752, 410, 1176, 50
total = sum(v for _, v, _ in LANGS); cx = bx
bar = Image.new("RGBA", (bw, bh), (0,0,0,0)); bd = ImageDraw.Draw(bar)
for name, val, c in LANGS:
    seg = bw*val/total
    rgb = tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
    bd.rectangle([cx-bx, 0, cx-bx+seg, bh], fill=rgb+(255,)); cx += seg
mask = Image.new("L", (bw, bh), 0); ImageDraw.Draw(mask).rounded_rectangle([0,0,bw,bh], 10, fill=255)
st.paste(bar, (bx, by), mask); sd = ImageDraw.Draw(st)
txt(752, 1236, "Python 37.4%", 16)
txt(918, 1236, "JavaScript 24.5%", 16)
txt(1162, 1236, "HTML 8.7%", 16, anchor="ra")
ly = 1274
for name, val, c in LANGS:
    rgb = tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
    sd.ellipse([754, ly+4, 770, ly+20], fill=rgb)
    txt(786, ly, name, 19); txt(1162, ly, f"{val:.1f}%", 19, anchor="ra")
    ly += 26
sd.line([752, ly+2, 1162, ly+2], fill=LIN, width=1)
txt(752, ly+12, "Core stack: Go & TypeScript for agents,", 16, fill=MUT)
txt(752, ly+38, "Python for tooling, React Native for mobile.", 16, fill=MUT)
st.save(os.path.join(OUT, "hero-static-corrected.png"))

# ================= v5 SVG =================
e = []
e.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
e.append(f'''<style>.serif{{font-family:{SERIF}}}.sans{{font-family:{SANS}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
.bar{{transform-origin:left;animation:grow 1.2s ease both}}
.spin{{}}
.pulse{{animation:pulse 2s ease-in-out infinite}}</style>''')
e.append(f'<rect width="{W}" height="{H}" fill="#f7f2e8"/>')
def T(x,y,s,size,fill=INK,weight=400,ls=0,anchor="start",cls="sans",extra=""):
    s=s.replace("&","&amp;")
    e.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
             f'letter-spacing="{ls}" text-anchor="{anchor}" class="{cls}" {extra}>{s}</text>')
def L(x1,y1,x2,y2,c=LINE,w=1.2):
    e.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>')
# header (logo extracted from reference)
e.append(f'<image href="{datauri(logo)}" x="36" y="30" width="170" height="66"/>')
L(232,38,232,80,MUTED,1.4)
T(262,68,"PROFILE — 2026 / VOL. 01",19,INK,500,2.5)
for i,s in enumerate(["INDEPENDENT","DEVELOPER &","BUILDER OF USEFUL","TOOLS FOR THE WEB"]):
    T(1162,34+i*22,s,16.5,INK,600,1.6,"end")
e.append(f'<rect x="1052" y="112" width="110" height="5" fill="{CORAL}"/>')
L(54,126,1162,126,MUTED,1.4)
# portrait extracted from reference, exact position/scale
e.append(f'<image href="{datauri(portrait)}" x="{PX0}" y="{PY0}" width="{PX1-PX0}" height="{PY1-PY0}"/>')
T(1162,146,"IDN — 06.26° S / 106.81° E",15,CORAL,600,1,"end")
T(1186,632,"2026",16,INK,400,4,"start","sans",'transform="rotate(90 1186 632)"')
# name: textLength forces reference width; condensed serif
e.append(f'<image href="{datauri(name1)}" x="40" y="138" width="728" height="202" class="reveal"/>')
e.append(f'<image href="{datauri(name2)}" x="225" y="340" width="475" height="308" class="reveal2"/>')
# badge extracted from reference; slow spin around centre (126,430)
e.append(f'<image href="{datauri(badge)}" x="30" y="335" width="192" height="190" class="spinbadge"/>')
for i,s in enumerate(["— HELLO, I BUILD","SOFTWARE THAT IS","SIMPLE, OPEN &","MADE TO LAST."]):
    T(54,536+i*34,s,17.5,INK,500,1.8)
for i,s in enumerate(["Developer based in Jakarta focused on","clean tools, web experiments and open-source",
                      "projects. I turn ideas into repositories, docs","and products people can actually use."]):
    T(54,700+i*31,s,21,INK)
e.append(f'<rect x="54" y="814" width="400" height="46" rx="23" fill="none" stroke="{COBALT}" stroke-width="1.8"/>')
e.append(f'<circle cx="84" cy="837" r="8" fill="{GREEN}" class="pulse"/>')
T(104,844,"HIREABLE — OPEN TO COLLABORATE",16.5,COBALT,700,1.2)
L(486,808,486,868,LINE,1.4)
T(508,820,"BASED IN",14,MUTED,600,2); T(508,844,"Jakarta Selatan, Indonesia",16.5,INK,600)
T(508,868,"UTC+7 — GMT+7",16,INK)
e.append(f'<g fill="none" stroke="{COBALT}" stroke-width="1.6"><circle cx="662" cy="858" r="11"/>'
         '<ellipse cx="662" cy="858" rx="5" ry="11"/><line x1="651" y1="858" x2="673" y2="858"/></g>')
# FIG caption is inside extracted portrait; do not redraw
# stats
L(54,925,1162,925,MUTED,1.4)
e.append(f'<text x="54" y="1023" font-size="104" fill="{COBALT}" class="serif">78</text>')
T(54,1055,"PUBLIC",17,INK,600,2); T(54,1077,"REPOS",17,INK,600,2)
L(300,943,300,1079,LINE,1.4)
e.append(f'<text x="345" y="1023" font-size="104" fill="{INK}" class="serif">45</text>')
T(345,1055,"ORIGINAL",17,INK,600,2); T(345,1077,"PROJECTS",17,INK,600,2)
L(590,943,590,1079,LINE,1.4)
T(640,973,"SINCE",17,INK,600,3)
e.append(f'<text x="640" y="1049" font-size="96" fill="{INK}" class="serif">2023</text>')
L(905,943,905,1079,LINE,1.4)
for i,(c,wd) in enumerate([(CORAL,86),(COBALT,64),(MUTED,96)]):
    e.append(f'<rect x="{1162-wd}" y="{949+i*11}" width="{wd}" height="3.4" fill="{c}"/>')
for i,s in enumerate(["SHIPPING CODE,","WRITING DOCS,","KEEPING IT OPEN."]):
    T(1162,1017+i*28,s,17,INK,600,1.6,"end")
L(54,1101,1162,1101,MUTED,1.4)
# index + languages
e.append(f'<rect x="54" y="1121" width="11" height="11" fill="{CORAL}"/>')
T(78,1133,"SELECTED INDEX",17,INK,700,2.4)
T(700,1133,"PROJECTS / 2023 — 2026",14.5,MUTED,500,1.6,"end")
L(724,1115,724,1483,LINE,1.4)
e.append(f'<rect x="752" y="1121" width="11" height="11" fill="{COBALT}"/>')
T(776,1133,"LANGUAGES",17,INK,700,2.4)
T(1162,1133,"BY BYTES · PUBLIC REPOS",14.5,MUTED,500,1.4,"end")
# 01
e.append(f'<text x="54" y="1219" font-size="72" fill="{COBALT}" class="serif">01</text>')
T(150,1213,"muse-lab",52,INK,800); T(408,1203,"↗",34,COBALT,700)
T(150,1245,"Multi-agent platform — agents, rooms,",19,INK)
T(150,1271,"MCP tools, approvals.",19,INK)
x=150
for chip in ["Go","React","TypeScript","PostgreSQL","MCP"]:
    wch=26+len(chip)*7.4
    e.append(f'<rect x="{x}" y="1285" width="{wch}" height="27" rx="5" fill="none" stroke="{LINE}"/>')
    e.append(f'<circle cx="{x+14}" cy="1298" r="4.5" fill="{CORAL}"/>')
    T(x+24,1304,chip,14,INK,500); x+=wch+6
T(700,1239,"OPEN SOURCE",14,MUTED,600,1.6,"end")
T(700,1265,"github.com/muhammadiwa/muse-lab",15.5,INK,500,0,"end")
T(700,1293,"2026 — ONGOING",15.5,INK,500,1,"end")
e.append(f'<g fill="none" stroke="{COBALT}" stroke-width="1.5"><circle cx="692" cy="1311" r="9"/>'
         '<ellipse cx="692" cy="1311" rx="4" ry="9"/><line x1="683" y1="1311" x2="701" y2="1311"/></g>')
L(54,1333,700,1333,LINE,1.2)
# 02
e.append(f'<text x="54" y="1399" font-size="72" fill="{CORAL}" class="serif">02</text>')
T(150,1393,"LERIVO",52,INK,800)
e.append(f'<g fill="none" stroke="{MUTED}" stroke-width="2.4"><rect x="392" y="1367" width="24" height="20" rx="3"/>'
         '<path d="M398 1367 v-7 a6 6 0 0 1 12 0 v7"/></g>')
T(150,1425,"Private in development — speaking-first",19,INK)
T(150,1451,"English learning with realtime AI voice.",19,INK)
x=150
for chip,c in [("PRIVATE",CORAL),("IN DEVELOPMENT",MUTED)]:
    wch=30+len(chip)*9.6
    e.append(f'<rect x="{x}" y="1463" width="{wch}" height="27" rx="5" fill="none" stroke="{c}"/>')
    T(x+wch/2,1481,chip,14,c,700,1,"middle"); x+=wch+12
T(700,1419,"PRIVATE",15,CORAL,700,2,"end")
T(700,1444,"IN DEVELOPMENT",14,MUTED,600,1.6,"end")
e.append(f'<circle cx="578" cy="1473" r="5.5" fill="{CORAL}"/>')
T(592,1479,"2026 — SOON",15.5,INK,500,1)
# languages
bx,bw,by,bh=752,410,1159,52; total=sum(v for _,v,_ in LANGS); cx=bx
e.append(f'<clipPath id="barclip"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10"/></clipPath><g clip-path="url(#barclip)">')
for name,val,c in LANGS:
    seg=bw*val/total
    e.append(f'<rect class="bar" x="{cx:.1f}" y="{by}" width="{seg:.1f}" height="{bh}" fill="{c}"/>'); cx+=seg
e.append('</g>')
T(752,1239,"Python 37.4%",16.5,INK,500); T(918,1239,"JavaScript 24.5%",16.5,INK,500)
T(1162,1239,"HTML 8.7%",16.5,INK,500,0,"end")
ly=1277
for name,val,c in LANGS:
    e.append(f'<circle cx="762" cy="{ly-6}" r="8" fill="{c}"/>')
    T(786,ly,name,19,INK,500); T(1162,ly,f"{val:.1f}%",19,INK,500,0,"end"); ly+=29
L(752,ly-14,1162,ly-14,LINE,1.2)
T(752,ly+10,"Core stack: Go & TypeScript for agents,",16.5,MUTED)
T(752,ly+34,"Python for tooling, React Native for mobile.",16.5,MUTED)
# contact
cy0=1558
L(54,1532,1162,1532,MUTED,1.4)
e.append(f'<rect x="54" y="1546" width="11" height="11" fill="{CORAL}"/>')
T(78,1558,"CONTACT",17,INK,700,2.4)
e.append(f'<rect x="54" y="1578" width="34" height="34" rx="5" fill="{COBALT}"/>')
T(71,1603,"in",21,"#ffffff",800,0,"middle"); T(104,1603,"LinkedIn",20,INK,700)
T(300,1603,"linkedin.com/in/muhammadiwa",18,INK); T(690,1603,"↗",24,COBALT,700)
e.append(f'<g fill="none" stroke="{COBALT}" stroke-width="2.2"><circle cx="71" cy="1636" r="17"/>'
         '<ellipse cx="71" cy="1636" rx="7.5" ry="17"/><line x1="54" y1="1636" x2="88" y2="1636"/></g>')
T(104,1643,"Website",20,INK,700); T(300,1643,"muhammadiwa.my.id",18,INK); T(690,1643,"↗",24,COBALT,700)
L(724,1570,724,1654,LINE,1.4)
T(752,1600,"JAKARTA SELATAN",17,INK,700,1.4); T(752,1626,"Indonesia — UTC+7",17,INK)
T(752,1652,"06.26° S / 106.81° E",16,MUTED)
e.append(f'<g fill="none" stroke="{CORAL}" stroke-width="2"><path d="M935 1586 a17 17 0 1 1 34 0 c0 14-17 34-17 34 s-17-20-17-34z"/><circle cx="952" cy="1586" r="6"/></g>')
random.seed(42); bx2=1010
while bx2<1156:
    wd=random.choice([2,3,4,6,8])
    e.append(f'<rect x="{bx2}" y="1578" width="{wd}" height="52" fill="{INK}"/>'); bx2+=wd+random.choice([2,3,5])
T(1162,1652,"GH / MIWA / 2026 / IDN",14,MUTED,500,1.2,"end")
L(54,1686,1162,1686,LINE,1.2)
T(54,1714,"© 2026 MUHAMMAD IWA — BUILT WITH INTENT IN JAKARTA",14.5,MUTED,500,1.2)
T(1128,1714,"PAPER / IVORY — INK / COBALT + CORAL — TYPE / SERIF + SANS",14,MUTED,500,1.2,"end")
for ang in range(0,360,45):
    L(1150,1706,1150+13*math.cos(math.radians(ang)),1706+13*math.sin(math.radians(ang)),CORAL,2.6)
e.append('</svg>')
open(os.path.join(OUT,"hero-v6.svg"),"w").write("\n".join(e))
print("ok", os.path.getsize(os.path.join(OUT,"hero-v6.svg")),
      os.path.getsize(os.path.join(OUT,"hero-static-corrected.png")))
