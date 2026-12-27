import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

DUR = 36.0
BEATS = [
    dict(start=0.0, end=2.6, small="BİR SANİYƏ DAYAN!", big="*2 illik* səfər\n*5 il* çəkdi!"),
    dict(start=2.6, end=5.2, small="BU GÜN, 27 DEKABR 1831", big="*Bigl* gəmisi\nyola düşdü"),
    dict(start=5.2, end=8.0, small="GƏMİDƏ", big="*22 yaşlı*\nDarvin vardı"),
    dict(start=8.0, end=10.8, small="GƏMİNİN UZUNLUĞU", big="cəmi\n*27 metr!*"),
    dict(start=10.8, end=13.6, small="AMMA İÇİNDƏ…", big="*22* dəqiq\nsaat vardı!"),
    dict(start=13.6, end=16.4, small="ANBARDA İSƏ", big="*6000-ə* yaxın\nkonserv qutusu"),
    dict(start=16.4, end=19.6, small="DARVİN İSƏ…", big="dənizdə\n*ürəyi bulanırdı*"),
    dict(start=19.6, end=22.6, small="1835-Cİ İLDƏ", big="*Qalapaqos*\nadalarına çatdı"),
    dict(start=22.6, end=25.8, small="AMMA ƏN MARAQLISI…", big="*1500-dən çox*\nnöv topladı!"),
    dict(start=25.8, end=29.0, small="ONLARIN YÜZLƏRLƏSİ", big="Avropada\n*heç görülməmişdi*"),
    dict(start=29.0, end=32.2, small="VƏ BU SƏFƏR", big="*təkamül*\nnəzəriyyəsinin\nbaşlanğıcı oldu"),
    dict(start=32.2, end=34.6, small="2 İL DEYİL, 5 İL!", big="Bir səyahət\n*dünyanı dəyişdi*"),
]
END_Q = (32.6, "Sən gedərdin? Şərhdə yaz!")

rnd = random.Random(31)
GULLS = [(rnd.uniform(0, W), rnd.uniform(150, 700), rnd.choice([1, 2]), rnd.random()) for _ in range(6)]


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.04, 0.12, 0.3)
    g.add_color_stop_rgb(0.75, 0.25, 0.45, 0.7)
    cr.set_source(g)
    cr.paint()
    # clouds drifting (period = dur)
    for k in range(4):
        x = (k * 330 + ph * W * (1 + k % 2)) % (W + 400) - 200
        y = 120 + k * 150
        for dx, r in ((0, 60), (60, 80), (130, 60)):
            cr.arc(x + dx, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.18)
        cr.fill()
    # gulls
    for x0, y, c, o in GULLS:
        x = (x0 + ph * c * W) % W
        fl = 12 * math.sin(2 * math.pi * (ph * 30 + o))
        cr.move_to(x - 30, y - fl); cr.curve_to(x - 15, y - 20, x - 5, y - 10, x, y)
        cr.curve_to(x + 5, y - 10, x + 15, y - 20, x + 30, y - fl)
        cr.set_source_rgba(0.2, 0.25, 0.3, 0.7); cr.set_line_width(5); cr.stroke()
    # sea with periodic waves
    for layer, (base, col, amp, cyc) in enumerate(((1560, (0.1, 0.35, 0.6), 20, 2), (1650, (0.06, 0.25, 0.5), 26, 3), (1760, (0.03, 0.17, 0.38), 32, 4))):
        cr.move_to(0, H)
        for x in range(0, W + 40, 30):
            cr.line_to(x, base + amp * math.sin(x / 90 + 2 * math.pi * ph * cyc * (1 if layer % 2 else -1)))
        cr.line_to(W, H); cr.close_path()
        cr.set_source_rgb(*col); cr.fill()


def window(t, a, b, f=0.25):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def rounded(cr, x, y, w, h, r):
    cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def ship(cr, a, t, rock=0.06, green=False):
    cr.save()
    cr.rotate(rock * math.sin(t * 2.2))
    # hull
    cr.move_to(-300, 40); cr.line_to(300, 40); cr.line_to(230, 160); cr.line_to(-240, 160); cr.close_path()
    cr.set_source_rgba(0.35, 0.2, 0.1, a); cr.fill()
    cr.rectangle(-290, 60, 570, 18); cr.set_source_rgba(0.9, 0.8, 0.5, a); cr.fill()
    for i in range(6):
        cr.rectangle(-200 + i * 75, 95, 26, 22); cr.set_source_rgba(0.15, 0.1, 0.05, a); cr.fill()
    # masts and sails
    for mx, h in ((-170, 420), (0, 500), (170, 380)):
        cr.rectangle(mx - 7, 40 - h, 14, h); cr.set_source_rgba(0.4, 0.25, 0.12, a); cr.fill()
        for j in range(3):
            y0 = 40 - h + 30 + j * (h - 80) / 3
            bulge = 25 + 10 * math.sin(t * 3 + mx)
            cr.move_to(mx - 95 + j * 8, y0); cr.line_to(mx + 95 - j * 8, y0)
            cr.curve_to(mx + 95 - j * 8 + bulge * 0.3, y0 + 50, mx + 90 - j * 8, y0 + 90, mx + 85 - j * 8, y0 + 100)
            cr.line_to(mx - 85 + j * 8, y0 + 100)
            cr.curve_to(mx - 90 + j * 8, y0 + 90, mx - 95 + j * 8 + bulge * 0.3, y0 + 50, mx - 95 + j * 8, y0)
            cr.set_source_rgba(0.98, 0.96, 0.9, a); cr.fill()
    # flag
    cr.move_to(0, -460); cr.line_to(70 + 10 * math.sin(t * 6), -440); cr.line_to(0, -420); cr.close_path()
    cr.set_source_rgba(0.85, 0.2, 0.2, a); cr.fill()
    if green:  # seasick passenger on deck
        cr.arc(-250, 0, 32, 0, 2 * math.pi); cr.set_source_rgba(0.55, 0.85, 0.4, a); cr.fill()
        for s in (-1, 1):
            cr.move_to(-250 + s * 14 - 8, -8); cr.line_to(-250 + s * 14 + 8, 0)
            cr.move_to(-250 + s * 14 + 8, -8); cr.line_to(-250 + s * 14 - 8, 0)
        cr.set_source_rgba(0.1, 0.2, 0.1, a); cr.set_line_width(4); cr.stroke()
        cr.move_to(-265, 16); cr.curve_to(-255, 8, -245, 24, -235, 16); cr.stroke()
    cr.restore()


def calendar(cr, a, t):
    rounded(cr, -170, -190, 340, 380, 28)
    cr.set_source_rgba(1, 1, 1, a); cr.fill()
    rounded(cr, -170, -190, 340, 110, 28)
    cr.set_source_rgba(0.9, 0.25, 0.3, a); cr.fill()
    K.centered(cr, "DEKABR", 0, -118, 50, (1, 1, 1), a, shadow=False)
    K.centered(cr, "27", 0, 90, 170, (0.1, 0.12, 0.2), a, scale=1 + 0.06 * math.sin(t * 5), shadow=False)
    yr = int(2026 - 195 * ease_out((t - 2.8) / 1.8))
    K.centered(cr, str(yr), 0, 165, 50, (0.4, 0.4, 0.5), a, shadow=False)


def explorer(cr, a, t):
    # generic young explorer figure (not a likeness)
    cr.save(); cr.translate(0, 10 * math.sin(t * 4))
    cr.arc(0, -150, 70, 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.8, 0.65, a); cr.fill()
    cr.rectangle(-95, -240, 190, 30); cr.set_source_rgba(0.2, 0.15, 0.1, a); cr.fill()
    rounded(cr, -60, -310, 120, 80, 14); cr.fill()
    rounded(cr, -110, -70, 220, 260, 40); cr.set_source_rgba(0.2, 0.3, 0.55, a); cr.fill()
    cr.save(); cr.translate(140, -40); cr.rotate(-0.6 + 0.3 * math.sin(t * 5))  # waving arm with net
    cr.rectangle(-15, -10, 30, 150); cr.set_source_rgba(0.2, 0.3, 0.55, a); cr.fill()
    cr.move_to(0, 140); cr.line_to(0, 260); cr.set_source_rgba(0.5, 0.35, 0.2, a); cr.set_line_width(8); cr.stroke()
    cr.arc(0, 300, 45, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.8 * a); cr.set_line_width(5); cr.stroke()
    cr.restore()
    cr.restore()
    cr.arc(-200, -250, 80, 0, 2 * math.pi); cr.set_source_rgba(1, 0.8, 0.2, a); cr.fill()
    K.centered(cr, "22", -200, -222, 80, (0.4, 0.25, 0.05), a, shadow=False)


def ruler(cr, a, t):
    cr.save(); cr.scale(0.75, 0.75); ship(cr, a, t, rock=0.02); cr.restore()
    k = ease_out((t - 8.2) / 1.2)
    y = 230
    cr.move_to(-260, y); cr.line_to(-260 + 520 * k, y)
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(10); cr.stroke()
    for s in (-260, -260 + 520 * k):
        cr.move_to(s, y - 30); cr.line_to(s, y + 30); cr.stroke()
    K.centered(cr, f"{int(27 * k)} m", 0, y + 110, 90, (1, 1, 1), a)


def clocks(cr, a, t):
    n = min(22, int(22 * ease_out((t - 10.9) / 1.4)) + 1)
    for i in range(n):
        x = -330 + (i % 6) * 132
        y = -250 + (i // 6) * 132
        cr.arc(x, y, 54, 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.85, 0.55, a); cr.fill_preserve()
        cr.set_source_rgba(0.5, 0.35, 0.1, a); cr.set_line_width(6); cr.stroke()
        ang = t * 3 + i
        cr.move_to(x, y); cr.line_to(x + 38 * math.sin(ang), y - 38 * math.cos(ang))
        cr.move_to(x, y); cr.line_to(x + 24 * math.sin(ang / 12), y - 24 * math.cos(ang / 12))
        cr.set_source_rgba(0.15, 0.1, 0.05, a); cr.set_line_width(5); cr.stroke()
    K.centered(cr, str(n), 0, 330, 110, (1, 1, 1), a)


def cans(cr, a, t):
    n = int(6000 * ease_out((t - 13.8) / 2.0))
    shown = min(30, n // 200 + 1)
    for i in range(shown):
        x = -300 + (i % 6) * 120
        y = 220 - (i // 6) * 100
        rounded(cr, x - 45, y - 45, 90, 90, 12)
        cr.set_source_rgba(0.75, 0.78, 0.82, a); cr.fill()
        cr.rectangle(x - 45, y - 18, 90, 36); cr.set_source_rgba(0.85, 0.25, 0.2, a); cr.fill()
    K.centered(cr, f"{n:,}".replace(",", " "), 0, -330, 110, (1, 1, 1), a)


def island(cr, a, t):
    cr.save(); cr.scale(1.4, 0.55); cr.arc(0, 180, 300, math.pi, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.85, 0.75, 0.5, a); cr.fill()
    # palm
    cr.move_to(-150, 90); cr.curve_to(-170, -40, -130, -150, -110, -230)
    cr.set_source_rgba(0.45, 0.3, 0.15, a); cr.set_line_width(22); cr.stroke()
    for k in range(5):
        ang = -math.pi / 2 + (k - 2) * 0.55 + 0.08 * math.sin(t * 3 + k)
        cr.move_to(-110, -230); cr.curve_to(-110 + 80 * math.cos(ang - 0.3), -230 + 80 * math.sin(ang - 0.3), -110 + 150 * math.cos(ang), -230 + 150 * math.sin(ang), -110 + 200 * math.cos(ang + 0.4), -230 + 200 * math.sin(ang + 0.4) + 40)
        cr.set_source_rgba(0.2, 0.6, 0.25, a); cr.set_line_width(18); cr.stroke()
    # tortoise walking
    tx = 80 + 40 * math.sin(t * 0.8)
    cr.save(); cr.translate(tx, 60); cr.scale(1, 0.75)
    cr.arc(0, 0, 90, math.pi, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.35, 0.4, 0.25, a); cr.fill()
    cr.arc(tx + 100, 30, 26, 0, 2 * math.pi); cr.set_source_rgba(0.5, 0.45, 0.35, a); cr.fill()
    for lx in (-50, 40):
        cr.rectangle(tx + lx, 50 + 6 * math.sin(t * 6 + lx), 26, 30); cr.fill()
    # finches hopping
    for k in range(3):
        fx, fy = 200 + k * 60, -20 - abs(40 * math.sin(t * 5 + k))
        cr.arc(fx, fy, 18, 0, 2 * math.pi); cr.set_source_rgba(0.3, 0.25, 0.2, a); cr.fill()
        cr.move_to(fx + 16, fy - 4); cr.line_to(fx + 32, fy); cr.line_to(fx + 16, fy + 4)
        cr.set_source_rgba(0.95, 0.7, 0.2, a); cr.fill()


def jars(cr, a, t):
    n = int(1500 * ease_out((t - 22.8) / 2.0))
    shown = min(18, n // 85 + 1)
    cols = [(0.4, 0.8, 0.5), (0.9, 0.6, 0.3), (0.5, 0.6, 0.95), (0.9, 0.4, 0.5)]
    for i in range(shown):
        x = -300 + (i % 6) * 120
        y = 220 - (i // 6) * 140
        rounded(cr, x - 42, y - 60, 84, 120, 16)
        cr.set_source_rgba(0.8, 0.95, 1, 0.55 * a); cr.fill()
        cr.rectangle(x - 46, y - 72, 92, 18); cr.set_source_rgba(0.5, 0.35, 0.2, a); cr.fill()
        cr.arc(x, y + 10 + 6 * math.sin(t * 3 + i), 22, 0, 2 * math.pi)
        cr.set_source_rgba(*cols[i % 4], a); cr.fill()
    K.centered(cr, f"{n:,}+".replace(",", " "), 0, -320, 110, (1, 1, 1), a)


def magnifier(cr, a, t):
    # unknown beetle under a magnifying glass
    bx, by = 30 * math.sin(t * 1.5), 20 * math.cos(t * 1.3)
    cr.save(); cr.translate(bx, by)
    cr.save(); cr.scale(1, 1.3); cr.arc(0, 0, 70, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.1, 0.5, 0.35, a); cr.fill()
    cr.move_to(0, -90); cr.line_to(0, 90); cr.set_source_rgba(0.05, 0.2, 0.15, a); cr.set_line_width(5); cr.stroke()
    for s in (-1, 1):
        for k in range(3):
            cr.move_to(s * 60, -40 + k * 40); cr.line_to(s * (110 + 10 * math.sin(t * 9 + k)), -60 + k * 50)
    cr.set_line_width(7); cr.stroke()
    cr.restore()
    cr.save(); cr.translate(60 * math.cos(t * 0.9), 40 * math.sin(t * 0.9))
    cr.arc(0, 0, 190, 0, 2 * math.pi); cr.set_source_rgba(0.8, 0.95, 1, 0.25 * a); cr.fill_preserve()
    cr.set_source_rgba(0.3, 0.3, 0.35, a); cr.set_line_width(22); cr.stroke()
    cr.move_to(135, 135); cr.line_to(300, 300); cr.set_line_width(40); cr.stroke()
    cr.restore()
    K.centered(cr, "?", 240, -170, 150, (1, 0.85, 0.2), a)


def tree(cr, a, t):
    k = ease_out((t - 29.1) / 2.4)
    def branch(x, y, ang, L, depth):
        if depth == 0 or L < 12:
            cr.arc(x, y, 14, 0, 2 * math.pi)
            cr.set_source_rgba(0.3 + 0.1 * depth, 0.8, 0.45, a); cr.fill()
            return
        grow = clamp(k * 5 - (5 - depth))
        if grow <= 0:
            return
        x2, y2 = x + L * grow * math.cos(ang), y + L * grow * math.sin(ang)
        cr.move_to(x, y); cr.line_to(x2, y2)
        cr.set_source_rgba(0.45, 0.3, 0.15, a); cr.set_line_width(depth * 4); cr.stroke()
        if grow >= 1:
            sway = 0.05 * math.sin(t * 2 + depth)
            branch(x2, y2, ang - 0.45 + sway, L * 0.72, depth - 1)
            branch(x2, y2, ang + 0.45 + sway, L * 0.72, depth - 1)
    branch(0, 300, -math.pi / 2, 200, 5)


def globe(cr, a, t):
    cr.arc(0, 0, 250, 0, 2 * math.pi)
    cr.set_source_rgba(0.2, 0.45, 0.8, a); cr.fill()
    rot = t * 0.6
    for k in range(5):
        x = 250 * math.sin(rot + k * 1.3)
        if math.cos(rot + k * 1.3) > 0:
            cr.save(); cr.translate(x * 0.8, -120 + k * 60); cr.scale(1, 0.6)
            cr.arc(0, 0, 50 + 15 * (k % 2), 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(0.35, 0.7, 0.35, a); cr.fill()
    cr.arc(0, 0, 250, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, 0.5 * a); cr.set_line_width(6); cr.stroke()
    q = (t * 0.5) % 1
    ang = 2 * math.pi * q
    cr.arc(0, 0, 290, -math.pi / 2, -math.pi / 2 + ang)
    cr.set_source_rgba(1, 0.85, 0.2, a); cr.set_line_width(10); cr.set_dash([22, 14]); cr.stroke(); cr.set_dash([])
    sx, sy = 290 * math.cos(-math.pi / 2 + ang), 290 * math.sin(-math.pi / 2 + ang)
    cr.save(); cr.translate(sx, sy); cr.scale(0.15, 0.15); ship(cr, a, t, rock=0.0); cr.restore()


def illustration(cr, t, vis):
    if vis <= 0.001:
        return
    cx, cy = W / 2, 1210 + 18 * math.sin(t * 1.6)
    cr.save(); cr.translate(cx, cy)
    sc = (ease_back(vis) if t < 2 else vis) * 1.0
    cr.scale(max(sc, 0.001), max(sc, 0.001))
    parts = [
        (window(t, -1, 2.6), lambda al: ship(cr, al, t)),
        (window(t, 2.6, 5.2), lambda al: calendar(cr, al, t)),
        (window(t, 5.2, 8.0), lambda al: explorer(cr, al, t)),
        (window(t, 8.0, 10.8), lambda al: ruler(cr, al, t)),
        (window(t, 10.8, 13.6), lambda al: clocks(cr, al, t)),
        (window(t, 13.6, 16.4), lambda al: cans(cr, al, t)),
        (window(t, 16.4, 19.6), lambda al: ship(cr, al, t, rock=0.22, green=True)),
        (window(t, 19.6, 22.6), lambda al: island(cr, al, t)),
        (window(t, 22.6, 25.8), lambda al: jars(cr, al, t)),
        (window(t, 25.8, 29.0), lambda al: magnifier(cr, al, t)),
        (window(t, 29.0, 32.2), lambda al: tree(cr, al, t)),
        (window(t, 32.2, 99), lambda al: globe(cr, al, t)),
    ]
    for wgt, fn in parts:
        if wgt > 0.001:
            cr.save(); z = 0.75 + 0.25 * wgt; cr.scale(z, z); fn(wgt); cr.restore()
    cr.restore()


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        K.stills(sys.argv[2], [float(x) for x in sys.argv[3:]], DUR, background, illustration, BEATS, END_Q)
    else:
        sys.exit(K.render(sys.argv[1], DUR, background, illustration, BEATS, END_Q))
