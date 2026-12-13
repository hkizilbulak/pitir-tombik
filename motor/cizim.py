"""Ortak çizim yardımcıları (cairo)."""
import math
import cairocffi as cairo

W, H = 1080, 1920
TAU = math.tau


def hx(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def karistir(c1, c2, k):
    return tuple(c1[i] * (1 - k) + c2[i] * k for i in range(4))


def renk(ctx, c):
    ctx.set_source_rgba(*c)


def elips(ctx, x, y, rx, ry, aci=0.0):
    ctx.save()
    ctx.translate(x, y)
    if aci:
        ctx.rotate(aci)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def doldur(ctx, dolgu, kontur=None, kal=5.0):
    renk(ctx, dolgu)
    if kontur is not None:
        ctx.fill_preserve()
        ctx.set_line_width(kal)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        renk(ctx, kontur)
        ctx.stroke()
    else:
        ctx.fill()


def cizgi(ctx, noktalar, c, kal=5.0, kapak=cairo.LINE_CAP_ROUND):
    ctx.move_to(*noktalar[0])
    for p in noktalar[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(kal)
    ctx.set_line_cap(kapak)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    renk(ctx, c)
    ctx.stroke()


def kapsul(ctx, x1, y1, x2, y2, r, dolgu, kontur=None, kal=5.0):
    """Yuvarlak uçlu kalın çizgi; önce kontur, sonra dolgu."""
    if kontur is not None:
        cizgi(ctx, [(x1, y1), (x2, y2)], kontur, 2 * r + 2 * kal)
    cizgi(ctx, [(x1, y1), (x2, y2)], dolgu, 2 * r)


def yuvarlak_dikdortgen(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def dikey_gradyan(ctx, x, y, w, h, duraklar):
    g = cairo.LinearGradient(0, y, 0, y + h)
    for k, c in duraklar:
        g.add_color_stop_rgba(k, *c)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def yolu_gradyanla_doldur(ctx, y, h, duraklar, koru=False):
    """Mevcut yolu dikey gradyanla doldurur."""
    g = cairo.LinearGradient(0, y, 0, y + h)
    for k, c in duraklar:
        g.add_color_stop_rgba(k, *c)
    ctx.set_source(g)
    if koru:
        ctx.fill_preserve()
    else:
        ctx.fill()


def radyal_parilti(ctx, x, y, r, c, ic_alfa=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], ic_alfa)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source(g)
    ctx.fill()


def kalp(ctx, x, y, s):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(0, 0.35)
    ctx.curve_to(-0.1, 0.25, -0.5, 0.05, -0.5, -0.2)
    ctx.curve_to(-0.5, -0.45, -0.15, -0.55, 0, -0.3)
    ctx.curve_to(0.15, -0.55, 0.5, -0.45, 0.5, -0.2)
    ctx.curve_to(0.5, 0.05, 0.1, 0.25, 0, 0.35)
    ctx.close_path()
    ctx.restore()


def yildiz(ctx, x, y, r, kollar=5, ic=0.45, aci=-math.pi / 2):
    ctx.new_sub_path()
    for i in range(kollar * 2):
        rr = r if i % 2 == 0 else r * ic
        a = aci + i * math.pi / kollar
        px, py = x + rr * math.cos(a), y + rr * math.sin(a)
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()


def bulut(ctx, x, y, s, c=None, alfa=1.0):
    c = c or hx('#FFFFFF', alfa)
    for dx, dy, r in [(-60, 10, 45), (-15, -15, 60), (45, -5, 50), (85, 15, 38), (15, 20, 50)]:
        ctx.new_sub_path()
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, TAU)
    renk(ctx, c)
    ctx.fill()


def _font(ctx, font):
    kalin = font.endswith(' Bold')
    ad = font[:-5] if kalin else font
    ctx.select_font_face(ad, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if kalin else cairo.FONT_WEIGHT_NORMAL)


def yazi(ctx, metin, x, y, boyut, dolgu, kontur=None, kal=10, font='DejaVu Sans Bold', hiza='orta'):
    _font(ctx, font)
    ctx.set_font_size(boyut)
    xb, yb, gen, yuk, xa, ya = ctx.text_extents(metin)
    if hiza == 'orta':
        px = x - (gen / 2 + xb)
    else:
        px = x
    ctx.move_to(px, y)
    ctx.text_path(metin)
    if kontur is not None:
        ctx.set_line_width(kal)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        renk(ctx, kontur)
        ctx.stroke_preserve()
    renk(ctx, dolgu)
    ctx.fill()
    return gen


def yazi_genislik(ctx, metin, boyut, font='DejaVu Sans Bold'):
    _font(ctx, font)
    ctx.set_font_size(boyut)
    return ctx.text_extents(metin)[4]


# --- yumuşatma (easing) ---
def kenet(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def ease_io(k):
    k = kenet(k)
    return k * k * (3 - 2 * k)


def ease_out(k):
    k = kenet(k)
    return 1 - (1 - k) ** 3


def ease_in(k):
    k = kenet(k)
    return k ** 3


def geri_sek(k):
    """Sonunda hafif taşma (back-out)."""
    k = kenet(k)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (k - 1) ** 3 + c1 * (k - 1) ** 2


def lerp(a, b, k):
    return a + (b - a) * k
