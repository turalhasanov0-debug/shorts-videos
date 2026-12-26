import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

DUR = 36.0
GLOW = (0.45, 1.0, 0.75)
BEATS = [
    dict(start=0.0, end=2.6, small="BİR SANİYƏ DAYAN!", big="Bu dəftər\n*128 ildir*\nşüa saçır!"),
    dict(start=2.6, end=5.2, small="BU GÜN, 26 DEKABR 1898", big="yeni element\n*kəşf edildi*"),
    dict(start=5.2, end=8.0, small="ADI", big="*RADİUM*", size=130),
    dict(start=8.0, end=10.8, small="LATINCA", big="*radius* —\n«şüa» deməkdir"),
    dict(start=10.8, end=13.6, small="QARANLIQDA", big="*parıldayır!*"),
    dict(start=13.6, end=16.4, small="AMMA TAPMAQ ÜÇÜN…", big="*tonlarla*\nfiliz lazım\noldu"),
    dict(start=16.4, end=19.6, small="VƏ ƏLDƏ ETDİLƏR…", big="cəmi\n*0,1 qram!*"),
    dict(start=19.6, end=22.6, small="1921-Cİ İLDƏ 1 QRAMI", big="*100 000*\ndollar idi!"),
    dict(start=22.6, end=25.8, small="AMMA ƏN MARAQLISI…", big="dəftərləri\nhələ də\n*radioaktivdir*"),
    dict(start=25.8, end=29.0, small="ONLAR SAXLANILIR", big="*qurğuşun*\nqutularda!"),
    dict(start=29.0, end=32.2, small="OXUMAQ ÜÇÜN", big="*qoruyucu*\ngeyim lazımdır"),
    dict(start=32.2, end=34.6, small="MARİ KÜRİ", big="*2 elmdə* Nobel\nalan tək insan!"),
]
END_Q = (32.6, "Bilirdin? Şərhdə yaz!")

rnd = random.Random(26)
PARTS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6), rnd.choice([1, 2]), rnd.random()) for _ in range(70)]


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.01, 0.06, 0.07)
    g.add_color_stop_rgb(1, 0.0, 0.02, 0.03)
    cr.set_source(g)
    cr.paint()
    # faint periodic-table grid drifting (period = dur)
    off = (ph * 120) % 120
    cr.set_line_width(2)
    cr.set_source_rgba(0.3, 1, 0.7, 0.05)
    for i in range(-1, 11):
        for j in range(-1, 18):
            cr.rectangle(i * 120 - off + 10, j * 120 + off * 0.5 - 50, 100, 100)
    cr.stroke()
    for x, y0, r, c, o in PARTS:
        y = (y0 - ph * c * H) % H
        a = 0.3 + 0.4 * (0.5 + 0.5 * math.sin(2 * math.pi * (ph * 5 + o)))
        cr.arc(x + 10 * math.sin(2 * math.pi * (ph * 2 + o)), y, r, 0, 2 * math.pi)
        cr.set_source_rgba(*GLOW, a)
        cr.fill()


def window(t, a, b, f=0.25):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def rounded(cr, x, y, w, h, r):
    cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def waves(cr, a, t, r0=200, col=GLOW):
    for k in range(4):
        q = ((t * 0.8 + k / 4) % 1)
        cr.arc(0, 0, r0 + 220 * q, 0, 2 * math.pi)
        cr.set_source_rgba(*col, a * 0.6 * (1 - q))
        cr.set_line_width(8)
        cr.stroke()


def notebook(cr, a, t, rays=True):
    if rays:
        waves(cr, a, t)
    cr.save()
    cr.rotate(-0.08 + 0.05 * math.sin(t * 2))
    rounded(cr, -170, -220, 340, 440, 18)
    cr.set_source_rgba(0.45, 0.3, 0.2, a); cr.fill()
    rounded(cr, -150, -205, 310, 410, 12)
    cr.set_source_rgba(0.93, 0.88, 0.75, a); cr.fill()
    for i in range(9):
        cr.move_to(-120, -150 + i * 40); cr.line_to(130 - (i % 3) * 40, -150 + i * 40)
    cr.set_source_rgba(0.3, 0.3, 0.4, 0.6 * a); cr.set_line_width(5); cr.stroke()
    K.centered(cr, "Ra", 0, 40, 90, (0.2, 0.6, 0.45), a * (0.6 + 0.4 * math.sin(t * 6)), shadow=False)
    cr.restore()


def calendar(cr, a, t):
    rounded(cr, -170, -190, 340, 380, 28)
    cr.set_source_rgba(1, 1, 1, a); cr.fill()
    rounded(cr, -170, -190, 340, 110, 28)
    cr.set_source_rgba(0.9, 0.25, 0.3, a); cr.fill()
    K.centered(cr, "DEKABR", 0, -118, 50, (1, 1, 1), a, shadow=False)
    K.centered(cr, "26", 0, 90, 170, (0.1, 0.12, 0.2), a, scale=1 + 0.06 * math.sin(t * 5), shadow=False)
    yr = int(2026 - 128 * ease_out((t - 2.8) / 1.8))
    K.centered(cr, str(yr), 0, 165, 50, (0.4, 0.4, 0.5), a, shadow=False)


def tile(cr, a, t, glow=0.0, rays=False):
    if rays:
        for i in range(16):
            ang = i * math.pi / 8 + t * 0.6
            L = 260 + 60 * math.sin(t * 5 + i)
            cr.move_to(170 * math.cos(ang), 170 * math.sin(ang)); cr.line_to(L * math.cos(ang), L * math.sin(ang))
        cr.set_source_rgba(*GLOW, a * 0.8); cr.set_line_width(10); cr.stroke()
    if glow > 0:
        for rr, al in ((330, 0.08), (260, 0.14), (200, 0.22)):
            cr.arc(0, 0, rr * (1 + 0.05 * math.sin(t * 6)), 0, 2 * math.pi)
            cr.set_source_rgba(*GLOW, al * glow * a); cr.fill()
    s = 300
    cr.save(); cr.rotate(0.06 * math.sin(t * 3))
    rounded(cr, -s / 2, -s / 2, s, s, 30)
    cr.set_source_rgba(0.05, 0.2, 0.15, a); cr.fill_preserve()
    cr.set_source_rgba(*GLOW, a); cr.set_line_width(8); cr.stroke()
    K.centered(cr, "Ra", 0, 55, 150, (1, 1, 1), a)
    K.word(cr, "88", -s / 2 + 22, -s / 2 + 56, 46, GLOW, a, shadow=False)
    cr.restore()


def ore(cr, a, t):
    n = int(14 * ease_out((t - 13.8) / 2.0)) + 1
    r = random.Random(3)
    for i in range(n):
        x = r.uniform(-260, 260)
        y = 200 - (i // 4) * 70 - r.uniform(0, 30)
        cr.save(); cr.translate(x, y); cr.rotate(r.uniform(0, 3))
        cr.move_to(-60, 0); cr.line_to(-20, -50); cr.line_to(50, -35); cr.line_to(65, 20); cr.line_to(0, 45); cr.close_path()
        cr.set_source_rgba(0.15 + 0.05 * (i % 3), 0.15, 0.16, a); cr.fill_preserve()
        cr.set_source_rgba(0.4, 0.4, 0.45, a); cr.set_line_width(3); cr.stroke()
        cr.restore()
    rounded(cr, -180, -330, 360, 110, 20)
    cr.set_source_rgba(0.9, 0.9, 0.95, a); cr.fill()
    K.centered(cr, f"{n} TON", 0, -255, 70, (0.1, 0.1, 0.15), a, shadow=False)


def vial(cr, a, t):
    tilt = 0.12 * math.sin(t * 2)
    cr.save(); cr.rotate(tilt)
    cr.move_to(-300, 0); cr.line_to(300, 0)
    cr.set_source_rgba(0.85, 0.85, 0.9, a); cr.set_line_width(14); cr.stroke()
    cr.restore()
    cr.move_to(0, 0); cr.line_to(0, 240)
    cr.set_source_rgba(0.85, 0.85, 0.9, a); cr.set_line_width(18); cr.stroke()
    rounded(cr, -140, 230, 280, 40, 10); cr.fill()
    for s in (-1, 1):
        px = s * 280 * math.cos(tilt); py = s * 280 * math.sin(tilt)
        cr.move_to(px - 90, py + 110); cr.line_to(px + 90, py + 110)
        cr.set_source_rgba(0.85, 0.85, 0.9, a); cr.set_line_width(10); cr.stroke()
        if s == -1:  # tiny glowing vial
            for rr, al in ((70, 0.15), (40, 0.3)):
                cr.arc(px, py + 70, rr * (1 + 0.1 * math.sin(t * 7)), 0, 2 * math.pi)
                cr.set_source_rgba(*GLOW, al * a); cr.fill()
            rounded(cr, px - 14, py + 40, 28, 66, 10)
            cr.set_source_rgba(*GLOW, a); cr.fill()
        else:
            cr.arc(px, py + 60, 45, 0, 2 * math.pi)
            cr.set_source_rgba(0.6, 0.6, 0.65, a); cr.fill()
            K.centered(cr, "?", px, py + 80, 60, (1, 1, 1), a, shadow=False)


def money(cr, a, t):
    n = int(100000 * ease_out((t - 19.8) / 2.0))
    for i in range(8):
        y = 200 - i * 34
        cr.save(); cr.translate(-150, y); cr.scale(1, 0.35)
        cr.arc(0, 0, 110, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(1, 0.8, 0.25, a); cr.fill_preserve()
        cr.set_source_rgba(0.75, 0.55, 0.1, a); cr.set_line_width(4); cr.stroke()
    for i in range(5):
        q = (t * 1.2 + i / 5) % 1
        cr.save(); cr.translate(150 + 40 * math.sin(i * 2), -260 + 420 * q); cr.rotate(q * 6)
        rounded(cr, -70, -35, 140, 70, 8)
        cr.set_source_rgba(0.45, 0.8, 0.45, a * (1 - q * 0.3)); cr.fill()
        K.centered(cr, "$", 0, 18, 50, (0.1, 0.35, 0.1), a, shadow=False)
        cr.restore()
    K.centered(cr, "$" + f"{n:,}".replace(",", " "), 0, -230, 100, (1, 0.85, 0.3), a)


def lead_box(cr, a, t):
    k = ease_out((t - 26.3) / 0.8)
    rounded(cr, -230, -40, 460, 300, 20)
    cr.set_source_rgba(0.45, 0.47, 0.52, a); cr.fill()
    cr.save(); cr.translate(0, -40 * (1 - k)); cr.scale(0.55, 0.55)
    notebook(cr, a * (1 - k * 0.8), t, rays=False)
    cr.restore()
    cr.save(); cr.translate(-230, -40); cr.rotate(-1.4 * (1 - k))
    rounded(cr, 0, -50, 460, 60, 14)
    cr.set_source_rgba(0.55, 0.57, 0.62, a); cr.fill(); cr.restore()
    K.centered(cr, "Pb", 0, 170, 110, (0.85, 0.87, 0.9), a)


def trefoil(cr, a, t):
    cr.save(); cr.rotate(t * 0.5)
    cr.arc(0, 0, 230, 0, 2 * math.pi)
    cr.set_source_rgba(1, 0.85, 0.1, a); cr.fill()
    for i in range(3):
        a0 = i * 2 * math.pi / 3 - math.pi / 2 - math.pi / 6
        cr.move_to(0, 0); cr.arc(0, 0, 200, a0, a0 + math.pi / 3); cr.close_path()
        cr.set_source_rgba(0.1, 0.1, 0.1, a); cr.fill()
    cr.arc(0, 0, 50, 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.1, a); cr.fill()
    cr.arc(0, 0, 32, 0, 2 * math.pi); cr.set_source_rgba(0.1, 0.1, 0.1, a); cr.fill()
    cr.restore()


def medals(cr, a, t):
    for s, lab in ((-1, "FİZİKA"), (1, "KİMYA")):
        cr.save(); cr.translate(s * 200, 30 * math.sin(t * 3 + s))
        cr.move_to(-60, -300); cr.line_to(0, -130); cr.line_to(60, -300)
        cr.set_source_rgba(0.2, 0.4, 0.9, a); cr.set_line_width(30); cr.stroke()
        cr.arc(0, 0, 140, 0, 2 * math.pi); cr.set_source_rgba(1, 0.8, 0.25, a); cr.fill()
        cr.arc(0, 0, 110, 0, 2 * math.pi); cr.set_source_rgba(1, 0.9, 0.45, a); cr.fill()
        K.centered(cr, lab, 0, 16, 40, (0.5, 0.35, 0.05), a, shadow=False)
        cr.restore()


def illustration(cr, t, vis):
    if vis <= 0.001:
        return
    cx, cy = W / 2, 1240 + 18 * math.sin(t * 1.6)
    cr.save(); cr.translate(cx, cy)
    sc = (ease_back(vis) if t < 2 else vis) * 1.05
    cr.scale(max(sc, 0.001), max(sc, 0.001))
    parts = [
        (window(t, -1, 2.6), lambda al: notebook(cr, al, t)),
        (window(t, 2.6, 5.2), lambda al: calendar(cr, al, t)),
        (window(t, 5.2, 8.0), lambda al: tile(cr, al, t)),
        (window(t, 8.0, 10.8), lambda al: tile(cr, al, t, rays=True)),
        (window(t, 10.8, 13.6), lambda al: tile(cr, al, t, glow=1.0)),
        (window(t, 13.6, 16.4), lambda al: ore(cr, al, t)),
        (window(t, 16.4, 19.6), lambda al: vial(cr, al, t)),
        (window(t, 19.6, 22.6), lambda al: money(cr, al, t)),
        (window(t, 22.6, 25.8), lambda al: notebook(cr, al, t)),
        (window(t, 25.8, 29.0), lambda al: lead_box(cr, al, t)),
        (window(t, 29.0, 32.2), lambda al: trefoil(cr, al, t)),
        (window(t, 32.2, 99), lambda al: medals(cr, al, t)),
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
