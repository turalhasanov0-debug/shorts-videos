import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

DUR = 36.0
GOLD, BLUE = (1.0, 0.75, 0.2), (0.15, 0.4, 1.0)
BEATS = [
    dict(start=0.0, end=2.6, small="BİR SANİYƏ DAYAN!", big="Maralın gözü\n*rəng dəyişir!*"),
    dict(start=2.6, end=5.2, small="ŞİMAL MARALI", big="Yayda gözləri\n*qızılı* olur"),
    dict(start=5.2, end=8.0, small="QIŞDA İSƏ…", big="*tünd mavi!*"),
    dict(start=8.0, end=10.8, small="NƏ ÜÇÜN?", big="Qışda Arktikada\nbütün gün\n*qaranlıqdır*"),
    dict(start=10.8, end=13.6, small="QIŞ İŞIĞI YAYDAN", big="*100 000* dəfə\nzəifdir!"),
    dict(start=13.6, end=16.4, small="GÖZÜN ARXASINDA", big="*güzgü* kimi\nbir qat var"),
    dict(start=16.4, end=19.6, small="YAYDA", big="işığı *geri*\nqaytarır"),
    dict(start=19.6, end=22.6, small="QIŞDA İSƏ", big="işığı *tutub*\nsaxlayır"),
    dict(start=22.6, end=25.8, small="NƏTİCƏ?", big="qaranlıqda\n*daha yaxşı*\ngörür!"),
    dict(start=25.8, end=29.0, small="AMMA ƏN MARAQLISI…", big="məməlilərdə\n*tək* belə\nhaldır!"),
    dict(start=29.0, end=32.2, small="SİRRİ NƏDİR?", big="göz *təzyiqi*\nartır"),
    dict(start=32.2, end=34.6, small="TƏBİƏT DAHİDİR", big="Təbiət\n*möcüzədir!*"),
]
END_Q = (32.6, "Bilirdin? Şərhdə yaz!")

rnd = random.Random(5)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6), rnd.choice([1, 2, 3]), rnd.random()) for _ in range(110)]
HILLS = [(i * 90, 1650 + 60 * math.sin(i * 0.9) + 30 * math.sin(i * 2.3)) for i in range(14)]


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.01, 0.03, 0.1)
    g.add_color_stop_rgb(1, 0.04, 0.1, 0.22)
    cr.set_source(g)
    cr.paint()
    # aurora ribbons (periodic)
    for k, (col, yb) in enumerate((((0.2, 1, 0.6), 380), ((0.5, 0.4, 1), 520))):
        cr.move_to(-50, yb)
        for x in range(-50, W + 100, 40):
            y = yb + 70 * math.sin(x / 180 + 2 * math.pi * ph * (2 + k)) + 40 * math.sin(x / 70 - 2 * math.pi * ph * 3)
            cr.line_to(x, y)
        cr.set_source_rgba(*col, 0.10)
        cr.set_line_width(90)
        cr.stroke()
    # snowy hills
    cr.move_to(0, H)
    for x, y in HILLS:
        cr.line_to(x, y)
    cr.line_to(W, H)
    cr.close_path()
    cr.set_source_rgb(0.85, 0.9, 0.98)
    cr.fill()
    # snowfall (period = dur)
    for x, y0, r, c, o in SNOW:
        y = (y0 + ph * c * H) % H
        cr.arc(x + 15 * math.sin(2 * math.pi * (ph * 3 + o)), y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.75)
        cr.fill()


def window(t, a, b, f=0.25):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def mix(c1, c2, m):
    return tuple(a + (b - a) * m for a, b in zip(c1, c2))


def reindeer(cr, a, eye_col, t, glow=0.0):
    fur, dark = (0.55, 0.38, 0.25), (0.35, 0.22, 0.14)
    cr.save()
    cr.rotate(0.06 * math.sin(t * 1.7))
    # antlers
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_width(20)
    cr.set_source_rgba(0.8, 0.7, 0.55, a)
    for s in (-1, 1):
        cr.move_to(s * 90, -170); cr.curve_to(s * 160, -300, s * 230, -330, s * 260, -420); cr.stroke()
        cr.move_to(s * 150, -270); cr.line_to(s * 90, -360); cr.stroke()
        cr.move_to(s * 200, -320); cr.line_to(s * 300, -350); cr.stroke()
    # ears
    for s in (-1, 1):
        cr.save(); cr.translate(s * 160, -120); cr.rotate(s * 0.6 + 0.1 * math.sin(t * 3 + s)); cr.scale(1, 0.45)
        cr.arc(0, 0, 70, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*dark, a); cr.fill()
    # head
    cr.save(); cr.scale(1, 1.25); cr.arc(0, 0, 175, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*fur, a); cr.fill()
    # snout
    cr.save(); cr.translate(0, 150); cr.scale(1.1, 0.75); cr.arc(0, 0, 110, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.75, 0.6, 0.45, a); cr.fill()
    cr.arc(-35, 145, 14, 0, 2 * math.pi); cr.arc(35, 145, 14, 0, 2 * math.pi)
    cr.set_source_rgba(0.15, 0.1, 0.08, a); cr.fill()
    # eyes
    blink = 1.0 if (t % 3.3) > 0.12 else 0.1
    for s in (-1, 1):
        ex, ey = s * 80, -20
        if glow > 0:
            for rr, al in ((110, 0.12), (75, 0.22)):
                cr.arc(ex, ey, rr, 0, 2 * math.pi)
                cr.set_source_rgba(*eye_col, al * glow * a); cr.fill()
        cr.save(); cr.translate(ex, ey); cr.scale(1, blink)
        cr.arc(0, 0, 46, 0, 2 * math.pi); cr.set_source_rgba(*eye_col, a); cr.fill()
        cr.arc(0, 0, 22, 0, 2 * math.pi); cr.set_source_rgba(0.05, 0.05, 0.08, a); cr.fill()
        cr.arc(-14, -14, 9, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.fill()
        cr.restore()
    cr.restore()


def counter(cr, a, t):
    # bright summer sun vs tiny winter glow
    cr.arc(-200, -60, 150 + 10 * math.sin(t * 4), 0, 2 * math.pi)
    cr.set_source_rgba(1, 0.85, 0.3, a); cr.fill()
    for i in range(12):
        ang = i * math.pi / 6 + t
        cr.move_to(-200 + 175 * math.cos(ang), -60 + 175 * math.sin(ang))
        cr.line_to(-200 + 230 * math.cos(ang), -60 + 230 * math.sin(ang))
    cr.set_source_rgba(1, 0.85, 0.3, a); cr.set_line_width(14); cr.stroke()
    cr.arc(250, -60, 10, 0, 2 * math.pi)
    cr.set_source_rgba(0.6, 0.7, 1, a * (0.5 + 0.5 * math.sin(t * 6))); cr.fill()
    n = int(100000 * ease_out((t - 11.0) / 1.8))
    s = f"{n:,}".replace(",", " ")
    K.centered(cr, s, 0, 260, 110, (1, 1, 1), a)


def eye_diagram(cr, a, t, mode):
    # mode 0 neutral, 1 summer gold reflect, 2 winter blue keep
    cr.arc(0, 0, 250, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, 0.92 * a); cr.fill()
    cr.arc(-235, 0, 70, 0, 2 * math.pi)  # lens/cornea on the left
    cr.set_source_rgba(0.5, 0.75, 1, 0.6 * a); cr.fill()
    col = GOLD if mode == 1 else (BLUE if mode == 2 else mix(GOLD, BLUE, 0.5 + 0.5 * math.sin(t * 3)))
    cr.arc(0, 0, 230, -1.0, 1.0)  # mirror layer at the back (right)
    cr.set_source_rgba(*col, a); cr.set_line_width(26); cr.stroke()
    # light rays
    for k in range(3):
        y0 = -90 + k * 90
        p = ((t * 0.9 + k * 0.33) % 1)
        x = -420 + 620 * min(p * 1.6, 1)
        cr.move_to(-420, y0); cr.line_to(min(x, 200), y0)
        cr.set_source_rgba(1, 0.95, 0.5, a); cr.set_line_width(8); cr.stroke()
        if p * 1.6 > 1:
            q = (p * 1.6 - 1) / 0.6
            if mode == 1:  # bounce back out
                cr.move_to(200, y0); cr.line_to(200 - 600 * q, y0 + 80 * q * (k - 1))
                cr.set_source_rgba(*GOLD, a * (1 - q)); cr.stroke()
            elif mode == 2:  # caught inside: glow
                cr.arc(200, y0, 30 * (1 + q), 0, 2 * math.pi)
                cr.set_source_rgba(*BLUE, a * 0.5 * (1 - q * 0.5)); cr.fill()


def medal(cr, a, t):
    for i in range(10):
        ang = t * 1.2 + i * math.pi / 5
        cr.arc(300 * math.cos(ang), 300 * math.sin(ang) * 0.5, 12, 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.9, 0.5, a * 0.7); cr.fill()
    cr.move_to(-90, -330); cr.line_to(0, -120); cr.line_to(90, -330)
    cr.set_source_rgba(0.85, 0.2, 0.25, a); cr.set_line_width(40); cr.stroke()
    sc = 1 + 0.05 * math.sin(t * 5)
    cr.arc(0, 0, 170 * sc, 0, 2 * math.pi); cr.set_source_rgba(1, 0.8, 0.25, a); cr.fill()
    cr.arc(0, 0, 135 * sc, 0, 2 * math.pi); cr.set_source_rgba(1, 0.9, 0.45, a); cr.fill()
    K.centered(cr, "1", 0, 70, 200, (0.6, 0.4, 0.05), a, shadow=False)


def pressure(cr, a, t):
    sq = 0.5 + 0.5 * math.sin(t * 4)
    cr.arc(0, 0, 200 - 15 * sq, 0, 2 * math.pi)
    cr.set_source_rgba(*mix(GOLD, BLUE, 0.7), a); cr.fill()
    gap = 34 - 16 * sq  # collagen fibres squeezing together
    for i in range(-4, 5):
        cr.move_to(-150, i * gap); cr.line_to(150, i * gap)
    cr.set_source_rgba(1, 1, 1, 0.6 * a); cr.set_line_width(5); cr.stroke()
    for k in range(8):
        ang = k * math.pi / 4
        r0 = 330 - 40 * sq
        cr.save(); cr.rotate(ang); cr.translate(r0, 0)
        cr.move_to(60, 0); cr.line_to(0, 0)
        cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(14); cr.stroke()
        cr.move_to(-10, 0); cr.line_to(25, -25); cr.line_to(25, 25); cr.close_path(); cr.fill()
        cr.restore()


def illustration(cr, t, vis):
    if vis <= 0.001:
        return
    cx, cy = W / 2, 1230 + 18 * math.sin(t * 1.6)
    cr.save()
    cr.translate(cx, cy)
    sc = (ease_back(vis) if t < 2 else vis) * 1.1
    cr.scale(max(sc, 0.001), max(sc, 0.001))
    # eye colour over time
    if t < 5.2:
        ec = mix(GOLD, BLUE, 0.5 + 0.5 * math.sin(t * 2.5)) if t < 2.6 else GOLD
    else:
        ec = BLUE
    parts = [
        (window(t, -1, 10.8), lambda al: reindeer(cr, al, ec, t, glow=0.6 if t > 8 else 0.0)),
        (window(t, 10.8, 13.6), lambda al: counter(cr, al, t)),
        (window(t, 13.6, 16.4), lambda al: eye_diagram(cr, al, t, 0)),
        (window(t, 16.4, 19.6), lambda al: eye_diagram(cr, al, t, 1)),
        (window(t, 19.6, 22.6), lambda al: eye_diagram(cr, al, t, 2)),
        (window(t, 22.6, 25.8), lambda al: reindeer(cr, al, BLUE, t, glow=1.0)),
        (window(t, 25.8, 29.0), lambda al: medal(cr, al, t)),
        (window(t, 29.0, 32.2), lambda al: pressure(cr, al, t)),
        (window(t, 32.2, 99), lambda al: reindeer(cr, al, mix(GOLD, BLUE, 0.5 + 0.5 * math.sin(t * 2.5)), t, glow=0.5)),
    ]
    for wgt, fn in parts:
        if wgt > 0.001:
            cr.save()
            z = 0.75 + 0.25 * wgt
            cr.scale(z, z)
            fn(wgt)
            cr.restore()
    cr.restore()


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        K.stills(sys.argv[2], [float(x) for x in sys.argv[3:]], DUR, background, illustration, BEATS, END_Q)
    else:
        sys.exit(K.render(sys.argv[1], DUR, background, illustration, BEATS, END_Q))
