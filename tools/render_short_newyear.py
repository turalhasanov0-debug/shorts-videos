"""Short format: New Year takes 26 hours to cross the planet."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

K.HOOK_AT_START = True
DUR = 16.5
HOOK = dict(small="YENİ İL BİR ANDA GƏLMİR!", big="*26 saat*\nçəkir!", size=150)
BEATS = [
    dict(start=0.0, end=2.8, **HOOK),
    dict(start=2.8, end=5.4, small="İLK GƏLDİYİ YER", big="*Kiribati*\nadaları", size=130),
    dict(start=5.4, end=8.0, small="BAKI VAXTI İLƏ", big="bu gün\nsaat *14:00*-da!", size=120),
    dict(start=8.0, end=10.6, small="ƏN SONUNCU YER", big="*Beyker*\nadası", size=130),
    dict(start=10.6, end=13.4, small="AMMA ƏN MARAQLISI…", big="orada\n*heç kim*\nyaşamır!", size=120),
    dict(start=13.4, end=99, **HOOK),
]
END_Q = None

rnd = random.Random(31)
STARS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 3), rnd.random()) for _ in range(110)]
SPARKS = [(rnd.uniform(80, W - 80), rnd.uniform(150, 800), rnd.choice([(1, 0.3, 0.4), (1, 0.85, 0.3), (0.4, 0.8, 1), (0.6, 1, 0.5)]), rnd.random(), rnd.choice([1, 2])) for _ in range(5)]


def burst(cr, x, y, col, p, R=120, n=24, a=1.0):
    if p <= 0 or p >= 1:
        return
    f = (1 - ease_in(p)) * a
    for i in range(n):
        ang = 2 * math.pi * i / n
        d = R * ease_out(p)
        cr.arc(x + d * math.cos(ang), y + d * math.sin(ang) + 50 * p * p, 5, 0, 2 * math.pi)
        cr.set_source_rgba(*col, f); cr.fill()


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.03, 0.02, 0.1)
    g.add_color_stop_rgb(1, 0.08, 0.04, 0.2)
    cr.set_source(g); cr.paint()
    for x, y, r, o in STARS:
        cr.arc(x, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.25 + 0.5 * (0.5 + 0.5 * math.sin(2 * math.pi * (ph * 6 + o))))
        cr.fill()
    for x, y, col, o, c in SPARKS:  # faint fireworks in the sky, periodic
        p = (ph * c * 3 + o) % 1
        burst(cr, x, y, col, p, R=90, a=0.25)


def window(t, a, b, f=0.2):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def globe(cr, a, t, label=True):
    R = 290
    cr.arc(0, 0, R, 0, 2 * math.pi)
    g = cairo.RadialGradient(-90, -90, 40, 0, 0, R)
    g.add_color_stop_rgba(0, 0.3, 0.6, 1, a); g.add_color_stop_rgba(1, 0.05, 0.2, 0.55, a)
    cr.set_source(g); cr.fill()
    rot = 2 * math.pi * t / DUR  # one full turn per loop -> seamless
    cr.save(); cr.arc(0, 0, R, 0, 2 * math.pi); cr.clip()
    for k in range(7):
        ang = rot + k * 0.9
        if math.cos(ang) > -0.1:
            x = R * 0.85 * math.sin(ang); y = -180 + k * 60
            cr.save(); cr.translate(x, y); cr.scale(max(0.2, math.cos(ang)), 0.55)
            cr.arc(0, 0, 55 + 20 * (k % 3), 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(0.3, 0.75, 0.4, a); cr.fill()
    # midnight line sweeping across with a glow
    mx = R * math.sin(rot * 2)
    cr.rectangle(mx - 6, -R, 12, 2 * R)
    cr.set_source_rgba(1, 0.85, 0.3, 0.9 * a); cr.fill()
    cr.rectangle(mx - 40, -R, 80, 2 * R)
    cr.set_source_rgba(1, 0.85, 0.3, 0.15 * a); cr.fill()
    cr.restore()
    cr.arc(0, 0, R, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, 0.4 * a); cr.set_line_width(6); cr.stroke()
    if label:  # 26h arc
        cr.arc(0, 0, R + 50, -math.pi * 0.9, -math.pi * 0.1)
        cr.set_source_rgba(1, 0.85, 0.3, a); cr.set_line_width(14); cr.stroke()
        cr.move_to((R + 50) * math.cos(-math.pi * 0.1) - 30, (R + 50) * math.sin(-math.pi * 0.1) - 20)
        cr.rel_line_to(40, 30); cr.rel_line_to(-50, 20); cr.close_path(); cr.fill()


def island(cr, a, t, people=True, fireworks=True):
    cr.save(); cr.scale(1.5, 0.5); cr.arc(0, 180, 260, math.pi, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.9, 0.8, 0.55, a); cr.fill()
    cr.rectangle(-460, 180, 920, 160); cr.set_source_rgba(0.05, 0.25, 0.5, a); cr.fill()
    cr.move_to(-80, 120); cr.curve_to(-100, 0, -60, -100, -40, -180)
    cr.set_source_rgba(0.45, 0.3, 0.15, a); cr.set_line_width(20); cr.stroke()
    for k in range(5):
        ang = -math.pi / 2 + (k - 2) * 0.55 + 0.08 * math.sin(t * 3 + k)
        cr.move_to(-40, -180)
        cr.curve_to(-40 + 80 * math.cos(ang - 0.3), -180 + 80 * math.sin(ang - 0.3), -40 + 150 * math.cos(ang), -180 + 150 * math.sin(ang), -40 + 190 * math.cos(ang + 0.4), -180 + 190 * math.sin(ang + 0.4) + 40)
        cr.set_source_rgba(0.2, 0.6, 0.25, a); cr.set_line_width(16); cr.stroke()
    if people:
        for k in range(4):
            x = 60 + k * 60; y = 110 - abs(25 * math.sin(t * 6 + k))
            cr.arc(x, y - 40, 16, 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.8, 0.6, a); cr.fill()
            cr.rectangle(x - 14, y - 24, 28, 40); cr.set_source_rgba(0.9, 0.3 + 0.15 * k, 0.4, a); cr.fill()
    else:  # empty island: a lone crab walking
        x = 120 + 60 * math.sin(t * 1.5)
        cr.save(); cr.translate(x, 115); cr.scale(1, 0.6); cr.arc(0, 0, 28, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0.95, 0.35, 0.25, a); cr.fill()
        for s in (-1, 1):
            cr.arc(x + s * 34, 98, 10, 0, 2 * math.pi); cr.fill()
        if t >= 10.6:
            K.centered(cr, "0", 230, -120, 160, (1, 0.85, 0.3), a)
    if fireworks:
        for k, col in enumerate([(1, 0.3, 0.4), (1, 0.85, 0.3), (0.4, 0.8, 1)]):
            p = ((t * 0.9 + k / 3) % 1)
            burst(cr, -260 + k * 260, -330 + 40 * k, col, p, R=110, a=a)


def clock(cr, a, t):
    R = 260
    cr.arc(0, 0, R, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.arc(0, 0, R, 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.3, a); cr.set_line_width(16); cr.stroke()
    for k in range(12):
        ang = k * math.pi / 6
        cr.move_to(0.82 * R * math.sin(ang), -0.82 * R * math.cos(ang)); cr.line_to(0.93 * R * math.sin(ang), -0.93 * R * math.cos(ang))
    cr.set_source_rgba(0.2, 0.2, 0.3, a); cr.set_line_width(10); cr.stroke()
    k = ease_out((t - 5.5) / 1.6)
    hour = 2 + 0 * k   # 14:00 -> hour hand on 2
    minute = 60 * (1 - k)  # minute hand spins into 12
    ha = 2 * math.pi * (hour + minute / 60) / 12
    ma = 2 * math.pi * minute / 60 + 2 * math.pi * 3 * (1 - k)
    cr.move_to(0, 0); cr.line_to(0.5 * R * math.sin(ha), -0.5 * R * math.cos(ha))
    cr.set_source_rgba(0.1, 0.1, 0.2, a); cr.set_line_width(20); cr.stroke()
    cr.move_to(0, 0); cr.line_to(0.75 * R * math.sin(ma), -0.75 * R * math.cos(ma))
    cr.set_source_rgba(0.85, 0.2, 0.25, a); cr.set_line_width(12); cr.stroke()
    cr.arc(0, 0, 16, 0, 2 * math.pi); cr.set_source_rgba(0.1, 0.1, 0.2, a); cr.fill()
    K.centered(cr, "BAKI", 0, R + 90, 64, (1, 1, 1), a)


def illustration(cr, t, vis):
    cx, cy = W / 2, 1300 + 14 * math.sin(2 * math.pi * t / DUR * 4)
    cr.save(); cr.translate(cx, cy)
    parts = [
        (window(t, -1, 2.8), lambda al: globe(cr, al, t)),
        (window(t, 2.8, 5.4), lambda al: island(cr, al, t)),
        (window(t, 5.4, 8.0), lambda al: clock(cr, al, t)),
        (window(t, 8.0, 10.6), lambda al: island(cr, al, t, people=False, fireworks=False)),
        (window(t, 10.6, 13.4), lambda al: island(cr, al, t, people=False, fireworks=False)),
        (window(t, 13.4, 99), lambda al: globe(cr, al, t)),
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
