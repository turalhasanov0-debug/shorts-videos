import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

DUR = 36.5
RED, GREEN, YELLOW, ORANGE = (1, 0.25, 0.3), (0.3, 1, 0.45), (1, 0.9, 0.25), (1, 0.6, 0.15)
BLUE, PURPLE, WHITE = (0.3, 0.55, 1), (0.75, 0.35, 1), (1, 1, 1)
BEATS = [
    dict(start=0.0, end=2.6, small="BİR SANİYƏ DAYAN!", big="Fişənglərin\n*rəngi* haradan\ngəlir?"),
    dict(start=2.6, end=5.2, small="CAVAB ŞOK EDƏCƏK", big="Hamısı\n*metaldır!*"),
    dict(start=5.2, end=8.0, small="QIRMIZI RƏNG", big="*Stronsium*"),
    dict(start=8.0, end=10.8, small="YAŞIL RƏNG", big="*Barium*"),
    dict(start=10.8, end=13.6, small="SARI RƏNG", big="*Natrium*\nduzda da var!"),
    dict(start=13.6, end=16.4, small="NARINCI RƏNG", big="*Kalsium*"),
    dict(start=16.4, end=19.6, small="AMMA ƏN ÇƏTİNİ…", big="*MAVİ*\nrəngdir!"),
    dict(start=19.6, end=22.6, small="MAVİNİ VERƏN", big="*Mis* metalı"),
    dict(start=22.6, end=25.8, small="AMMA BİR AZ ÇOX İSTİ…", big="mavi *ağarır!*"),
    dict(start=25.8, end=29.0, small="BƏNÖVŞƏYİ ÜÇÜN", big="qırmızı + mavi\n= *bənövşəyi*"),
    dict(start=29.0, end=32.2, small="BUNU KİM İCAD ETDİ?", big="*Çin*\n2000 ildən\nçox əvvəl!"),
    dict(start=32.2, end=34.8, small="YENİ İLDƏ GÖYƏ BAX", big="artıq *kimya*\ngörəcəksən!"),
]
END_Q = (33.0, "Bilirdin? Şərhdə yaz!")

rnd = random.Random(11)
STARS = [(rnd.uniform(0, W), rnd.uniform(0, H * 0.8), rnd.uniform(1, 3), rnd.random()) for _ in range(120)]
# skyline silhouette (generic buildings)
BUILD = []
x = 0
while x < W:
    w = rnd.randint(60, 140)
    BUILD.append((x, w, rnd.randint(120, 380), [(rnd.randint(1, 3), rnd.random()) for _ in range(12)]))
    x += w + rnd.randint(0, 10)


def background(cr, t, dur):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.01, 0.08)
    g.add_color_stop_rgb(0.7, 0.07, 0.03, 0.16)
    g.add_color_stop_rgb(1, 0.12, 0.05, 0.2)
    cr.set_source(g)
    cr.paint()
    ph = t / dur
    for x, y, r, o in STARS:
        a = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(2 * math.pi * (ph * 6 + o)))
        cr.arc(x, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, a * 0.8)
        cr.fill()
    # skyline with blinking windows (periodic)
    base = H
    for x, w, h, wins in BUILD:
        cr.rectangle(x, base - h, w, h)
        cr.set_source_rgb(0.03, 0.02, 0.07)
        cr.fill()
        for i, (c, o) in enumerate(wins):
            wx = x + 12 + (i % 3) * (w - 24) / 3
            wy = base - h + 20 + (i // 3) * 40
            if wy > base - 20:
                continue
            on = math.sin(2 * math.pi * (ph * c + o)) > 0.2
            cr.rectangle(wx, wy, 14, 18)
            cr.set_source_rgba(1, 0.85, 0.5, 0.55 if on else 0.08)
            cr.fill()


def burst(cr, x, y, col, p, n=36, R=260, seed=0, alpha=1.0):
    """p: 0..1 progress of one explosion"""
    if p <= 0 or p >= 1:
        return
    r = random.Random(seed)
    fade = (1 - ease_in(p)) * alpha
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-0.05, 0.05)
        sp = R * r.uniform(0.75, 1.0)
        d = sp * ease_out(p)
        g = 120 * p * p
        px, py = x + d * math.cos(a), y + d * math.sin(a) + g
        tx, ty = x + d * 0.75 * math.cos(a), y + d * 0.75 * math.sin(a) + g * 0.7
        cr.move_to(tx, ty); cr.line_to(px, py)
        cr.set_source_rgba(*col, 0.5 * fade)
        cr.set_line_width(5)
        cr.stroke()
        cr.arc(px, py, 7, 0, 2 * math.pi)
        cr.set_source_rgba(*col, fade)
        cr.fill()
    if p < 0.2:
        cr.arc(x, y, 90 * (1 - p / 0.2), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.6 * (1 - p / 0.2) * alpha)
        cr.fill()


def rounded(cr, x, y, w, h, r):
    cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def tile(cr, cx, cy, sym, num, col, a, t):
    s = 230
    rot = 0.08 * math.sin(t * 3)
    cr.save()
    cr.translate(cx, cy)
    cr.rotate(rot)
    rounded(cr, -s / 2, -s / 2, s, s, 26)
    cr.set_source_rgba(*col, 0.25 * a)
    cr.fill_preserve()
    cr.set_source_rgba(*col, a)
    cr.set_line_width(7)
    cr.stroke()
    K.centered(cr, sym, 0, 40, 120, (1, 1, 1), a)
    K.word(cr, str(num), -s / 2 + 18, -s / 2 + 44, 36, col, a, shadow=False)
    cr.restore()


def window(t, a, b, f=0.25):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def rocket(cr, cx, cy, t, a):
    cr.save()
    cr.translate(cx, cy + 20 * math.sin(t * 6))
    cr.rotate(0.15 * math.sin(t * 2))
    rounded(cr, -45, -170, 90, 260, 18)
    cr.set_source_rgba(0.9, 0.15, 0.15, a)
    cr.fill()
    for yy in (-120, -40, 40):
        cr.rectangle(-45, yy, 90, 16)
        cr.set_source_rgba(1, 0.8, 0.2, a)
        cr.fill()
    cr.move_to(-55, -170); cr.line_to(55, -170); cr.line_to(0, -250); cr.close_path()
    cr.set_source_rgba(1, 0.8, 0.2, a)
    cr.fill()
    # fuse sparks
    for i in range(10):
        q = (t * 3 + i / 10) % 1
        ang = i * 2.4
        cr.arc(70 * q * math.cos(ang), 110 + 70 * q * math.sin(ang) + 30, 6 * (1 - q), 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.9, 0.4, a * (1 - q))
        cr.fill()
    cr.restore()


def thermometer(cr, cx, cy, t, a, heat):
    cr.save()
    cr.translate(cx, cy)
    rounded(cr, -35, -230, 70, 330, 35)
    cr.set_source_rgba(1, 1, 1, 0.9 * a)
    cr.fill()
    cr.arc(0, 130, 70, 0, 2 * math.pi)
    cr.fill()
    col = (1, 0.3 + 0.5 * (1 - heat), 0.3)
    lvl = 80 + 280 * heat
    rounded(cr, -18, 110 - lvl, 36, lvl + 20, 18)
    cr.set_source_rgba(*col, a)
    cr.fill()
    cr.arc(0, 130, 52, 0, 2 * math.pi)
    cr.fill()
    cr.restore()


def illustration(cr, t, vis):
    if vis <= 0.001:
        return
    cy = 1200
    # intro: mixed bursts
    def B(st, en):
        return window(t, st, en)
    a0 = B(-1, 5.2) * vis
    if a0 > 0:
        for k, (dx, dy, col, off) in enumerate([(-250, -80, RED, 0.0), (220, 40, GREEN, 0.4), (0, -200, YELLOW, 0.8), (-60, 160, BLUE, 1.2)]):
            p = ((t + off) % 1.6) / 1.6
            burst(cr, W / 2 + dx, cy + dy, col, p, seed=k, R=220, alpha=a0)
    metals = [(5.2, 8.0, "Sr", 38, RED), (8.0, 10.8, "Ba", 56, GREEN), (10.8, 13.6, "Na", 11, YELLOW),
              (13.6, 16.4, "Ca", 20, ORANGE), (19.6, 22.6, "Cu", 29, BLUE)]
    for st, en, sym, num, col in metals:
        a = B(st, en) * vis
        if a > 0:
            p = ((t - st) % 1.3) / 1.3
            burst(cr, W / 2, cy - 40, col, p, seed=num, R=330, n=44, alpha=a)
            tile(cr, W / 2, cy + 120, sym, num, col, a, t)
    a = B(16.4, 19.6) * vis
    if a > 0:  # lonely blue burst vs many others dimmed
        for k, col in enumerate([RED, GREEN, YELLOW, ORANGE]):
            burst(cr, W / 2 + (-300 + k * 200), cy + 220, col, ((t + k * 0.3) % 1.4) / 1.4, seed=40 + k, R=120, alpha=0.35 * a)
        burst(cr, W / 2, cy - 60, BLUE, ((t - 16.4) % 1.6) / 1.6, seed=99, R=360, n=50, alpha=a)
        K.centered(cr, "?", W / 2, cy + 80, 200 + 20 * math.sin(t * 8), BLUE, a)
    a = B(22.6, 25.8) * vis
    if a > 0:
        heat = ease_out((t - 22.8) / 2.0)
        col = (0.3 + 0.7 * heat, 0.55 + 0.45 * heat, 1)
        burst(cr, W / 2 + 120, cy - 60, col, ((t - 22.6) % 1.4) / 1.4, seed=7, R=300, n=44, alpha=a)
        thermometer(cr, W / 2 - 260, cy + 60, t, a, heat)
    a = B(25.8, 29.0) * vis
    if a > 0:
        m = ease_out((t - 26.3) / 1.4)
        burst(cr, W / 2 - 260 * (1 - m), cy - 40, RED, ((t - 25.8) % 1.5) / 1.5, seed=3, R=230, alpha=a * (1 - 0.7 * m))
        burst(cr, W / 2 + 260 * (1 - m), cy - 40, BLUE, ((t - 25.8) % 1.5) / 1.5, seed=4, R=230, alpha=a * (1 - 0.7 * m))
        if m > 0.3:
            burst(cr, W / 2, cy - 40, PURPLE, ((t - 26.5) % 1.3) / 1.3, seed=5, R=340, n=48, alpha=a * m)
    a = B(29.0, 32.2) * vis
    if a > 0:
        rocket(cr, W / 2, cy + 80, t, a)
        n = int(2000 * ease_out((t - 29.2) / 2.0))
        K.centered(cr, f"{n}+ il", W / 2, cy - 280, 80, (1, 0.85, 0.3), a)
    a = B(32.2, 99) * vis
    if a > 0:
        for k, col in enumerate([RED, GREEN, BLUE, YELLOW, PURPLE, ORANGE]):
            ang = k * math.pi / 3
            p = ((t + k * 0.27) % 1.5) / 1.5
            burst(cr, W / 2 + 260 * math.cos(ang), cy + 160 * math.sin(ang), col, p, seed=60 + k, R=200, alpha=a)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        K.stills(sys.argv[2], [float(x) for x in sys.argv[3:]], DUR, background, illustration, BEATS, END_Q)
    else:
        sys.exit(K.render(sys.argv[1], DUR, background, illustration, BEATS, END_Q))
