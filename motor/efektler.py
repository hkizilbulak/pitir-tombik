"""Efektler (kalpler, yıldızlar, konfeti...) ve hava durumu. Hepsi zamanın saf fonksiyonu."""
import math
import random
import cairocffi as cairo
from .cizim import (W, H, hx, elips, doldur, cizgi, kalp, yildiz, renk, radyal_parilti, yazi,
                    yuvarlak_dikdortgen, ease_out, kenet, TAU)

K = hx('#3B2314')
VARSAYILAN = {'kalpler': 2.0, 'yildizlar': 1.4, 'konfeti': 2.6, 'toz': 0.8, 'unlem': 1.0,
              'soru': 1.2, 'ampul': 1.2, 'ter': 1.0, 'zzz': 2.0, 'notalar': 2.0, 'parilti': 1.2,
              'ruzgar': 0.7, 'duman': 1.6}
KONFETI_RENK = ['#E63946', '#FFD23F', '#3A86FF', '#52B788', '#FF8FAB', '#9B5DE5', '#FF9F1C']


def _capa(e, t, sahne):
    if 'kim' in e and e['kim'] in sahne.oyuncular:
        o = sahne.oyuncular[e['kim']]
        nokta = e.get('nokta', 'bas')
        if nokta == 'bas' and o.karakter:
            x, y = o.bas_konum(t)
        elif nokta == 'ayak' or not o.karakter:
            x, y = o.konum(t)
            if not o.karakter and nokta == 'bas':
                y -= 120 * o._olcek(t)
        else:
            x, y = o.bag_noktasi(nokta, t)
        s = o._olcek(t) if o.karakter else 1.0
        if o.tur == 'pitir':
            s *= 0.55
        return x + e.get('dx', 0), y + e.get('dy', 0), s, o.yon(t)
    return float(e.get('x', 540)), float(e.get('y', 900)), 1.0, 1


def ciz(ctx, e, t, sahne):
    sure = float(e.get('sure', VARSAYILAN.get(e['tur'], 1.0)))
    dt = t - e['t']
    if dt < 0 or dt > sure:
        return
    k = dt / sure
    x, y, s, yon = _capa(e, t, sahne)
    f = globals().get('_' + e['tur'])
    if f is None:
        raise ValueError(f"Bilinmeyen efekt: {e['tur']}")
    rr = random.Random(e.get('tohum', 1))
    ctx.save()
    f(ctx, x, y, s, yon, dt, k, rr, e)
    ctx.restore()


def _kalpler(ctx, x, y, s, yon, dt, k, rr, e):
    for i in range(6):
        gec = i * 0.18
        d = dt - gec
        if d < 0:
            continue
        kk = d / 1.4
        if kk > 1:
            continue
        px = x + (rr.uniform(-110, 110) + math.sin(d * 5 + i) * 18) * s
        py = y - 60 * s - kk * 260 * s
        bs = (40 + rr.uniform(0, 25)) * s * (0.6 + 0.4 * ease_out(kk * 3))
        kalp(ctx, px, py, bs)
        doldur(ctx, hx('#FF4D6D', 1 - kk ** 2), hx('#8B1E3F', 1 - kk ** 2), 3)


def _yildizlar(ctx, x, y, s, yon, dt, k, rr, e):
    a = 1 - kenet((k - 0.8) / 0.2)
    for i in range(3):
        ang = dt * 7 + i * TAU / 3
        px = x + math.cos(ang) * 95 * s
        py = y - 120 * s + math.sin(ang) * 26 * s
        yildiz(ctx, px, py, 24 * s)
        doldur(ctx, hx('#FFD23F', a), hx('#B8860B', a), 3)


def _konfeti(ctx, x, y, s, yon, dt, k, rr, e):
    tum = e.get('tum_ekran', 'kim' not in e and 'x' not in e)
    a = 1 - kenet((k - 0.75) / 0.25)
    for i in range(70 if tum else 40):
        if tum:
            px0, py0 = rr.uniform(0, W), rr.uniform(-300, 0)
            vx, vy = rr.uniform(-40, 40), rr.uniform(250, 520)
        else:
            px0, py0 = x, y
            ang = rr.uniform(-math.pi * 0.95, -math.pi * 0.05)
            v = rr.uniform(400, 900)
            vx, vy = math.cos(ang) * v, math.sin(ang) * v
        g = 900 if not tum else 120
        px = px0 + vx * dt + math.sin(dt * 6 + i) * 25
        py = py0 + vy * dt + 0.5 * g * dt * dt
        if not tum:
            px = px0 + vx * dt * 0.9 ** (dt * 4)
        rot = dt * rr.uniform(4, 12) + i
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(rot)
        ctx.scale(1, abs(math.cos(dt * 9 + i)) + 0.15)
        ctx.rectangle(-9, -5, 18, 10)
        renk(ctx, hx(rr.choice(KONFETI_RENK), a))
        ctx.fill()
        ctx.restore()


def _toz(ctx, x, y, s, yon, dt, k, rr, e):
    zy = e.get('zemin_y')
    for i in range(7):
        ang = math.pi + i * math.pi / 6
        d = ease_out(k) * 120 * s
        px = x + math.cos(ang) * d * 1.4
        py = (y + 20 * s) + math.sin(ang) * d * 0.4
        r = (26 + i % 3 * 8) * s * (0.6 + k)
        ctx.arc(px, py, r, 0, TAU)
        renk(ctx, hx(e.get('renk', '#D9C6A5'), 0.8 * (1 - k)))
        ctx.fill()


def _balon_isaret(ctx, x, y, s, k, metin, c):
    sc = max(0.02, min(1.0, ease_out(k * 4) * 1.15) * s)
    a = 1 - kenet((k - 0.8) / 0.2)
    ctx.save()
    ctx.translate(x + 70 * s, y - 170 * s)
    ctx.scale(sc, sc)
    ctx.arc(0, 0, 52, 0, TAU)
    doldur(ctx, hx('#FFFFFF', a), hx('#3B2314', a), 5)
    yazi(ctx, metin, 0, 26, 80, hx(c, a))
    ctx.restore()


def _unlem(ctx, x, y, s, yon, dt, k, rr, e):
    _balon_isaret(ctx, x, y, s, k, '!', '#E63946')


def _soru(ctx, x, y, s, yon, dt, k, rr, e):
    _balon_isaret(ctx, x, y, s, k, '?', '#3A86FF')


def _ampul(ctx, x, y, s, yon, dt, k, rr, e):
    sc = max(0.02, min(1.0, ease_out(k * 4) * 1.1) * s)
    a = 1 - kenet((k - 0.8) / 0.2)
    ctx.save()
    ctx.translate(x, y - 200 * s)
    ctx.scale(sc, sc)
    radyal_parilti(ctx, 0, 0, 110, hx('#FFE066'), 0.6 * a)
    for i in range(8):
        ang = i * TAU / 8 + dt
        cizgi(ctx, [(math.cos(ang) * 62, math.sin(ang) * 62), (math.cos(ang) * 82, math.sin(ang) * 82)],
              hx('#FFB703', a), 6)
    ctx.arc(0, -6, 40, 0, TAU)
    doldur(ctx, hx('#FFE066', a), hx('#3B2314', a), 4)
    yuvarlak_dikdortgen(ctx, -18, 28, 36, 24, 6)
    doldur(ctx, hx('#ADB5BD', a), hx('#3B2314', a), 4)
    ctx.restore()


def _ter(ctx, x, y, s, yon, dt, k, rr, e):
    px = x - yon * 85 * s
    py = y - 50 * s + ease_out(k) * 50 * s
    a = 1 - kenet((k - 0.7) / 0.3)
    ctx.move_to(px, py - 30 * s)
    ctx.curve_to(px + 18 * s, py, px + 16 * s, py + 20 * s, px, py + 20 * s)
    ctx.curve_to(px - 16 * s, py + 20 * s, px - 18 * s, py, px, py - 30 * s)
    doldur(ctx, hx('#90E0EF', a), hx('#0077B6', a), 3)


def _zzz(ctx, x, y, s, yon, dt, k, rr, e):
    for i in range(3):
        d = (dt * 0.8 + i / 3) % 1.0
        px = x + yon * (60 + d * 80) * s + math.sin(d * 6) * 10
        py = y - (120 + d * 160) * s
        yazi(ctx, 'Z', px, py, (34 + d * 30) * s, hx('#FFFFFF', 1 - d), hx('#3A506B', 1 - d), 6)


def _notalar(ctx, x, y, s, yon, dt, k, rr, e):
    for i in range(4):
        d = (dt * 0.7 + i / 4) % 1.0
        px = x + (rr.uniform(-80, 80) + math.sin(d * 7 + i) * 20) * s
        py = y - (100 + d * 220) * s
        a = 1 - d
        elips(ctx, px, py, 14 * s, 10 * s, -0.4)
        renk(ctx, hx('#3B2314', a))
        ctx.fill()
        cizgi(ctx, [(px + 12 * s, py), (px + 12 * s, py - 46 * s), (px + 28 * s, py - 38 * s)], hx('#3B2314', a), 4)


def _parilti(ctx, x, y, s, yon, dt, k, rr, e):
    for i in range(7):
        px = x + rr.uniform(-130, 130) * s
        py = y + rr.uniform(-140, 60) * s
        f = math.sin(kenet(k * 1.2 - i * 0.05) * math.pi)
        yildiz(ctx, px, py, 26 * s * f, 4, 0.3)
        renk(ctx, hx('#FFF3B0', f))
        ctx.fill()


def _ruzgar(ctx, x, y, s, yon, dt, k, rr, e):
    for i in range(3):
        px = x + yon * (70 + k * 160) * s
        py = y + (-20 + i * 22) * s
        a = 1 - k
        cizgi(ctx, [(px, py), (px + yon * 60 * s, py - 4 * s)], hx('#FFFFFF', a * 0.9), 6)


def _duman(ctx, x, y, s, yon, dt, k, rr, e):
    for i in range(4):
        d = kenet(k * 1.3 - i * 0.12)
        elips(ctx, x + math.sin(d * 6 + i) * 20, y - d * 200, 14 + d * 30, 12 + d * 24)
        renk(ctx, hx('#CED4DA', 0.6 * (1 - d)))
        ctx.fill()


# ------------------------------------------------------------ hava
def hava(ctx, tur, t, tohum=1):
    if not tur:
        return
    rr = random.Random(tohum)
    if tur == 'yagmur':
        ctx.rectangle(0, 0, W, H)
        renk(ctx, hx('#2B3A55', 0.18))
        ctx.fill()
        for _ in range(140):
            x0, y0 = rr.uniform(0, W + 300), rr.uniform(0, H)
            v = rr.uniform(1500, 2100)
            y = (y0 + t * v) % (H + 100) - 50
            x = (x0 - (y / H) * 260) % (W + 100) - 50
            cizgi(ctx, [(x, y), (x - 10, y + 46)], hx('#D7ECFF', 0.7), 3)
    elif tur == 'kar':
        for _ in range(110):
            x0, y0 = rr.uniform(0, W), rr.uniform(0, H)
            v = rr.uniform(80, 180)
            r = rr.uniform(4, 10)
            y = (y0 + t * v) % (H + 40) - 20
            x = x0 + math.sin(t * rr.uniform(0.8, 1.6) + x0) * 30
            ctx.arc(x, y, r, 0, TAU)
            renk(ctx, hx('#FFFFFF', 0.9))
            ctx.fill()
    elif tur == 'yapraklar':
        for _ in range(16):
            x0, y0 = rr.uniform(0, W), rr.uniform(0, H)
            v = rr.uniform(90, 160)
            y = (y0 + t * v) % (H + 80) - 40
            x = (x0 + t * 60 + math.sin(t * 1.5 + x0) * 60) % (W + 80) - 40
            elips(ctx, x, y, 18, 9, t * 2 + x0)
            renk(ctx, hx(rr.choice(['#F4A259', '#E76F51', '#FFD23F'])))
            ctx.fill()
    elif tur == 'ates_bocegi':
        for i in range(14):
            x = rr.uniform(60, W - 60) + math.sin(t * 0.8 + i) * 50
            y = rr.uniform(900, 1700) + math.cos(t * 1.1 + i * 2) * 40
            a = 0.5 + 0.5 * math.sin(t * 4 + i)
            radyal_parilti(ctx, x, y, 28, hx('#FFF275'), 0.85 * a)
    elif tur == 'baloncuk':
        for _ in range(18):
            x0, y0 = rr.uniform(0, W), rr.uniform(0, H)
            v = rr.uniform(60, 140)
            y = H - ((H - y0 + t * v) % (H + 80))
            x = x0 + math.sin(t * 1.4 + x0) * 25
            r = rr.uniform(14, 30)
            ctx.arc(x, y, r, 0, TAU)
            ctx.set_line_width(3)
            renk(ctx, hx('#FFFFFF', 0.8))
            ctx.stroke()
    else:
        raise ValueError(f'Bilinmeyen hava: {tur}')


def iris(ctx, cx, cy, r):
    """Siyah ekran, (cx,cy) merkezli r yarıçaplı delik."""
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(-50, -50, W + 100, H + 100)
    if r > 0.5:
        ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_source_rgb(0.06, 0.04, 0.03)
    ctx.fill()
    ctx.restore()


def hiz_cizgileri(ctx, x, y, yon, t, s=1.0):
    for i in range(4):
        yy = y - (60 + i * 70) * s
        off = (t * 900 + i * 60) % 120
        x0 = x - yon * (150 + off) * s
        cizgi(ctx, [(x0, yy), (x0 - yon * 90 * s, yy)], hx('#FFFFFF', 0.8), 6)
