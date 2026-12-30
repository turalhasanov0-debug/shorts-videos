"""House renderer v2: kinetic typography, constant motion, slide transitions,
seamless loop (first frame == last frame: empty animated background).

Use: import kinetic; define BEATS + an illustration function; call kinetic.render(...)
BEATS: list of dict(start, end, small, big, color) — words in *stars* are highlighted.
"""
import math, subprocess, random
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
FONT = "DejaVu Sans"


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp(x)
    return x ** 3


def ease_back(x, s=1.9):
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1


def text_w(cr, s, size):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    xb, yb, w, h, xa, ya = cr.text_extents(s)
    return xa


def word(cr, s, x, y, size, color, alpha, scale=1.0, shadow=True):
    """draw word with its left baseline at x,y, scaled around its centre"""
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    xb, yb, w, h, xa, ya = cr.text_extents(s)
    cx, cy = x + xa / 2, y - size * 0.35
    cr.save()
    cr.translate(cx, cy)
    cr.scale(scale, scale)
    cr.translate(-cx, -cy)
    if shadow:
        cr.set_source_rgba(0, 0, 0, 0.6 * alpha)
        cr.move_to(x + 4, y + 6)
        cr.show_text(s)
    cr.set_source_rgba(*color, alpha)
    cr.move_to(x, y)
    cr.show_text(s)
    cr.restore()


def centered(cr, s, cx, y, size, color, alpha, scale=1.0, shadow=True):
    word(cr, s, cx - text_w(cr, s, size) / 2, y, size, color, alpha, scale, shadow)


def draw_beat(cr, b, t, dur_total, highlight=(1.0, 0.82, 0.2)):
    st, en = b["start"], b["end"]
    if not (st - 0.01 <= t < en + 0.45):
        return
    # slide transition: in from right over 0.35s, out to left over 0.35s after end-0.35
    hook0 = HOOK_AT_START and st <= 0
    tin = 1.0 if hook0 else ease_out((t - st) / 0.35)
    tout = ease_in((t - (en - 0.35)) / 0.35)
    dx = (1 - tin) * 260 - tout * 320
    a = tin * (1 - tout)
    if a <= 0.001:
        return
    cr.save()
    cr.translate(dx, 0)
    # small label (letter-spaced feel via uppercase)
    centered(cr, b["small"], W / 2, 330, 50, (0.7, 0.9, 1.0), a)
    # underline bar grows
    bw = 140 if hook0 else 140 * ease_out((t - st - 0.15) / 0.4)
    cr.rectangle(W / 2 - bw / 2, 355, bw, 7)
    cr.set_source_rgba(*highlight, a)
    cr.fill()
    # big words, word by word
    size = b.get("size", 96)
    lines = b["big"].split("\n")
    k = 0
    y = 480 + size * 0.8
    for line in lines:
        words = line.split(" ")
        clean = [w.replace("*", "") for w in words]
        total = sum(text_w(cr, c, size) for c in clean) + text_w(cr, " ", size) * (len(words) - 1)
        x = W / 2 - total / 2
        span = False
        for raw, c in zip(words, clean):
            hl_word = span or raw.startswith("*")
            if raw.startswith("*"):
                span = True
            if raw.rstrip(",.!?:;").endswith("*") or raw.endswith("*"):
                span = False
            wt = st + 0.25 + k * 0.13
            p = 10.0 if hook0 else (t - wt) / 0.32
            if p > 0:
                sc = ease_back(p) * (1 + 0.04 * math.sin(t * 5 + k))  # keeps breathing
                hl = hl_word
                col = highlight if hl else b.get("color", (1, 1, 1))
                if hl:  # highlight pill behind key word
                    pw = text_w(cr, c, size)
                    cr.save()
                    cr.rectangle(x - 12, y - size * 0.82, (pw + 24) * ease_out(p), size * 1.02)
                    cr.set_source_rgba(1, 0.82, 0.2, 0.18 * a)
                    cr.fill()
                    cr.restore()
                word(cr, c, x, y, size, col, a * clamp(p * 2), sc)
            x += text_w(cr, c + " ", size)
            k += 1
        y += size * 1.15
    cr.restore()


def render(out, dur, background, illustration, beats, end_q=None, music=None):
    """background(cr,t,dur) always drawn; illustration(cr,t,vis) drawn with
    vis in [0,1] (0 at very start/end → seamless loop)."""
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for f in range(n):
        frame(s, f / FPS, dur, background, illustration, beats, end_q)
        s.flush()
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    return p.wait()


HOOK_AT_START = False  # True: frame 0 already shows beat 0 + illustration (no build-up intro)


def visibility(t, dur):
    if HOOK_AT_START:
        return 1.0
    return ease_out(t / 0.8) * (1 - ease_in((t - (dur - 1.6)) / 0.9))


FAST = True  # fast-montage effects: punch-in zoom, shake, white flash on every beat change


def _last_start(t, beats):
    st = [b["start"] for b in beats if b["start"] <= t]
    return max(st) if st else None


def frame(s, t, dur, background, illustration, beats, end_q):
    cr = cairo.Context(s)
    background(cr, t, dur)
    vis = visibility(t, dur)
    bs = _last_start(t, beats) if FAST else None
    cr.save()
    if bs is not None and bs > 0:
        dt = t - bs
        z = 1 + 0.09 * (1 - ease_out(dt / 0.45))
        sh = 12 * (1 - ease_out((dt - 0.3) / 0.35)) if 0.3 <= dt < 0.65 else 0
        cr.translate(W / 2 + sh * math.sin(t * 90), H / 2 + sh * math.cos(t * 77))
        cr.scale(z, z)
        cr.translate(-W / 2, -H / 2)
    illustration(cr, t, vis)
    for b in beats:
        draw_beat(cr, b, t, dur)
    cr.restore()
    if bs is not None and bs > 0 and t - bs < 0.16:
        cr.rectangle(0, 0, W, H)
        cr.set_source_rgba(1, 1, 1, 0.4 * (1 - (t - bs) / 0.16))
        cr.fill()
    if end_q and t >= end_q[0]:
        a = ease_out((t - end_q[0]) / 0.4) * (1 - ease_in((t - (dur - 1.6)) / 0.6))
        sc = ease_back((t - end_q[0]) / 0.45) * (1 - 0.6 * ease_in((t - (dur - 1.6)) / 0.6))
        if a > 0.001:
            cr.save()
            cr.translate(W / 2, 1640)
            cr.scale(sc, sc)
            cr.translate(-W / 2, -1640)
            r = 30
            x0, y0, x1, y1 = 70, 1570, W - 70, 1710
            cr.new_path()
            cr.arc(x1 - r, y0 + r, r, -math.pi / 2, 0); cr.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
            cr.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); cr.arc(x0 + r, y0 + r, r, math.pi, 3 * math.pi / 2)
            cr.close_path()
            cr.set_source_rgba(1, 1, 1, 0.95 * a)
            cr.fill()
            centered(cr, end_q[1], W / 2, 1662, 54, (0.05, 0.1, 0.25), a, shadow=False)
            cr.restore()
    # progress bar (also returns to 0 → loop friendly)
    cr.rectangle(0, 0, W * t / dur, 10)
    cr.set_source_rgba(1, 0.82, 0.2, 0.9 * vis)
    cr.fill()


def stills(path_prefix, times, dur, background, illustration, beats, end_q=None):
    for tt in times:
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        frame(s, tt, dur, background, illustration, beats, end_q)
        s.write_to_png(f"{path_prefix}{tt}.png")
