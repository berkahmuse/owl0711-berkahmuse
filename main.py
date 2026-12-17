#!/usr/bin/env python3
"""Evening cafe: owl behind the counter, giant mug in the left foreground.
Sage/teal palette, mirrored pour. Procedural PIL, fully deterministic."""
import math, os, random
from PIL import Image, ImageDraw

S = 2
INK = (43, 52, 48)

def sc(v): return v * S
def pts(p): return [(sc(x), sc(y)) for x, y in p]
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

class Art:
    def __init__(self):
        self.im = Image.new("RGB", (2048, 2048), (168, 196, 178))
        self.d = ImageDraw.Draw(self.im, "RGBA")
    def wash(self, fn):
        lay = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        fn(ImageDraw.Draw(lay))
        self.im = Image.alpha_composite(self.im.convert("RGBA"), lay).convert("RGB")
        self.d = ImageDraw.Draw(self.im, "RGBA")
    def oval(self, b, fill, line=None, w=5):
        self.d.ellipse([sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])], fill=fill,
                       outline=line, width=int(sc(w)) if line else 1)
    def shape(self, p, fill, line=None, w=5):
        self.d.polygon(pts(p), fill=fill)
        if line:
            self.d.line(pts(p + [p[0]]), fill=line, width=int(sc(w)), joint="curve")
            for x, y in p: self.blob(x, y, w / 2, line)
    def blob(self, x, y, r, fill):
        self.d.ellipse([sc(x-r), sc(y-r), sc(x+r), sc(y+r)], fill=fill)
    def stroke(self, p, fill, w=5):
        self.d.line(pts(p), fill=fill, width=int(sc(w)), joint="curve")
        for x, y in p: self.blob(x, y, w / 2, fill)
    def arc(self, b, a0, a1, fill, w=5):
        self.d.arc([sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])], a0, a1, fill=fill, width=int(sc(w)))
    def box(self, b, r, fill, line=None, w=5):
        self.d.rounded_rectangle([sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])], radius=sc(r),
                                 fill=fill, outline=line, width=int(sc(w)) if line else 1)

def curve(p0, p1, p2, p3, n=36):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                    u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out

def lopsided_heart(cx, cy, k, tilt, hook):
    """Foam heart: squashed for the coffee surface, tilted, one lobe swollen, tip hooked."""
    ring = []
    a = math.radians(tilt)
    for i in range(96):
        t = 2 * math.pi * i / 96
        x = 16 * math.sin(t) ** 3
        y = -(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) * 0.60
        x *= 0.70 if x > 0 else 1.22
        x += hook * max(0.0, y) / 12.0
        ring.append((cx + (x*math.cos(a) - y*math.sin(a)) * k,
                     cy + (x*math.sin(a) + y*math.cos(a)) * k))
    return ring

def draw():
    a = Art(); d = a.d
    for y in range(1024):  # sage evening wall
        d.line([(0, sc(y)), (sc(1024), sc(y))], fill=mix((196, 220, 196), (110, 156, 150), y/1024), width=S)
    # round window with dusk sky, top left
    a.oval((56, 52, 392, 388), (250, 238, 205), INK, 8)
    a.oval((82, 78, 366, 362), (88, 128, 142))
    a.blob(286, 150, 40, (252, 224, 150))
    a.blob(268, 138, 34, (88, 128, 142))
    rng = random.Random(4)
    for _ in range(16):
        a.blob(rng.randrange(110, 340), rng.randrange(100, 330), rng.choice([3, 4, 5]), (255, 244, 200, 200))
    a.stroke([(224, 78), (224, 362)], (250, 238, 205), 10)
    a.stroke([(82, 220), (366, 220)], (250, 238, 205), 10)
    a.shape([(110, 338), (190, 262), (268, 318), (330, 278), (352, 322), (330, 352), (140, 352)], (62, 102, 104))
    a.arc((56, 52, 392, 388), 0, 360, (250, 238, 205), 16)
    a.arc((56, 52, 392, 388), 0, 360, INK, 6)
    a.arc((82, 78, 366, 362), 0, 360, INK, 4)
    # string lights across the top
    wire = curve((-10, 60), (300, 168), (720, 168), (1034, 44), 60)
    a.stroke(wire, (70, 84, 78), 4)
    def bulbs(g):
        for i in range(4, 58, 6):
            x, y = wire[i]
            for r in (34, 22):
                g.ellipse([sc(x-r), sc(y+16-r), sc(x+r), sc(y+16+r)], fill=(255, 210, 120, 26))
    a.wash(bulbs); d = a.d
    for i in range(4, 58, 6):
        x, y = wire[i]
        a.stroke([(x, y), (x, y+12)], INK, 4)
        a.blob(x, y+24, 13, (255, 206, 110)); a.blob(x-4, y+19, 4, (255, 250, 225))
    # chalk board, right (squiggles only, no words)
    a.box((790, 120, 972, 392), 18, (52, 82, 80), (120, 84, 52), 12)
    for row in range(4):
        y = 176 + row * 52
        a.stroke(curve((824, y), (862, y-12), (896, y+12), (938, y)), (236, 244, 232, 190), 6)
    a.blob(881, 150, 15, (255, 206, 110))
    a.shape([(881, 168), (866, 190), (896, 190)], (255, 206, 110))
    # hanging plant right
    a.stroke([(700, 0), (700, 96)], INK, 5)
    a.shape([(656, 96), (744, 96), (728, 158), (672, 158)], (198, 110, 74), INK, 6)
    for dx, dy in [(-52, 66), (-26, 92), (0, 104), (28, 90), (54, 62)]:
        a.stroke(curve((700, 104), (700+dx*0.5, 140), (700+dx, 150), (700+dx, 150+dy)), (74, 132, 92), 7)
        a.oval((688+dx, 138+dy, 714+dx, 168+dy), (96, 158, 106), INK, 4)

    # ================= OWL behind counter, centre-right =================
    fur = (122, 104, 92); fur_d = (92, 76, 66); face = (250, 238, 214)
    # ear tufts, one flopped right over (sleepy)
    a.shape([(452, 268), (414, 158), (492, 224), (500, 150), (548, 240)], fur, INK, 7)
    a.shape([(688, 252), (788, 196), (724, 288), (806, 282), (716, 340)], fur, INK, 7)
    a.oval((396, 196, 792, 780), fur, INK, 8)
    def shade(g):
        g.ellipse([sc(620), sc(240), sc(830), sc(800)], fill=(40, 44, 40, 54))
        g.ellipse([sc(380), sc(220), sc(560), sc(560)], fill=(255, 226, 170, 40))
    a.wash(shade); d = a.d
    a.oval((396, 196, 792, 780), (0, 0, 0, 0), INK, 8)
    # chest feather scallops above apron
    for row in range(2):
        for i in range(5):
            x = 492 + i * 52 + row * 26; y = 486 + row * 40
            a.arc((x-24, y-18, x+24, y+20), 15, 165, fur_d, 5)
    # face disc
    a.oval((448, 252, 612, 486), face)
    a.oval((576, 252, 740, 486), face)
    a.shape([(492, 440), (696, 440), (594, 536)], face)
    for (x, y, dx, dy) in [(520, 224, -20, -40), (584, 212, 2, -46), (648, 226, 26, -36), (438, 350, -38, -8), (756, 362, 38, 2)]:
        a.stroke(curve((x, y), (x+dx*0.4, y+dy*0.6), (x+dx, y+dy*0.8), (x+dx*1.2, y+dy)), fur_d, 8)
    def sleepy_eye(cx, cy, r, lid):
        a.oval((cx-r, cy-r, cx+r, cy+r), (255, 252, 242), INK, 6)
        a.oval((cx-r*0.6-12, cy-r*0.5+18, cx+r*0.6-12, cy+r*0.72+18), (96, 168, 164))
        a.oval((cx-36, cy-6, cx+12, cy+52), (34, 40, 38))
        a.blob(cx-26, cy+8, 9, (255, 255, 255))
        top = cy - r + 2 * r * lid
        lid_pts = [(cx-r+3, top)]
        for i in range(21):
            ang = math.pi + math.pi * i / 20
            lid_pts.append((cx + (r-3)*math.cos(ang), cy + (r-3)*math.sin(ang)))
        edge = [(cx-r+3 + (2*r-6)*i/20, top + 15*math.sin(math.pi*i/20)) for i in range(21)]
        a.shape(lid_pts + edge[::-1], fur)
        a.stroke(edge, INK, 7)
        for k in range(3):
            lx = cx - r*0.5 + k * r * 0.5
            a.stroke([(lx, top+12), (lx-6, top+26)], INK, 6)
    sleepy_eye(530, 382, 54, 0.44)
    sleepy_eye(658, 388, 58, 0.60)   # this one nearly shut
    a.arc((472, 306, 588, 380), 200, 332, fur_d, 8)
    a.arc((600, 314, 716, 388), 202, 338, fur_d, 8)
    # beak + tiny yawn
    a.shape([(568, 440), (620, 440), (594, 480)], (238, 158, 70), INK, 6)
    a.oval((582, 450, 606, 472), (140, 66, 52))
    def blush(g):
        g.ellipse([sc(452), sc(436), sc(524), sc(480)], fill=(238, 140, 118, 100))
        g.ellipse([sc(668), sc(442), sc(736), sc(482)], fill=(238, 140, 118, 100))
    a.wash(blush); d = a.d
    # Zzz drifting right
    for (x, y, z) in [(806, 420, 42), (856, 372, 32), (894, 334, 24)]:
        a.stroke([(x, y), (x+z, y), (x, y+z*0.8), (x+z, y+z*0.8)], (84, 122, 116), 7)
    # cream apron, sage stripes, heart pocket
    a.stroke([(508, 560), (540, 478)], (238, 150, 96), 16)
    a.stroke([(680, 560), (650, 478)], (238, 150, 96), 16)
    a.shape([(496, 552), (692, 552), (736, 760), (452, 760)], (252, 242, 220), INK, 7)
    for i in range(5):
        x = 528 + i * 36
        a.stroke([(x, 576), (x-12, 752)], (150, 188, 160, 170), 8)
    a.box((496, 552, 692, 590), 14, (238, 150, 96), INK, 6)
    a.stroke([(466, 648), (722, 648)], (238, 150, 96), 13)
    a.shape(lopsided_heart(594, 700, 2.1, 8, 0.4), (214, 96, 80))   # pocket heart
    a.box((544, 668, 644, 744), 16, (0, 0, 0, 0), INK, 5)
    # right wing wiping counter with cloth (drawn later over counter edge)
    a.shape([(740, 540), (846, 640), (838, 740), (744, 700), (716, 596)], fur_d, INK, 7)
    for k in range(3):
        a.stroke(curve((756, 600+k*40), (800, 640+k*36), (812, 690+k*30), (800, 720+k*22)), (64, 52, 44), 5)

    # counter front (hides owl's lower body)
    a.box((-20, 716, 1044, 1044), 22, (52, 104, 104), INK, 7)
    a.box((-20, 716, 1044, 776), 20, (140, 92, 58), INK, 7)
    for i in range(7):
        x = 60 + i * 140
        a.stroke(curve((x, 744), (x+40, 736), (x+80, 752), (x+120, 744)), (110, 68, 40, 160), 5)
    for i in range(4):
        a.box((596 + i*112, 812, 688 + i*112, 972), 16, (44, 90, 92), (30, 66, 68), 6)
    # cloth under right wing on the counter top
    a.shape([(788, 742), (884, 726), (912, 766), (820, 786), (782, 768)], (250, 238, 214), INK, 6)
    a.stroke([(806, 754), (888, 744)], (214, 150, 110), 6)
    a.oval((792, 706, 886, 758), fur_d, INK, 6)   # wing tip over cloth
    a.stroke(curve((806, 730), (834, 718), (858, 722), (874, 736)), (64, 52, 44), 5)

    # ================= pouring wing + pitcher (left of owl) =================
    a.shape([(470, 540), (392, 452), (330, 470), (384, 566), (462, 616)], fur, INK, 7)
    for k in range(3):
        a.stroke(curve((452, 566+k*24), (404, 516+k*22), (372, 510+k*20), (352, 528+k*16)), fur_d, 5)
    steel = (208, 218, 222); steel_d = (152, 168, 178)
    a.shape([(452, 400), (338, 436), (306, 528), (292, 576), (368, 626), (456, 578), (478, 472)], steel, INK, 7)
    a.shape([(452, 400), (338, 436), (356, 484), (460, 456)], (240, 246, 248))
    a.oval((332, 386, 462, 448), (255, 252, 244), INK, 6)
    a.shape([(338, 436), (282, 548), (292, 580), (330, 526)], steel_d, INK, 6)  # spout, low left
    a.arc((420, 430), (0, 0), INK, 1) if False else None
    a.arc((414, 428, 516, 542), -110, 110, steel_d, 17)   # handle right
    a.arc((414, 428, 516, 542), -110, 110, INK, 4)
    a.stroke(curve((430, 470), (424, 522), (406, 562), (384, 590)), (150, 168, 180), 6)
    for k in range(3):  # feather fingers on handle
        a.oval((436-k*4, 446+k*30, 492-k*4, 480+k*30), fur, INK, 5)
    # milk stream spout -> mug
    stream = curve((290, 576), (272, 632), (282, 668), (296, 700))
    a.stroke(stream, (255, 252, 242), 19)
    a.stroke(stream, (255, 255, 255), 8)
    for (x, y, r) in [(262, 628, 7), (312, 660, 6), (268, 686, 5)]:
        a.blob(x, y, r, (255, 252, 242))

    # ================= GIANT terracotta mug, left foreground =================
    mug = (214, 110, 74)
    a.arc((24, 712, 196, 916), 84, 276, mug, 40)          # handle left
    a.arc((24, 712, 196, 916), 84, 276, INK, 5)
    a.arc((52, 742, 168, 886), 84, 276, INK, 5)
    def mshadow(g):
        g.ellipse([sc(70), sc(930), sc(600), sc(992)], fill=(24, 48, 48, 90))
    a.wash(mshadow); d = a.d
    a.oval((84, 928, 576, 990), (250, 238, 214), INK, 7)  # saucer
    a.shape([(118, 706), (536, 706), (506, 940), (148, 940)], mug, INK, 8)
    a.oval((148, 892, 506, 958), mug)
    a.arc((148, 892, 506, 958), 0, 180, INK, 8)
    def mshade(g):
        g.ellipse([sc(360), sc(706), sc(560), sc(960)], fill=(110, 44, 26, 66))
        g.ellipse([sc(96), sc(706), sc(240), sc(940)], fill=(255, 255, 255, 40))
    a.wash(mshade); d = a.d
    a.shape([(118, 706), (536, 706), (506, 940), (148, 940)], (0, 0, 0, 0), INK, 8)
    # sleepy moon decal on mug
    a.blob(330, 826, 44, (252, 226, 160))
    a.blob(352, 812, 38, (206, 102, 68))
    a.blob(404, 786, 8, (252, 226, 160)); a.blob(262, 776, 6, (252, 226, 160))
    # rim + coffee
    a.oval((104, 652, 550, 764), (252, 242, 220), INK, 8)
    a.oval((130, 664, 524, 752), (116, 68, 38))
    a.oval((154, 672, 500, 744), (140, 86, 48))
    a.shape(lopsided_heart(324, 710, 5.7, 15, -4.2), (255, 248, 232))
    a.blob(446, 726, 13, (255, 248, 232))                  # stray foam
    a.blob(196, 700, 11, (255, 248, 232))
    a.blob(298, 732, 13, (255, 255, 255))                  # splash where stream lands
    # drip over the rim
    a.stroke(curve((452, 756), (460, 798), (448, 826), (456, 856)), (255, 248, 232), 13)
    a.blob(456, 864, 11, (255, 248, 232))
    # steam
    for (x, flip) in [(216, 1), (420, -1)]:
        a.stroke(curve((x, 646), (x-36*flip, 596), (x+38*flip, 556), (x-8*flip, 500)),
                 (255, 252, 244, 185), 11)
    # spoon + beans on counter right
    for (x, y) in [(640, 742), (684, 756), (606, 758)]:
        a.oval((x-16, y-10, x+16, y+10), (104, 62, 38), INK, 4)
        a.stroke([(x-10, y), (x+10, y)], (66, 38, 24), 4)
    def vig(g):
        for i in range(24):
            g.rectangle([sc(i*3), sc(i*3), sc(1024-i*3), sc(1024-i*3)],
                        outline=(30, 54, 52, 6), width=int(sc(6)))
    a.wash(vig)
    img = a.im.resize((1024, 1024), Image.LANCZOS)
    rng = random.Random(23); px = img.load()
    for _ in range(2400):
        x, y = rng.randrange(1024), rng.randrange(1024)
        r, g, b = px[x, y]; f = rng.choice([-7, 7])
        px[x, y] = (max(0, min(255, r+f)), max(0, min(255, g+f)), max(0, min(255, b+f)))
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"), optimize=True)

if __name__ == "__main__":
    draw()
