import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

DUR = 36.0
BEATS = [
    dict(start=0.0, end=2.6, small="BİR SANİYƏ DAYAN!", big="Bu gün\n*kinonun*\ndoğum günüdür!"),
    dict(start=2.6, end=5.2, small="28 DEKABR 1895, PARİS", big="ilk *pullu*\nkino seansı"),
    dict(start=5.2, end=8.0, small="TAMAŞAÇI SAYI?", big="cəmi\n*35 nəfər!*"),
    dict(start=8.0, end=10.8, small="BİLETİN QİYMƏTİ", big="*1 frank*", size=120),
    dict(start=10.8, end=13.6, small="ZAL NƏ İDİ?", big="köhnə\n*bilyard* otağı!"),
    dict(start=13.6, end=16.4, small="PROQRAMDA", big="*10* qısa film"),
    dict(start=16.4, end=19.6, small="HƏR BİRİ", big="cəmi\n*50 saniyə!*"),
    dict(start=19.6, end=22.6, small="PROYEKTOR NECƏ İŞLƏYİRDİ?", big="*əllə*\nfırladılırdı!"),
    dict(start=22.6, end=25.8, small="BÜTÜN SEANS", big="təxminən\n*20 dəqiqə*"),
    dict(start=25.8, end=29.0, small="AMMA ƏN MARAQLISI…", big="əvvəl filmə\n*1 nəfər* baxırdı"),
    dict(start=29.0, end=32.2, small="LÜMYER QARDAŞLARI", big="hamıya birdən\n*ekranda* göstərdi"),
    dict(start=32.2, end=34.6, small="BƏS SƏN?", big="Sonuncu dəfə\n*kinoya* nə vaxt\ngetmisən?"),
]
END_Q = (32.6, "Şərhdə yaz!")

rnd = random.Random(28)
DUST = [(rnd.uniform(300, 780), rnd.uniform(0, 1400), rnd.uniform(2, 5), rnd.choice([1, 2]), rnd.random()) for _ in range(50)]


def background(cr, t, dur):
    ph = t / dur
    cr.set_source_rgb(0.05, 0.02, 0.04)
    cr.paint()
    # projector beam from top centre
    beam = cairo.LinearGradient(0, 0, 0, H)
    beam.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.16)
    beam.add_color_stop_rgba(1, 1, 0.95, 0.8, 0.0)
    cr.move_to(W / 2 - 40, 0); cr.line_to(W / 2 + 40, 0); cr.line_to(W - 120, H); cr.line_to(120, H); cr.close_path()
    cr.set_source(beam); cr.fill()
    for x, y0, r, c, o in DUST:
        y = (y0 + ph * c * 1400) % 1400
        cr.arc(x + 20 * math.sin(2 * math.pi * (ph * 3 + o)), y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.95, 0.8, 0.35); cr.fill()
    # red curtains swaying (periodic)
    for side in (-1, 1):
        for k in range(6):
            x0 = (0 if side < 0 else W) + side * (-k * 14)
            sway = 10 * math.sin(2 * math.pi * (ph * 4) + k)
            cr.move_to(x0, 0)
            cr.curve_to(x0 - side * (20 + sway), 600, x0 - side * (10 - sway), 1200, x0 - side * (35 + sway), H)
            cr.line_to(x0 + side * 120, H); cr.line_to(x0 + side * 120, 0); cr.close_path()
            shade = 0.45 + 0.1 * (k % 2)
            cr.set_source_rgb(shade, 0.04, 0.08); cr.fill()
    # film grain flicker
    fl = 0.04 * (0.5 + 0.5 * math.sin(2 * math.pi * ph * 60))
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, fl * 0.5); cr.fill()


def window(t, a, b, f=0.25):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def rounded(cr, x, y, w, h, r):
    cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def reel(cr, a, t, x=0, y=0, r=220):
    cr.save(); cr.translate(x, y); cr.rotate(t * 2.5)
    cr.arc(0, 0, r, 0, 2 * math.pi); cr.set_source_rgba(0.75, 0.75, 0.8, a); cr.fill()
    for k in range(6):
        ang = k * math.pi / 3
        cr.arc(r * 0.55 * math.cos(ang), r * 0.55 * math.sin(ang), r * 0.22, 0, 2 * math.pi)
        cr.set_source_rgba(0.08, 0.04, 0.06, a); cr.fill()
    cr.arc(0, 0, r * 0.12, 0, 2 * math.pi); cr.set_source_rgba(0.3, 0.3, 0.35, a); cr.fill()
    cr.restore()


def calendar(cr, a, t):
    rounded(cr, -170, -190, 340, 380, 28); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    rounded(cr, -170, -190, 340, 110, 28); cr.set_source_rgba(0.9, 0.25, 0.3, a); cr.fill()
    K.centered(cr, "DEKABR", 0, -118, 50, (1, 1, 1), a, shadow=False)
    K.centered(cr, "28", 0, 90, 170, (0.1, 0.12, 0.2), a, scale=1 + 0.06 * math.sin(t * 5), shadow=False)
    yr = int(2026 - 131 * ease_out((t - 2.8) / 1.8))
    K.centered(cr, str(yr), 0, 165, 50, (0.4, 0.4, 0.5), a, shadow=False)


def person(cr, x, y, s, col, a):
    cr.arc(x, y - 40 * s, 26 * s, 0, 2 * math.pi)
    cr.move_to(x - 40 * s, y + 40 * s); cr.curve_to(x - 40 * s, y - 10 * s, x + 40 * s, y - 10 * s, x + 40 * s, y + 40 * s)
    cr.close_path(); cr.set_source_rgba(*col, a); cr.fill()


def audience(cr, a, t):
    n = min(35, int(35 * ease_out((t - 5.3) / 1.8)) + 1)
    for i in range(n):
        row, colm = i // 7, i % 7
        x = -330 + colm * 110 + (row % 2) * 30
        y = -200 + row * 100
        person(cr, x, y + 4 * math.sin(t * 6 + i), 1.0, (0.85, 0.75, 0.6), a)
    K.centered(cr, str(n), 0, 380, 110, (1, 0.85, 0.3), a)


def ticket(cr, a, t):
    cr.save(); cr.rotate(-0.12 + 0.06 * math.sin(t * 3))
    rounded(cr, -280, -150, 560, 300, 24); cr.set_source_rgba(1, 0.85, 0.35, a); cr.fill()
    for s in (-1, 1):
        cr.arc(s * 280, 0, 45, 0, 2 * math.pi); cr.set_source_rgba(0.05, 0.02, 0.04, a); cr.fill()
    cr.move_to(140, -150); cr.line_to(140, 150)
    cr.set_source_rgba(0.6, 0.4, 0.1, a); cr.set_dash([16, 12]); cr.set_line_width(5); cr.stroke(); cr.set_dash([])
    K.centered(cr, "1 F", -60, 40, 140, (0.5, 0.2, 0.05), a, shadow=False)
    K.centered(cr, "1895", 210, 20, 46, (0.5, 0.2, 0.05), a, shadow=False)
    cr.restore()


def billiard(cr, a, t):
    rounded(cr, -330, -200, 660, 400, 30); cr.set_source_rgba(0.4, 0.22, 0.1, a); cr.fill()
    rounded(cr, -290, -160, 580, 320, 16); cr.set_source_rgba(0.1, 0.5, 0.25, a); cr.fill()
    for px, py in ((-290, -160), (0, -165), (290, -160), (-290, 160), (0, 165), (290, 160)):
        cr.arc(px, py, 24, 0, 2 * math.pi); cr.set_source_rgba(0.03, 0.03, 0.03, a); cr.fill()
    cols = [(1, 1, 1), (0.95, 0.8, 0.1), (0.85, 0.15, 0.15), (0.2, 0.3, 0.9), (0.6, 0.2, 0.7)]
    for i, c in enumerate(cols):
        x = -200 + i * 100 + 40 * math.sin(t * 2 + i * 1.3)
        y = -60 + (i % 2) * 110 + 30 * math.cos(t * 1.7 + i)
        cr.arc(x, y, 26, 0, 2 * math.pi); cr.set_source_rgba(*c, a); cr.fill()


def filmstrip(cr, a, t, frames=10):
    off = (t * 220) % 260
    cr.rectangle(-W, -170, 2 * W, 340); cr.set_source_rgba(0.1, 0.08, 0.08, a); cr.fill()
    for i in range(-6, 7):
        x = i * 260 - off
        rounded(cr, x - 105, -110, 210, 220, 10); cr.set_source_rgba(0.85, 0.82, 0.7, a); cr.fill()
        num = (i % frames) + 1
        K.centered(cr, str(num), x, 30, 100, (0.2, 0.15, 0.1), a, shadow=False)
        for yy in (-150, 130):
            for k in range(4):
                cr.rectangle(x - 110 + k * 60, yy, 30, 20)
            cr.set_source_rgba(0.05, 0.02, 0.04, a); cr.fill()


def stopwatch(cr, a, t):
    sec = 50 * ease_out((t - 16.5) / 2.6)
    cr.arc(0, 30, 230, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.rectangle(-30, -250, 60, 60); cr.set_source_rgba(0.85, 0.85, 0.9, a); cr.fill()
    cr.move_to(0, 30); cr.arc(0, 30, 200, -math.pi / 2, -math.pi / 2 + 2 * math.pi * sec / 60); cr.close_path()
    cr.set_source_rgba(1, 0.75, 0.2, 0.6 * a); cr.fill()
    ang = -math.pi / 2 + 2 * math.pi * sec / 60
    cr.move_to(0, 30); cr.line_to(190 * math.cos(ang), 30 + 190 * math.sin(ang))
    cr.set_source_rgba(0.85, 0.15, 0.15, a); cr.set_line_width(12); cr.stroke()
    K.centered(cr, f"{int(sec)} s", 0, 110, 80, (0.15, 0.1, 0.1), a, shadow=False)


def projector(cr, a, t):
    rounded(cr, -220, -120, 380, 240, 24); cr.set_source_rgba(0.25, 0.22, 0.2, a); cr.fill()
    cr.rectangle(160, -50, 110, 100); cr.set_source_rgba(0.35, 0.32, 0.3, a); cr.fill()
    cr.move_to(270, -40); cr.line_to(520, -200); cr.line_to(520, 200); cr.line_to(270, 40); cr.close_path()
    cr.set_source_rgba(1, 0.95, 0.7, 0.25 * a); cr.fill()
    reel(cr, a, t, -140, -230, 110); reel(cr, a, t, 80, -230, 110)
    ang = t * 6  # hand crank
    cx, cy = -260, 40
    cr.move_to(cx, cy); cr.line_to(cx + 90 * math.cos(ang), cy + 90 * math.sin(ang))
    cr.set_source_rgba(0.75, 0.75, 0.8, a); cr.set_line_width(16); cr.stroke()
    cr.arc(cx + 90 * math.cos(ang), cy + 90 * math.sin(ang), 26, 0, 2 * math.pi)
    cr.set_source_rgba(0.95, 0.8, 0.65, a); cr.fill()


def clock20(cr, a, t):
    m = 20 * ease_out((t - 22.7) / 2.6)
    cr.arc(0, 0, 240, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.move_to(0, 0); cr.arc(0, 0, 210, -math.pi / 2, -math.pi / 2 + 2 * math.pi * m / 60); cr.close_path()
    cr.set_source_rgba(0.9, 0.25, 0.3, 0.7 * a); cr.fill()
    for k in range(12):
        ang = k * math.pi / 6
        cr.move_to(195 * math.cos(ang), 195 * math.sin(ang)); cr.line_to(225 * math.cos(ang), 225 * math.sin(ang))
    cr.set_source_rgba(0.2, 0.2, 0.25, a); cr.set_line_width(8); cr.stroke()
    K.centered(cr, f"{int(m)} dəq", 0, 330, 90, (1, 1, 1), a)


def peepbox(cr, a, t):
    rounded(cr, -160, -260, 320, 480, 20); cr.set_source_rgba(0.45, 0.28, 0.15, a); cr.fill()
    rounded(cr, -70, -300, 140, 60, 14); cr.set_source_rgba(0.2, 0.2, 0.2, a); cr.fill()
    # single viewer bending over
    cr.save(); cr.translate(-60, -330 + 8 * math.sin(t * 3))
    person(cr, 0, 0, 1.6, (0.85, 0.75, 0.6), a)
    cr.restore()
    K.centered(cr, "1", 260, -100, 200, (1, 0.85, 0.3), a)


def screen_crowd(cr, a, t):
    rounded(cr, -380, -330, 760, 380, 10); cr.set_source_rgba(0.95, 0.95, 0.9, a); cr.fill()
    # moving train silhouette on screen
    x = -420 + ((t - 29) * 260) % 900
    cr.save(); cr.rectangle(-380, -330, 760, 380); cr.clip()
    for k in range(3):
        rounded(cr, x - k * 190, -180, 170, 110, 12); cr.set_source_rgba(0.2, 0.2, 0.22, a); cr.fill()
    cr.restore()
    for i in range(14):
        row, c = i // 7, i % 7
        person(cr, -330 + c * 110 + row * 50, 160 + row * 90 + 4 * math.sin(t * 5 + i), 1.1, (0.12, 0.08, 0.1), a)


def popcorn(cr, a, t):
    cr.move_to(-170, -100); cr.line_to(170, -100); cr.line_to(120, 260); cr.line_to(-120, 260); cr.close_path()
    cr.set_source_rgba(1, 1, 1, a); cr.fill()
    for k in range(5):
        cr.move_to(-150 + k * 70, -100); cr.line_to(-110 + k * 52, 260)
        cr.line_to(-85 + k * 52, 260); cr.line_to(-115 + k * 70, -100); cr.close_path()
        cr.set_source_rgba(0.9, 0.2, 0.25, a); cr.fill()
    r = random.Random(4)
    for k in range(22):
        x = r.uniform(-160, 160)
        y = -110 - r.uniform(0, 90) - abs(30 * math.sin(t * 4 + k)) * (k % 3 == 0)
        cr.arc(x, y, r.uniform(22, 32), 0, 2 * math.pi); cr.set_source_rgba(1, 0.95, 0.75, a); cr.fill()


def illustration(cr, t, vis):
    if vis <= 0.001:
        return
    cx, cy = W / 2, 1230 + 16 * math.sin(t * 1.6)
    cr.save(); cr.translate(cx, cy)
    sc = (ease_back(vis) if t < 2 else vis) * 1.0
    cr.scale(max(sc, 0.001), max(sc, 0.001))
    parts = [
        (window(t, -1, 2.6), lambda al: reel(cr, al, t)),
        (window(t, 2.6, 5.2), lambda al: calendar(cr, al, t)),
        (window(t, 5.2, 8.0), lambda al: audience(cr, al, t)),
        (window(t, 8.0, 10.8), lambda al: ticket(cr, al, t)),
        (window(t, 10.8, 13.6), lambda al: billiard(cr, al, t)),
        (window(t, 13.6, 16.4), lambda al: filmstrip(cr, al, t)),
        (window(t, 16.4, 19.6), lambda al: stopwatch(cr, al, t)),
        (window(t, 19.6, 22.6), lambda al: projector(cr, al, t)),
        (window(t, 22.6, 25.8), lambda al: clock20(cr, al, t)),
        (window(t, 25.8, 29.0), lambda al: peepbox(cr, al, t)),
        (window(t, 29.0, 32.2), lambda al: screen_crowd(cr, al, t)),
        (window(t, 32.2, 99), lambda al: popcorn(cr, al, t)),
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
