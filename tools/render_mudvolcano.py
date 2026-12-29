import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
import kinetic as K
from kinetic import W, H, ease_out, ease_in, ease_back, clamp

DUR = 36.0
MUD, MUD2 = (0.45, 0.4, 0.35), (0.32, 0.28, 0.24)
BEATS = [
    dict(start=0.0, end=2.6, small="BİR SANİYƏ DAYAN!", big="Bu, dünyada\n*ən çox* bizdə\nvar!"),
    dict(start=2.6, end=5.2, small="NƏDİR?", big="*palçıq*\nvulkanları!"),
    dict(start=5.2, end=8.0, small="AZƏRBAYCANDA", big="təxminən\n*400* vulkan"),
    dict(start=8.0, end=10.8, small="BU İSƏ", big="dünyadakıların\n*yarısıdır!*"),
    dict(start=10.8, end=13.6, small="ƏN BÖYÜKLƏRİ", big="*1 km* enində!"),
    dict(start=13.6, end=16.4, small="AMMA BİLİRSƏN Kİ…", big="Qobustanda\npalçıq *soyuqdur!*"),
    dict(start=16.4, end=19.6, small="XƏZƏRİN DİBİNDƏ", big="*140-dan çox*\nvulkan var"),
    dict(start=19.6, end=22.6, small="BAKI ARXİPELAQINDA", big="*8 ada*\nvulkandan\nyaranıb!"),
    dict(start=22.6, end=25.8, small="XALQ ADLARI", big="*yanardağ*,\npilpilə, bozdağ"),
    dict(start=25.8, end=29.0, small="AMMA ƏN MARAQLISI…", big="alimlər onları\n*Marsla*\nmüqayisə edir!"),
    dict(start=29.0, end=32.2, small="ÇÜNKİ", big="Marsda da\n*oxşar* izlər var"),
    dict(start=32.2, end=34.6, small="QOBUSTANA GET!", big="Sən onları\n*görmüsən?*"),
]
END_Q = (32.6, "Şərhdə yaz!")

rnd = random.Random(29)
STARS = [(rnd.uniform(0, W), rnd.uniform(0, 1300), rnd.uniform(1, 3), rnd.random()) for _ in range(90)]
HILLS = [(i * 80, 1600 + 70 * math.sin(i * 0.7) + 40 * math.sin(i * 1.9)) for i in range(15)]


def background(cr, t, dur):
    ph = t / dur
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.06, 0.04, 0.12)
    g.add_color_stop_rgb(0.8, 0.22, 0.12, 0.16)
    cr.set_source(g); cr.paint()
    for x, y, r, o in STARS:
        cr.arc(x, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.3 + 0.5 * (0.5 + 0.5 * math.sin(2 * math.pi * (ph * 5 + o))))
        cr.fill()
    cr.move_to(0, H)
    for x, y in HILLS:
        cr.line_to(x, y)
    cr.line_to(W, H); cr.close_path()
    cr.set_source_rgb(0.18, 0.13, 0.12); cr.fill()
    # small bubbling cones on the horizon (periodic)
    for k, x in enumerate((140, 420, 760, 960)):
        y = 1620 + 20 * math.sin(k)
        cr.move_to(x - 60, y); cr.line_to(x - 12, y - 50); cr.line_to(x + 12, y - 50); cr.line_to(x + 60, y); cr.close_path()
        cr.set_source_rgb(0.26, 0.2, 0.18); cr.fill()
        q = (ph * (3 + k) + k * 0.3) % 1
        cr.arc(x, y - 55 - 40 * q, 8 * (1 - q) + 2, 0, 2 * math.pi)
        cr.set_source_rgba(0.6, 0.55, 0.5, 0.6 * (1 - q)); cr.fill()


def window(t, a, b, f=0.25):
    return ease_out((t - a) / f) * (1 - ease_in((t - b) / f))


def rounded(cr, x, y, w, h, r):
    cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def cone(cr, a, t, s=1.0, cold=False, fire=False):
    cr.save(); cr.scale(s, s)
    cr.move_to(-330, 220); cr.curve_to(-200, 150, -110, -40, -70, -90)
    cr.line_to(70, -90); cr.curve_to(110, -40, 200, 150, 330, 220); cr.close_path()
    g = cairo.LinearGradient(-330, 0, 330, 0)
    g.add_color_stop_rgba(0, *MUD2, a); g.add_color_stop_rgba(0.5, *MUD, a); g.add_color_stop_rgba(1, *MUD2, a)
    cr.set_source(g); cr.fill()
    # mud flows down the sides
    for k in (-1, 1):
        L = 120 + 40 * math.sin(t * 1.5 + k)
        cr.move_to(k * 40, -85); cr.curve_to(k * 60, -20, k * 90, 40, k * 110, -85 + L)
        cr.set_source_rgba(0.55, 0.5, 0.45, a); cr.set_line_width(26); cr.stroke()
    # crater with bubbles
    cr.save(); cr.translate(0, -92); cr.scale(1, 0.3); cr.arc(0, 0, 75, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.6, 0.55, 0.5, a); cr.fill()
    for k in range(4):
        q = (t * 1.3 + k / 4) % 1
        r = 14 + 30 * q
        cr.arc(-30 + k * 20, -100 - 25 * q, r, math.pi, 2 * math.pi)
        cr.set_source_rgba(0.65, 0.6, 0.55, a * (1 - q)); cr.set_line_width(6); cr.stroke()
    if fire:
        for k in range(6):
            q = (t * 2 + k / 6) % 1
            cr.arc(-20 + 8 * k, -120 - 160 * q, 30 * (1 - q) + 6, 0, 2 * math.pi)
            cr.set_source_rgba(1, 0.5 + 0.4 * q, 0.1, a * (1 - q)); cr.fill()
    cr.restore()
    if cold:
        # thermometer showing cold + snowflakes
        cr.save(); cr.translate(300, -120)
        rounded(cr, -28, -180, 56, 230, 28); cr.set_source_rgba(1, 1, 1, a); cr.fill()
        cr.arc(0, 70, 50, 0, 2 * math.pi); cr.fill()
        rounded(cr, -14, -20, 28, 90, 14); cr.set_source_rgba(0.3, 0.6, 1, a); cr.fill()
        cr.arc(0, 70, 36, 0, 2 * math.pi); cr.fill()
        cr.restore()
        for k in range(5):
            x = -300 + k * 130; y = -260 + 30 * math.sin(t * 2 + k)
            cr.save(); cr.translate(x, y); cr.rotate(t + k)
            for j in range(3):
                cr.move_to(-26, 0); cr.line_to(26, 0); cr.rotate(math.pi / 3)
            cr.set_source_rgba(0.8, 0.9, 1, a); cr.set_line_width(5); cr.stroke(); cr.restore()


def grid(cr, a, t):
    n = int(400 * ease_out((t - 5.3) / 2.2))
    show = min(100, n // 4 + 1)
    for i in range(show):
        x = -380 + (i % 10) * 84
        y = -260 + (i // 10) * 56
        cr.move_to(x - 30, y + 20); cr.line_to(x - 6, y - 14); cr.line_to(x + 6, y - 14); cr.line_to(x + 30, y + 20); cr.close_path()
        cr.set_source_rgba(*MUD, a); cr.fill()
    K.centered(cr, str(n), 0, 420, 120, (1, 0.85, 0.3), a)


def pie(cr, a, t):
    k = ease_out((t - 8.1) / 1.5)
    cr.arc(0, 0, 260, 0, 2 * math.pi); cr.set_source_rgba(0.25, 0.5, 0.85, a); cr.fill()
    cr.move_to(0, 0); cr.arc(0, 0, 260, -math.pi / 2, -math.pi / 2 + math.pi * k); cr.close_path()
    cr.set_source_rgba(1, 0.75, 0.2, a); cr.fill()
    K.centered(cr, f"{int(50 * k)}%", 0, 30, 120, (1, 1, 1), a)
    K.centered(cr, "DÜNYA", 0, 340, 60, (0.8, 0.85, 1), a)


def size_cmp(cr, a, t):
    cone(cr, a, t, s=1.05)
    k = ease_out((t - 11.0) / 1.2)
    cr.move_to(-350, 280); cr.line_to(-350 + 700 * k, 280)
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(10); cr.stroke()
    for s in (-350, -350 + 700 * k):
        cr.move_to(s, 250); cr.line_to(s, 310); cr.stroke()
    K.centered(cr, "1 km", 0, 390, 90, (1, 1, 1), a)
    # tiny person for scale
    cr.arc(300, 200, 8, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.rectangle(296, 208, 8, 14); cr.fill()


def underwater(cr, a, t):
    rounded(cr, -420, -330, 840, 660, 30); cr.set_source_rgba(0.05, 0.25, 0.4, a); cr.fill()
    cr.save(); rounded(cr, -420, -330, 840, 660, 30); cr.clip()
    for k in range(6):
        x = -330 + k * 130; y = 300
        cr.move_to(x - 60, y); cr.line_to(x - 15, y - 70 - 10 * (k % 2)); cr.line_to(x + 15, y - 70 - 10 * (k % 2)); cr.line_to(x + 60, y); cr.close_path()
        cr.set_source_rgba(*MUD2, a); cr.fill()
        for j in range(3):
            q = (t * 0.7 + j / 3 + k * 0.17) % 1
            cr.arc(x + 10 * math.sin(t * 3 + j), y - 80 - 520 * q, 8 + 6 * q, 0, 2 * math.pi)
            cr.set_source_rgba(0.7, 0.9, 1, a * 0.7 * (1 - q)); cr.set_line_width(4); cr.stroke()
    cr.restore()
    n = int(140 * ease_out((t - 16.5) / 1.8))
    K.centered(cr, f"{n}+", 0, -200, 110, (1, 1, 1), a)


def islands(cr, a, t):
    rounded(cr, -420, -300, 840, 600, 30); cr.set_source_rgba(0.08, 0.35, 0.55, a); cr.fill()
    pos = [(-300, -180), (-90, -210), (150, -170), (320, -100), (-260, 40), (0, 0), (240, 90), (-60, 190)]
    for i, (x, y) in enumerate(pos):
        p = ease_back((t - 19.8 - i * 0.18) / 0.4)
        if p <= 0:
            continue
        cr.save(); cr.translate(x, y + 6 * math.sin(t * 2 + i)); cr.scale(p, p)
        cr.save(); cr.scale(1.4, 0.6); cr.arc(0, 0, 50, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0.75, 0.65, 0.45, a); cr.fill()
        cr.move_to(-30, 0); cr.line_to(-8, -38); cr.line_to(8, -38); cr.line_to(30, 0); cr.close_path()
        cr.set_source_rgba(*MUD, a); cr.fill()
        K.centered(cr, str(i + 1), 0, 70, 40, (1, 1, 1), a)
        cr.restore()


def names(cr, a, t):
    labs = [("yanardağ", -260, True), ("pilpilə", 0, False), ("bozdağ", 260, False)]
    for k, (lab, x, fire) in enumerate(labs):
        cr.save(); cr.translate(x, 80 + 15 * math.sin(t * 3 + k)); cone(cr, a, t + k, s=0.45, fire=fire); cr.restore()
        rounded(cr, x - 120, 200, 240, 70, 16); cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.fill()
        K.centered(cr, lab, x, 250, 44, (0.3, 0.2, 0.1), a, shadow=False)


def mars(cr, a, t, cmp=False):
    cr.save()
    if cmp:
        cr.translate(-150, -80); cr.scale(0.7, 0.7)
    rg = cairo.RadialGradient(-80, -80, 30, 0, 0, 260)
    rg.add_color_stop_rgba(0, 0.95, 0.55, 0.35, a); rg.add_color_stop_rgba(1, 0.65, 0.25, 0.12, a)
    cr.arc(0, 0, 250, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
    rot = t * 0.4
    for k in range(6):
        ang = rot + k * 1.05
        if math.cos(ang) > -0.2:
            x = 200 * math.sin(ang); y = -150 + k * 60
            cr.save(); cr.translate(x, y); cr.scale(max(0.2, math.cos(ang)), 0.6)
            cr.arc(0, 0, 26 + 8 * (k % 2), 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(0.5, 0.2, 0.1, 0.7 * a); cr.fill()
    cr.restore()
    if cmp:
        cr.save(); cr.translate(230, 200); cone(cr, a, t, s=0.4); cr.restore()
        cr.move_to(30, 60); cr.line_to(150, 140)
        cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(8); cr.set_dash([16, 10]); cr.stroke(); cr.set_dash([])
        K.centered(cr, "≈", 90, 80, 120, (1, 0.85, 0.3), a)


def illustration(cr, t, vis):
    if vis <= 0.001:
        return
    cx, cy = W / 2, 1180 + 16 * math.sin(t * 1.6)
    cr.save(); cr.translate(cx, cy)
    sc = (ease_back(vis) if t < 2 else vis) * 1.0
    cr.scale(max(sc, 0.001), max(sc, 0.001))
    parts = [
        (window(t, -1, 5.2), lambda al: cone(cr, al, t)),
        (window(t, 5.2, 8.0), lambda al: grid(cr, al, t)),
        (window(t, 8.0, 10.8), lambda al: pie(cr, al, t)),
        (window(t, 10.8, 13.6), lambda al: size_cmp(cr, al, t)),
        (window(t, 13.6, 16.4), lambda al: cone(cr, al, t, cold=True)),
        (window(t, 16.4, 19.6), lambda al: underwater(cr, al, t)),
        (window(t, 19.6, 22.6), lambda al: islands(cr, al, t)),
        (window(t, 22.6, 25.8), lambda al: names(cr, al, t)),
        (window(t, 25.8, 29.0), lambda al: mars(cr, al, t)),
        (window(t, 29.0, 32.2), lambda al: mars(cr, al, t, cmp=True)),
        (window(t, 32.2, 99), lambda al: cone(cr, al, t, fire=True)),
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
