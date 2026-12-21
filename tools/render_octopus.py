import math, subprocess, sys, random
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 32.0
OUT = sys.argv[1]

# caption timeline: (start, end, small, big, big_color)
SCENES = [
    (0.0, 4.5, "DID YOU KNOW?", "An octopus has\n3 HEARTS", (1.0, 0.85, 0.3)),
    (4.5, 10.0, "HEARTS 1 + 2", "pump blood\nthrough its gills", (1.0, 1.0, 1.0)),
    (10.0, 15.0, "HEART 3", "pumps it to the\nwhole body", (1.0, 1.0, 1.0)),
    (15.0, 21.0, "AND ITS BLOOD IS", "BLUE", (0.35, 0.75, 1.0)),
    (21.0, 27.0, "COPPER, NOT IRON,", "carries its\noxygen", (1.0, 1.0, 1.0)),
    (27.0, 32.0, "WHEN IT SWIMS...", "its main heart\nSTOPS beating", (1.0, 0.45, 0.45)),
]
END_Q = (28.6, "Which animal next? \u2193")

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
    # blood-blue tint after 15s
    blue = ease((t - 15.0) / 1.5)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.12 + 0.05 * blue, 0.25 + 0.12 * blue)
    g.add_color_stop_rgb(1, 0.0, 0.03, 0.09 + 0.06 * blue)
    cr.set_source(g)
    cr.paint()

    # light rays
    for i in range(4):
        cr.save()
        cr.translate(200 + i * 240, -100)
        cr.rotate(0.25 + 0.04 * math.sin(t * 0.5 + i))
        cr.rectangle(-40, 0, 80, 1500)
        lg = cairo.LinearGradient(0, 0, 0, 1500)
        lg.add_color_stop_rgba(0, 1, 1, 1, 0.06)
        lg.add_color_stop_rgba(1, 1, 1, 1, 0.0)
        cr.set_source(lg)
        cr.fill()
        cr.restore()

    # bubbles
    for bx, by, r, sp in BUBBLES:
        y = (by - t * sp) % (H + 100) - 50
        x = bx + 10 * math.sin(t * 1.3 + by)
        cr.arc(x, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(0.8, 0.95, 1.0, 0.18)
        cr.set_line_width(2.5)
        cr.stroke()

    # octopus
    swim = t >= 27.0
    cx = 540
    cy = 1010 + 18 * math.sin(t * 1.6) - (ease((t - 27.0) / 1.0) * 60 if swim else 0)
    body = (0.93, 0.42, 0.38)
    dark = (0.75, 0.28, 0.27)
    # arms
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(8):
        a = math.pi * (0.1 + 0.8 * i / 7)
        ph = t * 2.2 + i * 0.8
        sx, sy = cx + 150 * math.cos(a), cy + 120
        pts = []
        for k in range(12):
            u = k / 11
            r = 60 + 330 * u
            ang = a + 0.35 * math.sin(ph - u * 3) * u
            pts.append((cx + r * math.cos(ang) * 1.05, cy + 120 + r * math.sin(ang) * 0.95 + (200 * u if swim else 0)))
        for k in range(11):
            w = 52 * (1 - k / 11) + 8
            cr.set_line_width(w)
            cr.set_source_rgb(*(dark if i % 2 else body))
            cr.move_to(*pts[k])
            cr.line_to(*pts[k + 1])
            cr.stroke()
    # head
    cr.save()
    cr.translate(cx, cy - 60)
    cr.scale(1.0, 1.18)
    cr.arc(0, 0, 210, 0, 2 * math.pi)
    cr.restore()
    rg = cairo.RadialGradient(cx - 70, cy - 170, 30, cx, cy - 60, 260)
    rg.add_color_stop_rgb(0, 1.0, 0.62, 0.55)
    rg.add_color_stop_rgb(1, *body)
    cr.set_source(rg)
    cr.fill()
    # eyes
    blink = 1.0 if (t % 3.7) > 0.15 else 0.15
    for ex in (-75, 75):
        cr.save()
        cr.translate(cx + ex, cy + 40)
        cr.scale(1, blink)
        cr.arc(0, 0, 38, 0, 2 * math.pi)
        cr.set_source_rgb(1, 1, 1)
        cr.fill()
        cr.arc(6, 4, 19, 0, 2 * math.pi)
        cr.set_source_rgb(0.08, 0.08, 0.12)
        cr.fill()
        cr.restore()

    # hearts on the head
    heart_col = (0.35, 0.75, 1.0) if t >= 15.0 else (1.0, 0.25, 0.35)
    show = ease(t / 0.8)
    hearts = [(-100, -150, "g"), (100, -150, "g"), (0, -50, "s")]
    for hx, hy, kind in hearts:
        beat = 1 + 0.12 * max(0, math.sin(t * 7.5)) ** 4
        stopped = (kind == "s" and t >= 28.0)
        focus = (kind == "g" and 4.5 <= t < 10) or (kind == "s" and 10 <= t < 15)
        s = 62 * show * (1.0 if stopped else beat) * (1.25 if focus else 1.0)
        heart_path(cr, cx + hx, cy + hy, s)
        if stopped:
            cr.set_source_rgba(0.55, 0.55, 0.6, 1)
        else:
            cr.set_source_rgba(*heart_col, 1)
        cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.9)
        cr.set_line_width(5)
        cr.stroke()

    # captions
    for st, en, small, big, col in SCENES:
        if st <= t < en:
            p = ease((t - st) / 0.35)
            out = 1 - ease((t - (en - 0.25)) / 0.25) if en < DUR else 1
            a = p * out
            text_center(cr, small, W / 2, 300, 52, (0.75, 0.9, 1.0), a)
            size = 150 if big == "BLUE" else 96
            sc = 0.85 + 0.15 * p
            cr.save()
            cr.translate(W / 2, 420)
            cr.scale(sc, sc)
            text_center(cr, big, 0, size * 0.85, size, col, a)
            cr.restore()

    # ending question
    if t >= END_Q[0]:
        a = ease((t - END_Q[0]) / 0.4)
        cr.rectangle(80, 1560, W - 160, 120)
        cr.set_source_rgba(1, 1, 1, 0.92 * a)
        cr.fill()
        text_center(cr, END_Q[1], W / 2, 1640, 56, (0.05, 0.12, 0.25), a, shadow=False)

    # progress bar
    cr.rectangle(0, 0, W * t / DUR, 10)
    cr.set_source_rgba(1, 0.85, 0.3, 0.9)
    cr.fill()


def main():
    if len(sys.argv) > 2:  # stills mode
        for ts in sys.argv[2:]:
            s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
            draw(float(ts), s)
            s.write_to_png(f"/home/claude/work/still_{ts}.png")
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
