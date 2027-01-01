"""Short format: Baku is 28 m below sea level."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

K.HOOK_AT_START = True
DUR = 14.8
HOOK = dict(small="BAKI DƏNİZDƏN AŞAĞIDADIR!", big="*–28*\nmetr!", size=170)
BEATS = [
    dict(start=0.0, end=3.0, **HOOK),
    dict(start=3.0, end=5.8, small="DÜNYANIN", big="*ən alçaq*\npaytaxtı!", size=130),
    dict(start=5.8, end=8.8, small="YƏNİ BAKIDA", big="dənizdən\n*aşağıda*\nyaşayırıq!", size=120),
    dict(start=8.8, end=11.8, small="AMMA ƏN MARAQLISI…", big="dənizdən aşağı\nolan *ən böyük*\nşəhər də bizik!", size=105),
    dict(start=11.8, end=99, **HOOK),
]
END_Q = None

rnd = random.Random(1)
BLD = []
x = -400
while x < 400:
    w = rnd.randint(50, 100)
    BLD.append((x, w, rnd.randint(70, 200)))
    x += w + 6


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.04, 0.12)
    g.add_color_stop_rgb(1, 0.06, 0.08, 0.18)
    cr.set_source(g); cr.paint()
    for k in range(40):
        xx = (k * 97) % W; yy = (k * 211) % 900
        cr.arc(xx, yy, 2, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.3 + 0.4 * (0.5 + 0.5 * math.sin(2 * math.pi * (ph * 4 + k * 0.13))))
        cr.fill()


def window(t, a, b, f=0.2):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def cross_section(cr, a, t, crown=False, people=False):
    sea_y = -120  # sea level line (0 m)
    city_y = 160  # ground of the city (-28 m)
    # sea on the left
    cr.move_to(-470, sea_y)
    for xx in range(-470, -150, 20):
        cr.line_to(xx, sea_y + 10 * math.sin(xx / 40 + 2 * math.pi * t / DUR * 6))
    cr.line_to(-150, sea_y); cr.line_to(-150, 380); cr.line_to(-470, 380); cr.close_path()
    cr.set_source_rgba(0.1, 0.45, 0.8, a); cr.fill()
    # land slope down to the city
    cr.move_to(-150, sea_y); cr.line_to(-60, city_y); cr.line_to(470, city_y); cr.line_to(470, 380); cr.line_to(-150, 380); cr.close_path()
    cr.set_source_rgba(0.55, 0.45, 0.3, a); cr.fill()
    # city skyline (generic)
    cr.save(); cr.translate(60, city_y); cr.scale(0.38, 1)
    for bx, bw, bh in BLD:
        cr.rectangle(bx, -bh, bw, bh); cr.set_source_rgba(0.75, 0.8, 0.9, a); cr.fill()
        for wy in range(int(-bh + 20), -10, 36):
            on = math.sin(bx * 0.3 + wy * 0.7 + 2 * math.pi * t / DUR * 3) > 0
            cr.rectangle(bx + 12, wy, bw - 24, 14)
            cr.set_source_rgba(1, 0.85, 0.4, a * (0.9 if on else 0.2)); cr.fill()
    cr.restore()
    # dashed sea level line across
    cr.move_to(-470, sea_y); cr.line_to(470, sea_y)
    cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.set_line_width(6); cr.set_dash([22, 14]); cr.stroke(); cr.set_dash([])
    K.word(cr, "0 m", 330, sea_y - 20, 50, (1, 1, 1), a)
    # measuring arrow
    ax = 430
    pulse = 1 + 0.08 * math.sin(2 * math.pi * t / DUR * 5)
    cr.move_to(ax, sea_y + 10); cr.line_to(ax, city_y - 10)
    cr.set_source_rgba(1, 0.82, 0.2, a); cr.set_line_width(12); cr.stroke()
    cr.move_to(ax - 24, city_y - 40); cr.line_to(ax, city_y - 4); cr.line_to(ax + 24, city_y - 40); cr.close_path(); cr.fill()
    K.centered(cr, "–28 m", 290, (sea_y + city_y) / 2 + 30, 62, (1, 0.82, 0.2), a, scale=pulse)
    if people:
        for k in range(5):
            px = 0 + k * 70; py = city_y - 6 * abs(math.sin(t * 5 + k))
            cr.arc(px, py - 60, 16, 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.7, a); cr.fill()
            cr.rectangle(px - 14, py - 44, 28, 44); cr.set_source_rgba(0.9, 0.3 + 0.12 * k, 0.4, a); cr.fill()
    if crown:
        cx, cy = 60, city_y - 290 + 10 * math.sin(t * 4)
        cr.move_to(cx - 80, cy + 50); cr.line_to(cx - 80, cy - 20); cr.line_to(cx - 40, cy + 15)
        cr.line_to(cx, cy - 40); cr.line_to(cx + 40, cy + 15); cr.line_to(cx + 80, cy - 20); cr.line_to(cx + 80, cy + 50); cr.close_path()
        cr.set_source_rgba(1, 0.82, 0.2, a); cr.fill()


def medal(cr, a, t):
    cr.save(); cr.rotate(0.08 * math.sin(t * 4))
    cr.move_to(-70, -330); cr.line_to(0, -160); cr.line_to(70, -330)
    cr.set_source_rgba(0.2, 0.5, 0.9, a); cr.set_line_width(36); cr.stroke()
    cr.arc(0, 0, 170, 0, 2 * math.pi); cr.set_source_rgba(1, 0.8, 0.25, a); cr.fill()
    cr.arc(0, 0, 135, 0, 2 * math.pi); cr.set_source_rgba(1, 0.9, 0.45, a); cr.fill()
    K.centered(cr, "#1", 0, 50, 130, (0.55, 0.35, 0.05), a, shadow=False)
    cr.restore()
    # down arrow beside
    y = 60 * ((t * 1.2) % 1)
    cr.move_to(280, -120 + y); cr.line_to(280, 80 + y)
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(14); cr.stroke()
    cr.move_to(250, 60 + y); cr.line_to(280, 110 + y); cr.line_to(310, 60 + y); cr.close_path(); cr.fill()


def illustration(cr, t, vis):
    cx, cy = W / 2, 1300 + 10 * math.sin(2 * math.pi * t / DUR * 3)
    cr.save(); cr.translate(cx, cy); cr.scale(1.05, 1.05)
    parts = [
        (window(t, -1, 3.0), lambda al: cross_section(cr, al, t)),
        (window(t, 3.0, 5.8), lambda al: medal(cr, al, t)),
        (window(t, 5.8, 8.8), lambda al: cross_section(cr, al, t, people=True)),
        (window(t, 8.8, 11.8), lambda al: cross_section(cr, al, t, crown=True)),
        (window(t, 11.8, 99), lambda al: cross_section(cr, al, t)),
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
