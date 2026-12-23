import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

DUR = 36.0
BEATS = [
    dict(start=0.0, end=4.2, small="BİR SANİYƏ DAYAN!", big="Cibində\n*milyardlarla*\nkiçik açar var!"),
    dict(start=4.2, end=9.6, small="ADI: TRANZİSTOR", big="Hər biri\nelektriki\n*açıb-bağlayır*"),
    dict(start=9.6, end=15.2, small="BU GÜN, 79 İL ƏVVƏL", big="*23* *dekabr* *1947*\nilk dəfə\ngöstərildi", size=90),
    dict(start=15.2, end=21.0, small="İLK TRANZİSTOR NƏDƏN İDİ?", big="plastik,\n*qızıl* folqa\nvə germanium"),
    dict(start=21.0, end=27.0, small="AMMA ƏN MARAQLISI…", big="İndi Yerdə\n*trilyonlarla*\ntranzistor var!"),
    dict(start=27.0, end=34.2, small="BU İXTİRAYA GÖRƏ", big="1956-da\n*Nobel*\nmükafatı verildi"),
]
END_Q = (31.0, "Bilirdin? Şərhdə yaz!")

rnd = random.Random(7)
# circuit traces: polylines on a grid
TRACES = []
for _ in range(16):
    x, y = rnd.randrange(0, W, 60), rnd.randrange(0, H, 60)
    pts = [(x, y)]
    for _ in range(rnd.randint(3, 6)):
        if rnd.random() < 0.5:
            x += rnd.choice([-1, 1]) * rnd.randrange(120, 420, 60)
        else:
            y += rnd.choice([-1, 1]) * rnd.randrange(120, 420, 60)
        pts.append((x, y))
    TRACES.append((pts, rnd.random(), rnd.choice([1, 2])))
DOTS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 5), rnd.choice([1, 2, 3])) for _ in range(60)]


def poly_point(pts, u):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    d = u * sum(lens)
    for (a, b), L in zip(segs, lens):
        if d <= L:
            r = d / L if L else 0
            return a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r
        d -= L
    return pts[-1]


def background(cr, t, dur):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.07, 0.16)
    g.add_color_stop_rgb(1, 0.0, 0.02, 0.06)
    cr.set_source(g)
    cr.paint()
    ph = t / dur  # 0..1, everything periodic in this → seamless loop
    cr.set_line_width(3)
    for pts, off, cyc in TRACES:
        cr.move_to(*pts[0])
        for p in pts[1:]:
            cr.line_to(*p)
        cr.set_source_rgba(0.3, 0.7, 1.0, 0.10)
        cr.stroke()
        for p in (pts[0], pts[-1]):
            cr.arc(p[0], p[1], 7, 0, 2 * math.pi)
            cr.set_source_rgba(0.3, 0.7, 1.0, 0.18)
            cr.fill()
        u = (off + ph * cyc * 3) % 1.0
        px, py = poly_point(pts, u)
        for rr, a in ((22, 0.10), (12, 0.25), (6, 0.9)):
            cr.arc(px, py, rr, 0, 2 * math.pi)
            cr.set_source_rgba(0.45, 0.85, 1.0, a)
            cr.fill()
    for x, y0, r, c in DOTS:
        y = (y0 - ph * c * H) % H
        cr.arc(x + 8 * math.sin(2 * math.pi * (ph * 4 + x)), y, r, 0, 2 * math.pi)
        cr.set_source_rgba(0.7, 0.9, 1.0, 0.35)
        cr.fill()


def rounded(cr, x, y, w, h, r):
    cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def window(t, a, b, f=0.5):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def chip(cr, t, alpha, many):
    s = 340
    cr.save()
    for side in range(4):
        cr.save()
        cr.rotate(side * math.pi / 2)
        for i in range(7):
            x = -s / 2 + 35 + i * (s - 70) / 6
            cr.rectangle(x - 9, -s / 2 - 46, 18, 50)
        cr.set_source_rgba(0.75, 0.78, 0.85, alpha)
        cr.fill()
        cr.restore()
    rounded(cr, -s / 2, -s / 2, s, s, 34)
    cr.set_source_rgba(0.12, 0.14, 0.2, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(0.45, 0.85, 1.0, 0.8 * alpha)
    cr.set_line_width(5)
    cr.stroke()
    n = 6 + int(many * 18)
    cell = (s - 60) / n
    for i in range(n):
        for j in range(n):
            on = 0.5 + 0.5 * math.sin(t * 6 + i * 1.7 + j * 2.3 + (i * j) % 5)
            cr.rectangle(-s / 2 + 30 + i * cell + cell * 0.15, -s / 2 + 30 + j * cell + cell * 0.15, cell * 0.7, cell * 0.7)
            cr.set_source_rgba(0.45, 0.85, 1.0, alpha * (0.15 + 0.85 * on ** 3))
            cr.fill()
    cr.restore()


def toggle(cr, t, alpha):
    on = (t * 1.6) % 2 < 1
    k = ease_out(((t * 1.6) % 1) / 0.25)
    pos = k if on else 1 - k
    rounded(cr, -150, -70, 300, 140, 70)
    cr.set_source_rgba(0.2 + 0.1 * pos, 0.25 + 0.6 * pos, 0.3, alpha)
    cr.fill()
    cx = -80 + 160 * pos
    if pos > 0.5:
        for rr, a in ((110, 0.12), (80, 0.2)):
            cr.arc(cx, 0, rr, 0, 2 * math.pi)
            cr.set_source_rgba(0.5, 1.0, 0.6, a * alpha)
            cr.fill()
    cr.arc(cx, 0, 58, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.fill()
    K.centered(cr, "ON" if pos > 0.5 else "OFF", 0, 150, 56, (1, 1, 1), alpha)


def old_transistor(cr, t, alpha):
    # germanium block
    rounded(cr, -200, 40, 400, 120, 14)
    cr.set_source_rgba(0.55, 0.57, 0.62, alpha)
    cr.fill()
    # plastic wedge pressing down (bobbing)
    dy = 10 * math.sin(t * 3)
    cr.move_to(-130, -200 + dy); cr.line_to(130, -200 + dy); cr.line_to(0, 40 + dy * 0.2); cr.close_path()
    cr.set_source_rgba(0.85, 0.9, 1.0, 0.55 * alpha)
    cr.fill()
    # gold foil
    cr.move_to(-120, -195 + dy); cr.line_to(-6, 38)
    cr.move_to(120, -195 + dy); cr.line_to(6, 38)
    cr.set_source_rgba(1.0, 0.8, 0.25, alpha)
    cr.set_line_width(12)
    cr.stroke()
    # sparks at contact
    for i in range(6):
        a = t * 4 + i * math.pi / 3
        r = 30 + 25 * ((t * 2 + i * 0.3) % 1)
        cr.arc(r * math.cos(a), 40 + r * math.sin(a) * 0.6, 5, 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.9, 0.4, alpha * (1 - ((t * 2 + i * 0.3) % 1)))
        cr.fill()


def calendar(cr, t, alpha):
    rounded(cr, -170, -190, 340, 380, 28)
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.fill()
    rounded(cr, -170, -190, 340, 110, 28)
    cr.set_source_rgba(0.9, 0.25, 0.3, alpha)
    cr.fill()
    K.centered(cr, "DEKABR", 0, -118, 50, (1, 1, 1), alpha, shadow=False)
    sc = 1 + 0.06 * math.sin(t * 5)
    K.centered(cr, "23", 0, 90, 170, (0.1, 0.12, 0.2), alpha, scale=sc, shadow=False)
    yr = int(2026 - (2026 - 1947) * ease_out((t - 9.8) / 2.5))
    K.centered(cr, str(yr), 0, 165, 50, (0.4, 0.4, 0.5), alpha, shadow=False)


def trophy(cr, t, alpha):
    gold = (1.0, 0.8, 0.25)
    cr.move_to(-140, -170); cr.line_to(140, -170)
    cr.curve_to(140, 0, 60, 60, 0, 70)
    cr.curve_to(-60, 60, -140, 0, -140, -170)
    cr.close_path()
    cr.set_source_rgba(*gold, alpha)
    cr.fill()
    cr.set_line_width(24)
    for sx in (-1, 1):
        cr.arc(sx * 150, -100, 60, -math.pi / 2, math.pi / 2) if sx > 0 else cr.arc_negative(sx * 150, -100, 60, -math.pi / 2, math.pi / 2)
        cr.set_source_rgba(*gold, alpha)
        cr.stroke()
    cr.rectangle(-25, 70, 50, 70); cr.fill()
    rounded(cr, -110, 140, 220, 50, 10); cr.fill()
    # shine sweep
    x = -200 + ((t * 0.8) % 1) * 400
    cr.save()
    cr.move_to(-140, -170); cr.line_to(140, -170); cr.curve_to(140, 0, 60, 60, 0, 70); cr.curve_to(-60, 60, -140, 0, -140, -170)
    cr.clip()
    cr.rectangle(x, -200, 40, 300)
    cr.set_source_rgba(1, 1, 1, 0.45 * alpha)
    cr.fill()
    cr.restore()
    for i in range(8):  # orbiting stars
        a = t * 1.5 + i * math.pi / 4
        cr.arc(230 * math.cos(a), -40 + 120 * math.sin(a), 8, 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.95, 0.6, alpha * 0.8)
        cr.fill()


def illustration(cr, t, vis):
    if vis <= 0.001:
        return
    cx, cy = W / 2, 1230 + 22 * math.sin(t * 1.8)
    cr.save()
    cr.translate(cx, cy)
    cr.rotate(0.05 * math.sin(t * 1.1))
    sc = ease_back(vis) if t < 2 else vis
    cr.scale(max(sc, 0.001) * 1.55, max(sc, 0.001) * 1.55)
    w_chip = window(t, -1, 4.2) + window(t, 21.0, 27.0)
    w_tog = window(t, 4.2, 9.6)
    w_cal = window(t, 9.6, 15.2)
    w_old = window(t, 15.2, 21.0)
    w_tro = window(t, 27.0, 99)
    many = ease_out((t - 21.5) / 3.0) if t > 21 else 0
    for wgt, fn in ((w_chip, lambda a: chip(cr, t, a, many)), (w_tog, lambda a: toggle(cr, t, a)),
                    (w_cal, lambda a: calendar(cr, t, a)), (w_old, lambda a: old_transistor(cr, t, a)),
                    (w_tro, lambda a: trophy(cr, t, a))):
        if wgt > 0.001:
            cr.save()
            z = 0.7 + 0.3 * wgt
            cr.scale(z, z)
            fn(wgt)
            cr.restore()
    cr.restore()


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        K.stills(sys.argv[2], [float(x) for x in sys.argv[3:]], DUR, background, illustration, BEATS, END_Q)
    else:
        sys.exit(K.render(sys.argv[1], DUR, background, illustration, BEATS, END_Q))
