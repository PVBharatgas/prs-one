import cairocffi as cairo, math, os, sys
from PIL import Image
S = 1024
OUT = '/home/claude/icons_work/out'; os.makedirs(OUT, exist_ok=True)
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
GREEN_C, GREEN_E, GREEN_CUT = '#126442', '#062f1f', '#0a4430'
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()
def new():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_BEST)
    rrect(c, 0, 0, S, S, 0.22 * S); c.clip()
    g = cairo.RadialGradient(S * .5, S * .40, S * .04, S * .5, S * .52, S * .78)
    g.add_color_stop_rgb(0, *hx(GREEN_C)); g.add_color_stop_rgb(1, *hx(GREEN_E)); c.set_source(g); c.paint()
    # soft top light and inner rim, like the PV Schools / Girls Home icons
    t = cairo.LinearGradient(0, 0, 0, S); t.add_color_stop_rgba(0, 1, 1, 1, .07); t.add_color_stop_rgba(.45, 1, 1, 1, 0); c.set_source(t); c.paint()
    rrect(c, 10, 10, S - 20, S - 20, 0.21 * S - 10); c.set_source_rgba(1, 0.86, 0.5, .10); c.set_line_width(6); c.stroke()
    return s, c
def gold(y0, y1, x0=0, x1=0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in ((0, '#fff3c4'), (.22, '#f6d67f'), (.55, '#dcaa48'), (.82, '#b88326'), (1, '#94631a')): g.add_color_stop_rgb(o, *hx(col))
    return g
def dark_gold(y0, y1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in ((0, '#d9a94a'), (1, '#8e5d17')): g.add_color_stop_rgb(o, *hx(col))
    return g
def glow(c, cx, cy, r, a=.42):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r); g.add_color_stop_rgba(0, 1, .83, .45, a); g.add_color_stop_rgba(.55, 1, .78, .35, a * .35); g.add_color_stop_rgba(1, 1, .75, .3, 0)
    c.set_source(g); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
def sparkle(c, x, y, r, a=1):
    c.move_to(x, y - r); c.curve_to(x + r * .12, y - r * .12, x + r * .12, y - r * .12, x + r, y); c.curve_to(x + r * .12, y + r * .12, x + r * .12, y + r * .12, x, y + r)
    c.curve_to(x - r * .12, y + r * .12, x - r * .12, y + r * .12, x - r, y); c.curve_to(x - r * .12, y - r * .12, x - r * .12, y - r * .12, x, y - r); c.close_path()
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, 1, .98, .85, a); g.add_color_stop_rgba(1, .95, .78, .38, a); c.set_source(g); c.fill()
def paint(c, build, y0, y1, shadow=True, edge=True, grad=None):
    """shadow, gold fill, fine darker edge"""
    if shadow:
        for i, a in ((14, .10), (9, .12), (5, .14)):
            c.save(); c.translate(0, i); build(c); c.set_source_rgba(0, 0, 0, a); c.fill(); c.restore()
    build(c); c.set_source(grad or gold(y0, y1)); c.fill_preserve()
    if edge: c.set_source_rgba(.45, .28, .05, .35); c.set_line_width(3); c.stroke()
    else: c.new_path()
def cut(c, build, col=GREEN_CUT):
    build(c); c.set_source_rgb(*hx(col)); c.fill()
def heart(c, cx, cy, w):
    h = w * .9; c.move_to(cx, cy + h * .45)
    c.curve_to(cx - w * .62, cy + h * .02, cx - w * .55, cy - h * .52, cx - w * .2, cy - h * .5)
    c.curve_to(cx - w * .08, cy - h * .5, cx - w * .02, cy - h * .42, cx, cy - h * .3)
    c.curve_to(cx + w * .02, cy - h * .42, cx + w * .08, cy - h * .5, cx + w * .2, cy - h * .5)
    c.curve_to(cx + w * .55, cy - h * .52, cx + w * .62, cy + h * .02, cx, cy + h * .45); c.close_path()
def star5(c, cx, cy, R, r=None):
    r = r or R * .45
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = R if i % 2 == 0 else r
        (c.move_to if i == 0 else c.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    c.close_path()
def leaf(c, x, y, L, W, ang):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.move_to(0, 0); c.curve_to(L * .3, -W, L * .7, -W, L, 0); c.curve_to(L * .7, W, L * .3, W, 0, 0); c.close_path(); c.restore()
def sprig(c, x, y, h, flip=1):
    """a small plant like the Girls Home icon"""
    def b(c):
        c.save(); c.translate(x, y); c.scale(flip, 1)
        for i, (yy, s) in enumerate(((0, 1), (-h * .28, .9), (-h * .54, .78), (-h * .78, .62))):
            leaf(c, 0, yy, h * .42 * s, h * .1 * s, -math.radians(38)); leaf(c, 0, yy - h * .06, h * .42 * s, h * .1 * s, -math.radians(142))
        c.restore()
    def stem(c):
        c.save(); c.translate(x, y); c.scale(flip, 1); c.move_to(0, h * .06); c.curve_to(4, -h * .4, -4, -h * .7, 0, -h * .95); c.restore()
    paint(c, b, y - h, y, shadow=False, edge=False, grad=dark_gold(y - h, y))
    stem(c); c.set_source(dark_gold(y - h, y)); c.set_line_width(8); c.stroke()
def ground(c, y, w=620):
    def b(c): c.move_to(512 - w / 2, y); c.curve_to(512 - w / 4, y - 26, 512 + w / 4, y - 26, 512 + w / 2, y); c.curve_to(512 + w / 4, y - 8, 512 - w / 4, y - 8, 512 - w / 2, y); c.close_path()
    paint(c, b, y - 30, y + 10, shadow=False)
def save(s, name):
    p = f'{OUT}/{name}-1024.png'; s.write_to_png(p)
    im = Image.open(p).convert('RGBA')
    im.resize((512, 512), Image.LANCZOS).save(f'{OUT}/{name}-512.png', optimize=False)
    im.resize((192, 192), Image.LANCZOS).save(f'{OUT}/icon-{name}.png', optimize=False)

# ---------------- Head Office: pillared office building with a flag ----------------
def head_office():
    s, c = new(); glow(c, 512, 500, 420, .34)
    def flagpole(c): rrect(c, 505, 160, 14, 120, 7)
    paint(c, flagpole, 160, 280)
    def flag(c): c.move_to(519, 168); c.curve_to(560, 160, 590, 190, 640, 178); c.line_to(640, 246); c.curve_to(590, 258, 560, 228, 519, 236); c.close_path()
    paint(c, flag, 168, 250)
    def ped(c): c.move_to(232, 404); c.line_to(512, 262); c.line_to(792, 404); c.close_path()
    paint(c, ped, 262, 404)
    cut(c, lambda c: star5(c, 512, 352, 40))
    def ent(c): rrect(c, 222, 412, 580, 46, 10)
    paint(c, ent, 412, 458)
    for x in (292, 402, 512, 622, 732):
        def col(c, x=x):
            rrect(c, x - 40, 470, 80, 22, 6); rrect(c, x - 27, 488, 54, 196, 5); rrect(c, x - 40, 680, 80, 22, 6)
        paint(c, col, 470, 702)
        for dx in (-11, 0, 11):  # flutes
            c.move_to(x + dx, 498); c.line_to(x + dx, 674); c.set_source_rgba(.45, .28, .05, .28); c.set_line_width(3); c.stroke()
    for y, x0, w in ((714, 210, 604), (752, 178, 668), (790, 146, 732)):
        def step(c, y=y, x0=x0, w=w): rrect(c, x0, y, w, 30, 8)
        paint(c, step, y, y + 30)
    sparkle(c, 184, 250, 34); sparkle(c, 845, 285, 24); sparkle(c, 866, 560, 14); sparkle(c, 150, 520, 14)
    save(s, 'head-office')

# ---------------- Social Workers: three people together, a heart above ----------------
def social():
    s, c = new(); glow(c, 512, 290, 230, .5); glow(c, 512, 600, 420, .25)
    paint(c, lambda c: heart(c, 512, 290, 190), 200, 380)
    sparkle(c, 512 - 4, 262, 18, .9)
    def person(c, cx, hy, hr, bw, top, bot):
        c.new_sub_path(); c.arc(cx, hy, hr, 0, 2 * math.pi)
        c.move_to(cx - bw, bot); c.curve_to(cx - bw, top + (bot - top) * .25, cx - bw * .55, top, cx, top)
        c.curve_to(cx + bw * .55, top, cx + bw, top + (bot - top) * .25, cx + bw, bot); c.close_path()
    for cx in (318, 706):
        paint(c, lambda c, cx=cx: person(c, cx, 505, 56, 118, 585, 790), 450, 790)
    # the middle one in front: a green gap around him
    def mid(c): person(c, 512, 470, 66, 140, 562, 800)
    mid(c); c.set_source_rgb(*hx(GREEN_CUT)); c.set_line_width(26); c.stroke()
    paint(c, mid, 400, 800)
    ground(c, 818, 700)
    sparkle(c, 175, 300, 30); sparkle(c, 850, 250, 22); sparkle(c, 860, 470, 13); sparkle(c, 160, 470, 12)
    save(s, 'social-workers')

# ---------------- Medical Camps Team: camp tent with a medical cross ----------------
def medical():
    s, c = new(); glow(c, 512, 470, 420, .36)
    paint(c, lambda c: rrect(c, 506, 150, 12, 90, 6), 150, 240)
    paint(c, lambda c: (c.move_to(518, 156), c.line_to(600, 182), c.line_to(518, 208), c.close_path()), 156, 208)
    def tent(c):
        c.move_to(512, 232); c.curve_to(440, 420, 330, 620, 176, 772); c.line_to(848, 772); c.curve_to(694, 620, 584, 420, 512, 232); c.close_path()
    paint(c, tent, 232, 772)
    # door
    def door(c): c.move_to(512, 520); c.curve_to(486, 620, 452, 700, 420, 772); c.line_to(604, 772); c.curve_to(572, 700, 538, 620, 512, 520); c.close_path()
    cut(c, door, '#0b3a29')
    def flaps(c):
        c.move_to(512, 520); c.curve_to(470, 620, 430, 690, 378, 772); c.line_to(420, 772); c.curve_to(452, 700, 486, 620, 512, 520); c.close_path()
        c.move_to(512, 520); c.curve_to(554, 620, 594, 690, 646, 772); c.line_to(604, 772); c.curve_to(572, 700, 538, 620, 512, 520); c.close_path()
    paint(c, flaps, 520, 772, shadow=False, grad=dark_gold(520, 772))
    # cross badge
    c.arc(512, 400, 78, 0, 2 * math.pi); c.set_source_rgb(*hx(GREEN_CUT)); c.fill()
    c.arc(512, 400, 78, 0, 2 * math.pi); c.set_source_rgba(1, .9, .6, .55); c.set_line_width(5); c.stroke()
    def cross(c): rrect(c, 490, 348, 44, 104, 8); rrect(c, 460, 378, 104, 44, 8)
    paint(c, cross, 348, 452, shadow=False, grad=gold(340, 470))
    ground(c, 800, 760)
    sparkle(c, 200, 300, 32); sparkle(c, 828, 330, 22); sparkle(c, 850, 560, 13); sparkle(c, 160, 560, 13)
    save(s, 'medical-camps')

# ---------------- Higher Education: graduation cap, diploma, laurel ----------------
def higher_edu():
    s, c = new(); glow(c, 512, 470, 410, .36)
    # laurel: a curved stem with pairs of leaves
    def bez(t, p):
        u = 1 - t; return tuple(u**3 * p[0][k] + 3 * u * u * t * p[1][k] + 3 * u * t * t * p[2][k] + t**3 * p[3][k] for k in (0, 1))
    def btan(t, p):
        u = 1 - t; return tuple(3 * u * u * (p[1][k] - p[0][k]) + 6 * u * t * (p[2][k] - p[1][k]) + 3 * t * t * (p[3][k] - p[2][k]) for k in (0, 1))
    for sd in (-1, 1):
        P = [(512 + sd * 60, 810), (512 + sd * 300, 800), (512 + sd * 350, 560), (512 + sd * 250, 360)]
        c.move_to(*P[0]); c.curve_to(*P[1], *P[2], *P[3]); c.set_source(dark_gold(360, 810)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for i in range(9):
            t = 0.1 + i * 0.105; x, y = bez(t, P); dx, dy = btan(t, P); a = math.atan2(dy, dx); L = 92 - i * 4
            for off in (-0.62, 0.62):
                def lf(c, x=x, y=y, a=a, off=off, L=L): leaf(c, x, y, L, L * .26, a + off)
                paint(c, lf, y - 60, y + 30, shadow=False, edge=False, grad=gold(y - 80, y + 40))
        x, y = bez(1, P); dx, dy = btan(1, P)
        paint(c, lambda c, x=x, y=y, a=math.atan2(dy, dx): leaf(c, x, y, 80, 22, a), y - 80, y, shadow=False, edge=False)
    # scroll
    def scroll(c): rrect(c, 330, 600, 364, 74, 20)
    paint(c, scroll, 600, 674)
    for x in (330, 694):
        def roll(c, x=x): c.arc(x, 637, 40, 0, 2 * math.pi)
        paint(c, roll, 597, 677, grad=dark_gold(597, 677))
        c.arc(x, 637, 16, 0, 2 * math.pi); c.set_source_rgba(.45, .28, .05, .5); c.fill()
    def ribbon(c):
        c.move_to(512, 637); c.line_to(470, 610); c.line_to(470, 664); c.close_path(); c.move_to(512, 637); c.line_to(554, 610); c.line_to(554, 664); c.close_path()
        c.move_to(500, 640); c.line_to(480, 730); c.line_to(504, 716); c.line_to(516, 738); c.line_to(528, 640); c.close_path()
    paint(c, ribbon, 600, 740, shadow=False, grad=dark_gold(600, 740))
    c.arc(512, 637, 18, 0, 2 * math.pi); c.set_source(gold(619, 655)); c.fill()
    # cap
    def base(c): c.move_to(362, 380); c.line_to(362, 478); c.curve_to(420, 520, 604, 520, 662, 478); c.line_to(662, 380); c.curve_to(604, 420, 420, 420, 362, 380); c.close_path()
    paint(c, base, 380, 520, grad=dark_gold(380, 520))
    def top(c): c.move_to(512, 210); c.line_to(830, 330); c.line_to(512, 450); c.line_to(194, 330); c.close_path()
    paint(c, top, 210, 450)
    c.arc(512, 330, 16, 0, 2 * math.pi); c.set_source_rgba(.45, .28, .05, .6); c.fill()
    c.move_to(512, 330); c.line_to(760, 360); c.line_to(762, 470); c.set_source(gold(330, 470)); c.set_line_width(10); c.stroke()
    def tassel(c): c.move_to(748, 466); c.line_to(776, 466); c.line_to(790, 540); c.line_to(734, 540); c.close_path()
    paint(c, tassel, 466, 540, shadow=False)
    sparkle(c, 200, 200, 30); sparkle(c, 850, 210, 20); sparkle(c, 880, 470, 12)
    save(s, 'higher-education')

# ---------------- NYSS: a lit lamp (diya) in cupped hands – service ----------------
def nyss():
    s, c = new(); glow(c, 512, 330, 300, .55)
    for i in range(11):  # rays
        a = math.radians(-180 + 18 * i)
        if i in (0, 10): continue
        x1, y1 = 512 + 300 * math.cos(a), 340 + 300 * math.sin(a); x2, y2 = 512 + 160 * math.cos(a - .05), 340 + 160 * math.sin(a - .05); x3, y3 = 512 + 160 * math.cos(a + .05), 340 + 160 * math.sin(a + .05)
        c.move_to(x2, y2); c.line_to(x1, y1); c.line_to(x3, y3); c.close_path(); c.set_source_rgba(1, .85, .5, .38); c.fill()
    def flame(c): c.move_to(512, 168); c.curve_to(468, 246, 434, 304, 462, 356); c.curve_to(480, 390, 544, 390, 562, 356); c.curve_to(590, 304, 556, 246, 512, 168); c.close_path()
    paint(c, flame, 168, 390, shadow=False)
    def inner(c): c.move_to(512, 260); c.curve_to(492, 300, 482, 330, 494, 354); c.curve_to(502, 368, 522, 368, 530, 354); c.curve_to(542, 330, 532, 300, 512, 260); c.close_path()
    c.save(); inner(c); g = cairo.LinearGradient(0, 260, 0, 370); g.add_color_stop_rgb(0, 1, 1, .95); g.add_color_stop_rgb(1, 1, .9, .6); c.set_source(g); c.fill(); c.restore()
    # lotus under the lamp
    for ang, L, W, dark in ((-170, 230, 62, True), (-10, 230, 62, True), (-148, 250, 70, False), (-32, 250, 70, False), (-122, 262, 76, True), (-58, 262, 76, True), (-90, 270, 82, False)):
        def pet(c, ang=ang, L=L, W=W):
            c.save(); c.translate(512, 760); c.rotate(math.radians(ang))
            c.move_to(0, 0); c.curve_to(L * .35, -W, L * .75, -W * .8, L, 0); c.curve_to(L * .75, W * .8, L * .35, W, 0, 0); c.close_path(); c.restore()
        paint(c, pet, 480, 760, shadow=False, grad=dark_gold(500, 770) if dark else gold(480, 770))
    def bowl(c): c.move_to(340, 420); c.curve_to(362, 530, 446, 572, 512, 572); c.curve_to(578, 572, 662, 530, 684, 420); c.curve_to(610, 452, 414, 452, 340, 420); c.close_path()
    paint(c, bowl, 420, 572)
    def rim(c): c.save(); c.translate(512, 424); c.scale(176, 28); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    paint(c, rim, 396, 452, shadow=False, grad=dark_gold(396, 452))
    # water
    for y, w in ((790, 520), (822, 380)):
        def wave(c, y=y, w=w): rrect(c, 512 - w / 2, y, w, 14, 7)
        paint(c, wave, y, y + 14, shadow=False, edge=False, grad=dark_gold(y, y + 14))
    sparkle(c, 190, 240, 30); sparkle(c, 840, 220, 24); sparkle(c, 860, 420, 12); sparkle(c, 160, 420, 12)
    save(s, 'nyss')

# ---------------- PV Family: family tree with a heart ----------------
def pv_family():
    s, c = new(); glow(c, 512, 400, 400, .36)
    def canopy(c):
        for (x, y, r) in ((512, 300, 140), (386, 350, 112), (638, 350, 112), (330, 452, 92), (694, 452, 92), (440, 470, 112), (584, 470, 112), (512, 410, 130)):
            c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)
    c.save(); c.translate(0, 12); canopy(c); c.set_source_rgba(0, 0, 0, .16); c.fill(); c.restore()
    c.save(); c.set_fill_rule(cairo.FILL_RULE_WINDING); canopy(c); c.set_source(gold(160, 590)); c.fill(); c.restore()
    cut(c, lambda c: heart(c, 512, 410, 150))
    # small round fruits = the family
    for (x, y, r) in ((372, 330, 20), (650, 330, 20), (330, 470, 17), (694, 470, 17), (512, 222, 19)):
        c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(.5, .3, .05, .38); c.fill()
    def trunk(c):
        c.move_to(482, 560); c.curve_to(484, 640, 474, 712, 404, 780); c.line_to(460, 780); c.curve_to(486, 750, 500, 730, 512, 712)
        c.curve_to(524, 730, 538, 750, 564, 780); c.line_to(620, 780); c.curve_to(550, 712, 540, 640, 542, 560); c.close_path()
    paint(c, trunk, 560, 780, grad=dark_gold(560, 780))
    ground(c, 806, 640)
    sparkle(c, 190, 220, 30); sparkle(c, 848, 200, 22); sparkle(c, 864, 640, 13); sparkle(c, 160, 640, 13)
    save(s, 'pv-family')

# ---------------- PMN: home roof and a PMN monogram ----------------
def pmn():
    s, c = new(); glow(c, 512, 500, 400, .34)
    def chimney(c): rrect(c, 640, 250, 52, 110, 8)
    paint(c, chimney, 250, 360)
    def roof(c):
        c.move_to(212, 452); c.line_to(512, 228); c.line_to(812, 452); c.line_to(770, 482); c.line_to(512, 290); c.line_to(254, 482); c.close_path()
    paint(c, roof, 228, 482)
    paint(c, lambda c: heart(c, 512, 392, 92), 340, 440)
    c.select_font_face('Lora', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(232)
    xb, yb, w, h, xa, ya = c.text_extents('PMN'); x = 512 - w / 2 - xb; y = 690
    for i, a in ((12, .12), (7, .14)):
        c.move_to(x, y + i); c.text_path('PMN'); c.set_source_rgba(0, 0, 0, a); c.fill()
    c.move_to(x, y); c.text_path('PMN'); c.set_source(gold(520, 700)); c.fill_preserve(); c.set_source_rgba(.45, .28, .05, .35); c.set_line_width(3); c.stroke()
    def flour(c): c.move_to(300, 758); c.curve_to(400, 744, 470, 752, 498, 760); c.line_to(512, 744); c.line_to(526, 760); c.curve_to(554, 752, 624, 744, 724, 758); c.curve_to(624, 772, 554, 768, 526, 772); c.line_to(512, 788); c.line_to(498, 772); c.curve_to(470, 768, 400, 772, 300, 758); c.close_path()
    paint(c, flour, 740, 790, shadow=False)
    sparkle(c, 190, 250, 30); sparkle(c, 852, 250, 20); sparkle(c, 870, 560, 12); sparkle(c, 154, 560, 12)
    save(s, 'pmn')

# ---------------- Finance: coins with ₹ and a rising arrow ----------------
def finance():
    s, c = new(); glow(c, 560, 470, 420, .36)
    # rising line
    pts = [(196, 560), (330, 470), (440, 520), (600, 340), (742, 236)]
    c.save(); c.translate(0, 10); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgba(0, 0, 0, .18); c.set_line_width(36); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.restore()
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source(gold(220, 560, 200, 760)); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    def head(c): c.move_to(820, 176); c.line_to(796, 300); c.line_to(690, 200); c.close_path()
    paint(c, head, 176, 300)
    # coin stack
    for i in range(5):
        y = 780 - i * 46
        def side(c, y=y): c.move_to(222, y - 20); c.line_to(222, y + 14); c.curve_to(222, y + 50, 438, y + 50, 438, y + 14); c.line_to(438, y - 20); c.close_path()
        paint(c, side, y - 20, y + 50, shadow=(i == 0), grad=dark_gold(y - 20, y + 50))
        def top(c, y=y): c.save(); c.translate(330, y - 20); c.scale(108, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        paint(c, top, y - 54, y + 14, shadow=False)
    # big coin
    def coin(c): c.arc(632, 610, 178, 0, 2 * math.pi)
    paint(c, coin, 432, 788)
    c.arc(632, 610, 146, 0, 2 * math.pi); c.set_source_rgba(.45, .28, .05, .45); c.set_line_width(7); c.stroke()
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(210)
    xb, yb, w, h, xa, ya = c.text_extents('₹'); x = 632 - w / 2 - xb; y = 610 - h / 2 - yb
    c.move_to(x + 4, y + 6); c.text_path('₹'); c.set_source_rgba(1, .95, .75, .55); c.fill()
    c.move_to(x, y); c.text_path('₹'); c.set_source(dark_gold(y - h, y)); c.fill()
    sparkle(c, 190, 230, 30); sparkle(c, 890, 420, 18); sparkle(c, 870, 830, 13)
    save(s, 'finance')

# ---------------- PRs Account: ledger with ₹ ----------------
def prs_account():
    s, c = new(); glow(c, 512, 500, 400, .34)
    def pages(c): rrect(c, 330, 236, 420, 560, 26)
    paint(c, pages, 236, 796, grad=gold(236, 796))
    for k in range(9):
        y = 270 + k * 58; c.move_to(722, y); c.line_to(744, y); c.set_source_rgba(.45, .28, .05, .35); c.set_line_width(3); c.stroke()
    def cover(c): rrect(c, 290, 216, 420, 560, 26)
    paint(c, cover, 216, 776, grad=gold(216, 776))
    def spine(c): rrect(c, 290, 216, 74, 560, 22)
    paint(c, spine, 216, 776, shadow=False, grad=dark_gold(216, 776))
    for y in (280, 712):
        c.move_to(300, y); c.line_to(354, y); c.set_source_rgba(1, .93, .7, .55); c.set_line_width(6); c.stroke()
    c.arc(538, 470, 112, 0, 2 * math.pi); c.set_source_rgb(*hx(GREEN_CUT)); c.fill()
    c.arc(538, 470, 112, 0, 2 * math.pi); c.set_source_rgba(1, .9, .6, .5); c.set_line_width(5); c.stroke()
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(150)
    xb, yb, w, h, xa, ya = c.text_extents('₹'); x = 538 - w / 2 - xb; y = 470 - h / 2 - yb
    c.move_to(x, y); c.text_path('₹'); c.set_source(gold(y - h, y)); c.fill()
    for y in (640, 682):
        c.move_to(440, y); c.line_to(640, y); c.set_source_rgba(.45, .28, .05, .4); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    def ribbon(c): c.move_to(640, 206); c.line_to(684, 206); c.line_to(684, 330); c.line_to(662, 308); c.line_to(640, 330); c.close_path()
    paint(c, ribbon, 206, 330, grad=dark_gold(206, 330))
    sparkle(c, 190, 240, 30); sparkle(c, 840, 250, 22); sparkle(c, 860, 600, 13)
    save(s, 'prs-account')

# ---------------- PVBG: gold LPG cylinder with a burner flame (PRs One tile only; the PVBG app keeps its own logo) ----------------
def pvbg():
    s, c = new(); glow(c, 470, 520, 420, .34); glow(c, 790, 600, 190, .5)
    cx, hw = 452, 158
    def foot(c): rrect(c, cx - hw + 18, 812, 2 * hw - 36, 58, 16)
    paint(c, foot, 812, 870, grad=dark_gold(812, 870))
    def body(c):
        c.move_to(cx - hw, 796); c.line_to(cx - hw, 430); c.curve_to(cx - hw, 342, cx - 84, 318, cx, 318); c.curve_to(cx + 84, 318, cx + hw, 342, cx + hw, 430)
        c.line_to(cx + hw, 796); c.curve_to(cx + hw, 850, cx - hw, 850, cx - hw, 796); c.close_path()
    paint(c, body, 318, 846, grad=gold(318, 846, cx - hw, cx + hw))
    # soft shine down the left side
    c.save(); body(c); c.clip(); g = cairo.LinearGradient(cx - hw, 0, cx + hw, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(.2, 1, .98, .88, .38); g.add_color_stop_rgba(.34, 1, 1, 1, 0); c.set_source(g); c.paint(); c.restore()
    for y in (470, 760):
        c.move_to(cx - hw + 4, y); c.curve_to(cx - 60, y + 14, cx + 60, y + 14, cx + hw - 4, y); c.set_source_rgba(.45, .28, .05, .42); c.set_line_width(7); c.stroke()
    # shroud with the handle hole, valve inside
    def shroud(c): rrect(c, cx - 104, 186, 208, 164, 34)
    paint(c, shroud, 186, 350)
    cut(c, lambda c: rrect(c, cx - 66, 214, 132, 62, 26))
    paint(c, lambda c: rrect(c, cx - 22, 250, 44, 40, 8), 250, 290, shadow=False, grad=dark_gold(250, 290))
    # PV on the body
    c.select_font_face('Lora', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(196)
    xb, yb, w, h, xa, ya = c.text_extents('PV'); x = cx - w / 2 - xb; y = 690
    c.move_to(x + 3, y + 5); c.text_path('PV'); c.set_source_rgba(1, .95, .75, .5); c.fill()
    c.move_to(x, y); c.text_path('PV'); c.set_source_rgb(*hx(GREEN_CUT)); c.fill()
    # burner flame
    fx, fb = 790, 742
    def flame(c, k=1.0):
        c.move_to(fx, fb); c.curve_to(fx - 112 * k, fb - 10, fx - 118 * k, fb - 150 * k, fx - 40 * k, fb - 236 * k)
        c.curve_to(fx - 34 * k, fb - 170 * k, fx - 4 * k, fb - 150 * k, fx + 8 * k, fb - 178 * k)
        c.curve_to(fx + 18 * k, fb - 236 * k, fx + 4 * k, fb - 268 * k, fx + 30 * k, fb - 306 * k)
        c.curve_to(fx + 120 * k, fb - 214 * k, fx + 120 * k, fb - 20, fx, fb); c.close_path()
    paint(c, flame, fb - 306, fb)
    g = cairo.LinearGradient(0, fb - 180, 0, fb); g.add_color_stop_rgba(0, 1, .99, .9, .95); g.add_color_stop_rgba(1, 1, .9, .62, .9)
    c.save(); c.translate(fx, fb); c.scale(.5, .5); c.translate(-fx, -fb); flame(c); c.restore(); c.set_source(g); c.fill()
    def burner(c): rrect(c, fx - 96, fb + 8, 192, 30, 12)
    paint(c, burner, fb + 8, fb + 38, grad=dark_gold(fb + 8, fb + 38))
    sparkle(c, 176, 250, 30); sparkle(c, 860, 262, 20); sparkle(c, 170, 620, 13)
    save(s, 'pvbg-gold')

which = sys.argv[1:] or ['all']
for name, fn in (('head-office', head_office), ('social-workers', social), ('medical-camps', medical), ('higher-education', higher_edu), ('nyss', nyss), ('pv-family', pv_family), ('pmn', pmn), ('finance', finance), ('prs-account', prs_account), ('pvbg-gold', pvbg)):
    if 'all' in which or name in which: fn()
print('ok')
