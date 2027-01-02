"""Short format: Yanar Dag never goes out."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

K.HOOK_AT_START = True
DUR = 14.8
HOOK = dict(small="AZƏRBAYCANDA BİR DAĞ VAR", big="*heç vaxt*\nsönmür!", size=150)
BEATS = [
    dict(start=0.0, end=3.0, **HOOK),
    dict(start=3.0, end=5.8, small="ADI", big="*Yanardağ*", size=150),
    dict(start=5.8, end=8.8, small="YAĞIŞ, QAR, KÜLƏK…", big="yenə də\n*yanır!*", size=140),
    dict(start=8.8, end=11.8, small="AMMA ƏN MARAQLISI…", big="yaxındakı\n*su da*\nalışır!", size=130),
    dict(start=11.8, end=99, **HOOK),
]
END_Q = None

rnd = random.Random(2)
STARS = [(rnd.uniform(0, W), rnd.uniform(0, 1000), rnd.uniform(1, 3), rnd.random()) for _ in range(80)]
DROPS = [(rnd.uniform(-450, 450), rnd.uniform(-700, 300), rnd.choice([2, 3]), rnd.random()) for _ in range(60)]


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.03, 0.02, 0.08)
    g.add_color_stop_rgb(1, 0.18, 0.06, 0.04)
    cr.set_source(g); cr.paint()
    for x, y, r, o in STARS:
        cr.arc(x, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.25 + 0.45 * (0.5 + 0.5 * math.sin(2 * math.pi * (ph * 5 + o))))
        cr.fill()
    # warm glow from the fire at the bottom, breathing (periodic)
    gl = cairo.RadialGradient(W / 2, 1500, 50, W / 2, 1500, 800)
    gl.add_color_stop_rgba(0, 1, 0.5, 0.1, 0.25 + 0.05 * math.sin(2 * math.pi * ph * 8))
    gl.add_color_stop_rgba(1, 1, 0.4, 0.1, 0)
    cr.set_source(gl); cr.paint()


def window(t, a, b, f=0.2):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def flames(cr, a, t, x0, x1, y, h=180, n=14):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        ph = 2 * math.pi * t / DUR * (10 + i % 4) + i
        hh = h * (0.7 + 0.3 * math.sin(ph)) * (0.8 + 0.2 * math.sin(i * 1.7))
        w = (x1 - x0) / n * 0.9
        for layer, (col, sc) in enumerate((((1, 0.35, 0.05), 1.0), ((1, 0.65, 0.1), 0.7), ((1, 0.95, 0.5), 0.4))):
            cr.move_to(x - w * sc, y)
            cr.curve_to(x - w * sc, y - hh * sc * 0.5, x + 10 * math.sin(ph * 1.3), y - hh * sc * 0.8, x + 14 * math.sin(ph), y - hh * sc)
            cr.curve_to(x + 10 * math.sin(ph * 1.3), y - hh * sc * 0.8, x + w * sc, y - hh * sc * 0.5, x + w * sc, y)
            cr.close_path()
            cr.set_source_rgba(*col, a * (0.9 if layer else 0.8)); cr.fill()


def hill(cr, a, t, label=False, weather=False):
    cr.move_to(-480, 250); cr.curve_to(-300, -180, 150, -260, 480, -60); cr.line_to(480, 250); cr.close_path()
    cr.set_source_rgba(0.45, 0.33, 0.22, a); cr.fill()
    cr.move_to(-480, 250); cr.line_to(480, 250); cr.line_to(480, 360); cr.line_to(-480, 360); cr.close_path()
    cr.set_source_rgba(0.35, 0.25, 0.17, a); cr.fill()
    flames(cr, a, t, -300, 300, 250)
    if label:
        cr.save(); cr.translate(-280, -200); cr.rotate(-0.06)
        cr.rectangle(-10, 0, 20, 160); cr.set_source_rgba(0.5, 0.35, 0.2, a); cr.fill()
        cr.rectangle(-150, -70, 300, 90); cr.set_source_rgba(0.95, 0.88, 0.7, a); cr.fill()
        K.centered(cr, "YANARDAĞ", 0, -10, 46, (0.4, 0.2, 0.05), a, shadow=False)
        cr.restore()
    if weather:
        ph = t / DUR
        for x, y0, c, o in DROPS:
            y = ((y0 + 700 + ph * c * 1000 * 4) % 1000) - 700
            if (hash((round(x), c)) % 3) == 0:  # snowflake
                cr.arc(x + 12 * math.sin(2 * math.pi * (ph * 6 + o)), y, 6, 0, 2 * math.pi)
                cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.fill()
            else:  # rain streak, slanted by wind
                cr.move_to(x, y); cr.line_to(x - 14, y + 40)
                cr.set_source_rgba(0.6, 0.8, 1, 0.8 * a); cr.set_line_width(4); cr.stroke()
        # wind lines
        for k in range(3):
            q = ((t * 0.9 + k / 3) % 1)
            cr.move_to(-480 + 960 * q, -420 + k * 90); cr.rel_curve_to(60, -20, 120, 20, 180, 0)
            cr.set_source_rgba(1, 1, 1, 0.5 * a * (1 - q)); cr.set_line_width(5); cr.stroke()


def stream(cr, a, t):
    # ground and a calm stream
    cr.rectangle(-480, -100, 960, 460); cr.set_source_rgba(0.4, 0.3, 0.2, a); cr.fill()
    cr.move_to(-480, 40); cr.curve_to(-200, -20, 150, 120, 480, 60); cr.line_to(480, 200); cr.curve_to(150, 250, -200, 140, -480, 190); cr.close_path()
    cr.set_source_rgba(0.2, 0.5, 0.8, a); cr.fill()
    for k in range(4):
        q = (t * 0.6 + k / 4) % 1
        cr.move_to(-400 + 800 * q, 110 + 10 * math.sin(k)); cr.rel_line_to(50, 0)
        cr.set_source_rgba(1, 1, 1, 0.5 * a); cr.set_line_width(4); cr.stroke()
    # a match falls to the water, then the surface ignites
    k = clamp((t - 9.2) / 0.8)
    mx, my = 60, -330 + 430 * ease_in(k)
    if k < 1:
        cr.save(); cr.translate(mx, my); cr.rotate(0.6 + k * 2)
        cr.rectangle(-6, -60, 12, 80); cr.set_source_rgba(0.9, 0.8, 0.6, a); cr.fill()
        cr.arc(0, -64, 11, 0, 2 * math.pi); cr.set_source_rgba(0.85, 0.15, 0.1, a); cr.fill()
        cr.arc(0, -80, 14 + 3 * math.sin(t * 30), 0, 2 * math.pi); cr.set_source_rgba(1, 0.7, 0.2, a); cr.fill()
        cr.restore()
    else:
        spread = ease_out((t - 10.0) / 1.0)
        flames(cr, a, t, 60 - 380 * spread, 60 + 380 * spread, 120, h=130, n=max(2, int(12 * spread)))


def illustration(cr, t, vis):
    cx, cy = W / 2, 1280 + 10 * math.sin(2 * math.pi * t / DUR * 3)
    cr.save(); cr.translate(cx, cy); cr.scale(1.05, 1.05)
    parts = [
        (window(t, -1, 3.0), lambda al: hill(cr, al, t)),
        (window(t, 3.0, 5.8), lambda al: hill(cr, al, t, label=True)),
        (window(t, 5.8, 8.8), lambda al: hill(cr, al, t, weather=True)),
        (window(t, 8.8, 11.8), lambda al: stream(cr, al, t)),
        (window(t, 11.8, 99), lambda al: hill(cr, al, t)),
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
