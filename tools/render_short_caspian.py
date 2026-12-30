"""Short format (12-18 s): hook visible at frame 0, one fact, last beat = hook again (seamless loop)."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

K.HOOK_AT_START = True
DUR = 16.5
HOOK = dict(small="BU, DƏNİZ DEYİL!", big="*XƏZƏR*\ngöldür!", size=150)
BEATS = [
    dict(start=0.0, end=2.8, **HOOK),
    dict(start=2.8, end=5.4, small="DÜNYANIN", big="*ən böyük*\ngölü!", size=130),
    dict(start=5.4, end=8.0, small="SAHƏSİ", big="*371 000*\nkm²", size=130),
    dict(start=8.0, end=10.6, small="ALMANİYADAN DA", big="daha\n*böyükdür!*", size=130),
    dict(start=10.6, end=13.4, small="AMMA ƏN MARAQLISI…", big="dünyadakı göl\nsuyunun *40%-i*\nondadır!", size=110),
    dict(start=13.4, end=99, **HOOK),
]
END_Q = None

CASPIAN = [(0.45, 0.0), (0.7, 0.03), (0.9, 0.12), (0.86, 0.25), (0.66, 0.31), (0.6, 0.42), (0.72, 0.55),
           (0.8, 0.68), (0.76, 0.82), (0.63, 0.95), (0.45, 1.0), (0.3, 0.94), (0.27, 0.8), (0.35, 0.65),
           (0.3, 0.5), (0.38, 0.4), (0.24, 0.3), (0.08, 0.2), (0.14, 0.07)]
rnd = random.Random(30)
BUB = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), rnd.choice([1, 2]), rnd.random()) for _ in range(40)]


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.01, 0.04, 0.12)
    g.add_color_stop_rgb(1, 0.0, 0.1, 0.2)
    cr.set_source(g); cr.paint()
    for k in range(6):
        y0 = 900 + k * 180
        cr.move_to(0, y0)
        for x in range(0, W + 40, 30):
            cr.line_to(x, y0 + 18 * math.sin(x / 110 + 2 * math.pi * ph * (k % 3 + 1)))
        cr.set_source_rgba(0.3, 0.7, 1, 0.06); cr.set_line_width(6); cr.stroke()
    for x, y0, r, c, o in BUB:
        y = (y0 - ph * c * H) % H
        cr.arc(x + 12 * math.sin(2 * math.pi * (ph * 3 + o)), y, r, 0, 2 * math.pi)
        cr.set_source_rgba(0.6, 0.85, 1, 0.25); cr.set_line_width(3); cr.stroke()


def window(t, a, b, f=0.2):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def caspian_path(cr, w=420, h=720):
    pts = [((x - 0.5) * w, (y - 0.5) * h) for x, y in CASPIAN]
    n = len(pts)
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    cr.move_to(*mids[-1])
    for i in range(n):
        cr.curve_to(pts[i][0], pts[i][1], pts[i][0], pts[i][1], *mids[i])
    cr.close_path()


def lake(cr, a, t, fill=1.0, label=None, sea_cross=False):
    cr.save()
    cr.rotate(0.04 * math.sin(t * 1.5))
    caspian_path(cr)
    cr.set_source_rgba(0.85, 0.75, 0.5, a); cr.set_line_width(26); cr.stroke_preserve()
    cr.save(); cr.clip()
    top = 360 - 720 * fill
    g = cairo.LinearGradient(0, -360, 0, 360)
    g.add_color_stop_rgba(0, 0.25, 0.65, 0.95, a); g.add_color_stop_rgba(1, 0.05, 0.3, 0.65, a)
    cr.move_to(-300, 400); cr.line_to(-300, top)
    for x in range(-300, 320, 20):
        cr.line_to(x, top + 10 * math.sin(x / 40 + t * 5))
    cr.line_to(300, 400); cr.close_path()
    cr.set_source(g); cr.fill()
    for k in range(5):  # glints
        q = (t * 0.8 + k / 5) % 1
        cr.move_to(-120 + k * 50, -250 + k * 120); cr.rel_line_to(40 * (1 - q) + 10, 0)
        cr.set_source_rgba(1, 1, 1, 0.5 * a * (1 - q)); cr.set_line_width(5); cr.stroke()
    cr.restore()
    cr.restore()
    if sea_cross:  # "SEA" crossed out → LAKE
        cr.save(); cr.translate(300, -330); cr.rotate(-0.15)
        K.centered(cr, "DƏNİZ", 0, 0, 60, (0.9, 0.9, 1), a)
        cr.move_to(-120, -20); cr.line_to(120, -20)
        cr.set_source_rgba(1, 0.3, 0.3, a); cr.set_line_width(12); cr.stroke()
        K.centered(cr, "GÖL ✓", 0, 80, 64, (1, 0.82, 0.2), a)
        cr.restore()


def medal(cr, a, t):
    cr.save(); cr.scale(0.8, 0.8); lake(cr, a * 0.9, t); cr.restore()
    cr.save(); cr.translate(250, -250); cr.rotate(0.1 * math.sin(t * 4))
    cr.arc(0, 0, 120, 0, 2 * math.pi); cr.set_source_rgba(1, 0.8, 0.25, a); cr.fill()
    cr.arc(0, 0, 92, 0, 2 * math.pi); cr.set_source_rgba(1, 0.9, 0.45, a); cr.fill()
    K.centered(cr, "#1", 0, 36, 100, (0.55, 0.35, 0.05), a, shadow=False)
    cr.restore()


def bars(cr, a, t):
    k = ease_out((t - 8.1) / 1.4)
    for i, (lab, val, col) in enumerate((("XƏZƏR", 1.0, (0.25, 0.65, 0.95)), ("ALMANİYA", 0.96, (0.75, 0.75, 0.8)))):
        x = -180 + i * 360
        hgt = 560 * val * k
        cr.rectangle(x - 110, 300 - hgt, 220, hgt)
        cr.set_source_rgba(*col, a); cr.fill()
        K.centered(cr, lab, x, 380, 52, (1, 1, 1), a)


def pie(cr, a, t):
    k = ease_out((t - 10.7) / 1.6)
    cr.arc(0, 0, 300, 0, 2 * math.pi); cr.set_source_rgba(0.35, 0.4, 0.5, a); cr.fill()
    cr.move_to(0, 0); cr.arc(0, 0, 300, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.4 * k); cr.close_path()
    cr.set_source_rgba(0.25, 0.65, 0.95, a); cr.fill()
    K.centered(cr, f"{int(40 * k)}%", 0, 40, 130, (1, 1, 1), a)


def illustration(cr, t, vis):
    cx, cy = W / 2, 1290 + 14 * math.sin(2 * math.pi * t / DUR * 4)
    cr.save(); cr.translate(cx, cy); cr.scale(1.15, 1.15)
    fill = 1.0
    if 5.4 <= t < 8.2:
        fill = 0.15 + 0.85 * ease_out((t - 5.5) / 2.0)
    parts = [
        (window(t, -1, 2.8), lambda al: lake(cr, al, t, sea_cross=True)),
        (window(t, 2.8, 5.4), lambda al: medal(cr, al, t)),
        (window(t, 5.4, 8.0), lambda al: lake(cr, al, t, fill=fill)),
        (window(t, 8.0, 10.6), lambda al: bars(cr, al, t)),
        (window(t, 10.6, 13.4), lambda al: pie(cr, al, t)),
        (window(t, 13.4, 99), lambda al: lake(cr, al, t, sea_cross=True)),
    ]
    for wgt, fn in parts:
        if wgt > 0.001:
            cr.save(); z = 0.8 + 0.2 * wgt; cr.scale(z, z); fn(wgt); cr.restore()
    cr.restore()


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        K.stills(sys.argv[2], [float(x) for x in sys.argv[3:]], DUR, background, illustration, BEATS, END_Q)
    else:
        sys.exit(K.render(sys.argv[1], DUR, background, illustration, BEATS, END_Q))
