import math, subprocess, sys, random
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 32.0
OUT = sys.argv[1]

# caption timeline: (start, end, small, big, big_color)
SCENES = [
    (0.0, 4.5, "DID YOU KNOW?", "A day on Venus is\nlonger than\nits YEAR", (1.0, 0.85, 0.3)),
    (4.5, 10.0, "ONE SPIN ON ITS AXIS", "243\nEarth days", (1.0, 1.0, 1.0)),
    (10.0, 15.0, "ONE TRIP AROUND THE SUN", "only 225\nEarth days", (1.0, 1.0, 1.0)),
    (15.0, 21.0, "AND IT SPINS", "BACKWARDS", (1.0, 0.45, 0.45)),
    (21.0, 26.5, "SO THE SUN RISES IN THE", "WEST", (1.0, 0.8, 0.35)),
    (26.5, 32.0, "AND SETS IN THE", "EAST", (0.6, 0.75, 1.0)),
]
END_Q = (28.0, "Which planet next? \u2193")

random.seed(3)
BUBBLES = [(random.uniform(40, W - 40), random.uniform(0, H), random.uniform(6, 22), random.uniform(40, 120)) for _ in range(40)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def heart_path(cr, x, y, s):
    cr.move_to(x, y + s * 0.35)
    cr.curve_to(x - s * 1.1, y - s * 0.35, x - s * 0.45, y - s * 1.05, x, y - s * 0.45)
    cr.curve_to(x + s * 0.45, y - s * 1.05, x + s * 1.1, y - s * 0.35, x, y + s * 0.35)
    cr.close_path()


def text_center(cr, txt, cx, y, size, color, alpha, bold=True, shadow=True):
    cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    lines = txt.split("\n")
    for i, line in enumerate(lines):
        xb, yb, ew, eh, xa, ya = cr.text_extents(line)
        x = cx - ew / 2 - xb
        yy = y + i * size * 1.18
        if shadow:
            cr.set_source_rgba(0, 0, 0, 0.55 * alpha)
            cr.move_to(x + 4, yy + 5)
            cr.show_text(line)
        cr.set_source_rgba(*color, alpha)
        cr.move_to(x, yy)
        cr.show_text(line)


def draw(t, surf):
    cr = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.05, 0.03, 0.14)
    g.add_color_stop_rgb(1, 0.01, 0.01, 0.05)
    cr.set_source(g); cr.paint()
    # stars
    for bx, by, r, sp in BUBBLES:
        tw = 0.5 + 0.5 * math.sin(t * 2 + bx)
        cr.arc(bx, by, r * 0.18, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.3 + 0.5 * tw); cr.fill()
    # sun
    sx, sy = 540, 1050
    for rr, a in ((330, 0.06), (250, 0.1), (190, 0.18)):
        cr.arc(sx, sy, rr + 8 * math.sin(t * 2), 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.75, 0.2, a); cr.fill()
    rg = cairo.RadialGradient(sx - 30, sy - 30, 10, sx, sy, 130)
    rg.add_color_stop_rgb(0, 1, 0.97, 0.7); rg.add_color_stop_rgb(1, 1, 0.65, 0.1)
    cr.arc(sx, sy, 130, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
    # orbit
    cr.save(); cr.translate(sx, sy); cr.scale(1, 0.42)
    cr.arc(0, 0, 400, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(3); cr.set_dash([14, 12]); cr.stroke(); cr.set_dash([])
    # venus position (orbit counter-clockwise), drawn behind sun when at back
    ang = -t * 0.35 + 1.2
    vx, vy = sx + 400 * math.cos(ang), sy + 168 * math.sin(ang)
    R = 110 * (0.85 + 0.15 * (math.sin(ang) + 1) / 2)
    def venus():
        cr.save(); cr.arc(vx, vy, R, 0, 2 * math.pi); cr.clip()
        vg = cairo.RadialGradient(vx - R * 0.4, vy - R * 0.4, 5, vx, vy, R)
        vg.add_color_stop_rgb(0, 1, 0.92, 0.7); vg.add_color_stop_rgb(1, 0.85, 0.6, 0.3)
        cr.set_source(vg); cr.paint()
        # bands moving backwards (to the left)
        off = (-t * 25) % 80
        for k in range(-3, 6):
            y0 = vy - R + k * 40
            cr.move_to(vx - R - 40, y0)
            for xx in range(0, int(2 * R + 80), 20):
                cr.line_to(vx - R - 40 + xx, y0 + 10 * math.sin((xx + off * 4) / 40))
            cr.set_source_rgba(0.75, 0.5, 0.25, 0.35); cr.set_line_width(10); cr.stroke()
        # night side shading (away from sun)
        dx, dy = vx - sx, vy - sy; d = math.hypot(dx, dy) or 1
        sg = cairo.LinearGradient(vx - dx / d * R, vy - dy / d * R, vx + dx / d * R, vy + dy / d * R)
        sg.add_color_stop_rgba(0, 0, 0, 0, 0); sg.add_color_stop_rgba(1, 0, 0, 0.05, 0.75)
        cr.set_source(sg); cr.paint(); cr.restore()
        # backwards spin arrow
        if t >= 15:
            a0 = ease((t - 15) / 0.6)
            cr.save(); cr.translate(vx, vy); cr.scale(1, 0.35)
            cr.arc_negative(0, 0, R + 35, math.pi * 0.15, math.pi * 0.85); cr.restore()
            cr.set_source_rgba(1, 0.45, 0.45, a0); cr.set_line_width(9); cr.stroke()
            ax, ay = vx - (R + 35) * math.cos(math.pi * 0.15) , vy + (R + 35) * 0.35 * math.sin(math.pi * 0.15)
            ax = vx + (R + 35) * math.cos(math.pi * 0.85); ay = vy + (R + 35) * 0.35 * math.sin(math.pi * 0.85)
            cr.move_to(ax - 22, ay - 6); cr.line_to(ax + 4, ay - 26); cr.line_to(ax + 10, ay + 8); cr.close_path()
            cr.fill()
    if math.sin(ang) < 0:
        venus()
        cr.arc(sx, sy, 130, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
    else:
        venus()
    # labels
    if 4.5 <= t < 15:
        lab = "1 spin = 243 days" if t < 10 else "1 orbit = 225 days"
        text_center(cr, lab, W / 2, 1400, 58, (1, 0.9, 0.6), ease((t % 5.5) / 0.4) if t < 10 else ease((t - 10) / 0.4))
    # captions
    for st, en, small, big, col in SCENES:
        if st <= t < en:
            p = ease((t - st) / 0.35)
            out = 1 - ease((t - (en - 0.25)) / 0.25) if en < DUR else 1
            a = p * out
            text_center(cr, small, W / 2, 300, 52, (0.85, 0.8, 1.0), a)
            size = 150 if "\n" not in big else 96
            sc = 0.85 + 0.15 * p
            cr.save(); cr.translate(W / 2, 420); cr.scale(sc, sc)
            text_center(cr, big, 0, size * 0.85, size, col, a); cr.restore()
    if t >= END_Q[0]:
        a = ease((t - END_Q[0]) / 0.4)
        cr.rectangle(80, 1560, W - 160, 120); cr.set_source_rgba(1, 1, 1, 0.92 * a); cr.fill()
        text_center(cr, END_Q[1], W / 2, 1640, 56, (0.1, 0.06, 0.25), a, shadow=False)
    cr.rectangle(0, 0, W * t / DUR, 10); cr.set_source_rgba(1, 0.75, 0.3, 0.9); cr.fill()


def main():
    if len(sys.argv) > 2:  # stills mode
        for ts in sys.argv[2:]:
            s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
            draw(float(ts), s)
            s.write_to_png(f"/home/claude/work/v_still_{ts}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                          "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    for f in range(int(DUR * FPS)):
        draw(f / FPS, s)
        s.flush()
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    sys.exit(p.wait())


main()
