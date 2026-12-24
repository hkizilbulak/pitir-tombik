"""Eşya kütüphanesi. Her eşya alt-orta noktası (0,0) olacak şekilde çizilir.

Senaryoda:  esyalar: [{id: pasta1, tur: pasta, x: 540, y: 1500, olcek: 1, mum: true}]
"""
import math
from .cizim import (hx, elips, doldur, cizgi, kapsul, yuvarlak_dikdortgen, renk,
                    radyal_parilti, kalp, yildiz, TAU)

K = hx('#3B2314')   # kontur
RENKLER = {
    'kirmizi': '#E63946', 'mavi': '#3A86FF', 'sari': '#FFD23F', 'yesil': '#52B788',
    'mor': '#9B5DE5', 'pembe': '#FF8FAB', 'turuncu': '#FF9F1C', 'beyaz': '#FFFFFF',
}


def _r(d, varsayilan):
    v = d.get('renk', varsayilan)
    return hx(RENKLER.get(v, v))


def pasta(ctx, d):
    t = d.get('t', 0)
    yuvarlak_dikdortgen(ctx, -110, -40, 220, 40, 14)
    doldur(ctx, hx('#E9ECEF'), K, 4)                      # tabak
    yuvarlak_dikdortgen(ctx, -90, -130, 180, 95, 18)
    doldur(ctx, hx('#C98B5A'), K, 5)                      # alt kat
    yuvarlak_dikdortgen(ctx, -66, -205, 132, 80, 16)
    doldur(ctx, hx('#C98B5A'), K, 5)                      # üst kat
    # krema damlaları
    for (x0, x1, y) in ((-92, 92, -130), (-68, 68, -205)):
        ctx.move_to(x0, y + 12)
        n = 6
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            ctx.line_to(x, y + 22 + (10 if i % 2 else 0))
        ctx.line_to(x1, y + 6)
        ctx.curve_to(x1, y - 6, x1 - 10, y - 10, x1 - 16, y - 10)
        ctx.line_to(x0 + 16, y - 10)
        ctx.curve_to(x0 + 10, y - 10, x0, y - 6, x0, y + 12)
        ctx.close_path()
        doldur(ctx, hx('#FFC2D4'), K, 4)
    for cx in (-50, 0, 50):
        ctx.arc(cx, -140, 11, 0, TAU)
        doldur(ctx, hx('#E63946'), K, 3)
    mum = d.get('mum', False)
    if mum:
        yuvarlak_dikdortgen(ctx, -8, -265, 16, 62, 5)
        doldur(ctx, hx('#7BDFF2'), K, 3.5)
        for yy in (-250, -232, -214):
            cizgi(ctx, [(-8, yy), (8, yy - 8)], hx('#FFFFFF'), 4)
        if mum == 'sonuk':
            for i in range(3):
                a = t * 1.5 + i
                elips(ctx, math.sin(a * 2) * 8, -285 - i * 22 - (t * 30) % 22, 8 + i * 3, 6 + i * 2)
                renk(ctx, hx('#BBBBBB', 0.5 - i * 0.12))
                ctx.fill()
        else:
            f = 1 + 0.12 * math.sin(t * 18) + 0.06 * math.sin(t * 31)
            radyal_parilti(ctx, 0, -290, 60, hx('#FFD166'), 0.45)
            ctx.save()
            ctx.translate(0, -268)
            ctx.scale(1, f)
            ctx.move_to(0, 0)
            ctx.curve_to(-14, -8, -10, -28, 0, -42)
            ctx.curve_to(10, -28, 14, -8, 0, 0)
            ctx.close_path()
            doldur(ctx, hx('#FFB703'), hx('#E85D04'), 3)
            ctx.restore()


def bal_kavanozu(ctx, d):
    yuvarlak_dikdortgen(ctx, -62, -150, 124, 150, 22)
    doldur(ctx, hx('#E8F1EE', 0.95), K, 5)
    ctx.save()
    yuvarlak_dikdortgen(ctx, -62, -150, 124, 150, 22)
    ctx.clip()
    seviye = -150 + 150 * (1 - d.get('dolu', 0.72))
    import cairocffi as cairo
    g = cairo.LinearGradient(0, seviye, 0, 0)
    g.add_color_stop_rgba(0, *hx('#FFC93C'))
    g.add_color_stop_rgba(1, *hx('#E8901A'))
    ctx.rectangle(-70, seviye, 140, 160)
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(-46, -142, 12, 120)
    renk(ctx, hx('#FFFFFF', 0.45))
    ctx.fill()
    ctx.restore()
    yuvarlak_dikdortgen(ctx, -62, -150, 124, 150, 22)
    ctx.set_line_width(5)
    renk(ctx, K)
    ctx.stroke()
    yuvarlak_dikdortgen(ctx, -50, -90, 100, 46, 8)
    doldur(ctx, hx('#FFF6E0'), hx('#C77F1A'), 4)
    from .cizim import yazi
    yazi(ctx, 'BAL', 0, -52, 36, hx('#B5651D'))
    yuvarlak_dikdortgen(ctx, -68, -184, 136, 38, 10)
    doldur(ctx, hx('#9C6644'), K, 5)
    for x in range(-50, 60, 22):
        cizgi(ctx, [(x, -178), (x, -152)], hx('#7A4A2A'), 3)


def sofra(ctx, d):
    """Örtülü masa; genişlik ~640. Üstüne başka eşyalar y-300'e konabilir."""
    w = d.get('genislik', 640)
    for lx in (-w / 2 + 50, w / 2 - 70):
        yuvarlak_dikdortgen(ctx, lx, -230, 22, 230, 6)
        doldur(ctx, hx('#8D5524'), K, 4)
    # örtü
    ctx.move_to(-w / 2, -300)
    ctx.line_to(w / 2, -300)
    ctx.line_to(w / 2 + 20, -170)
    ctx.line_to(-w / 2 - 20, -170)
    ctx.close_path()
    doldur(ctx, hx('#FFFFFF'), K, 5)
    ctx.save()
    ctx.move_to(-w / 2, -300)
    ctx.line_to(w / 2, -300)
    ctx.line_to(w / 2 + 20, -170)
    ctx.line_to(-w / 2 - 20, -170)
    ctx.close_path()
    ctx.clip()
    kare = 44
    for i in range(-10, 12):
        for j in range(4):
            if (i + j) % 2 == 0:
                ctx.rectangle(i * kare, -300 + j * kare, kare, kare)
    renk(ctx, hx('#E63946', 0.85))
    ctx.fill()
    ctx.restore()
    ctx.move_to(-w / 2, -300)
    ctx.line_to(w / 2, -300)
    ctx.line_to(w / 2 + 20, -170)
    ctx.line_to(-w / 2 - 20, -170)
    ctx.close_path()
    ctx.set_line_width(5)
    renk(ctx, K)
    ctx.stroke()


def yaprak(ctx, d):
    ctx.move_to(0, 0)
    ctx.line_to(0, -160)
    ctx.set_line_width(8)
    renk(ctx, hx('#2D6A4F'))
    ctx.stroke()
    ctx.move_to(-170, -150)
    ctx.curve_to(-140, -300, 140, -300, 170, -150)
    ctx.curve_to(80, -175, -80, -175, -170, -150)
    ctx.close_path()
    doldur(ctx, hx('#52B788'), hx('#1B4332'), 5)
    cizgi(ctx, [(0, -160), (0, -255)], hx('#2D6A4F'), 5)
    for s in (-1, 1):
        for k in (0.35, 0.7):
            cizgi(ctx, [(0, -170 - 60 * k), (s * 140 * k, -160 - 40 * k)], hx('#2D6A4F'), 3)


def atki(ctx, d):
    t = d.get('t', 0)
    n = 10
    ust, alt = [], []
    for i in range(n + 1):
        k = i / n
        x = -130 + 260 * k
        y = -20 + math.sin(t * 7 + k * 5) * 18
        ust.append((x, y - 14))
        alt.append((x, y + 14))
    ctx.move_to(*ust[0])
    for p in ust[1:]:
        ctx.line_to(*p)
    for p in reversed(alt):
        ctx.line_to(*p)
    ctx.close_path()
    doldur(ctx, hx('#D62828'), K, 5)
    for i in (2, 5, 8):
        cizgi(ctx, [ust[i], alt[i]], hx('#FFF3E0'), 8, 0)


def ucurtma(ctx, d):
    t = d.get('t', 0)
    ctx.save()
    ctx.rotate(math.sin(t * 2.2) * 0.12)
    ctx.move_to(0, -200)
    ctx.line_to(80, -110)
    ctx.line_to(0, 20)
    ctx.line_to(-80, -110)
    ctx.close_path()
    doldur(ctx, _r(d, 'sari'), K, 5)
    ctx.move_to(0, -200)
    ctx.line_to(80, -110)
    ctx.line_to(0, -110)
    ctx.close_path()
    renk(ctx, hx('#E63946'))
    ctx.fill()
    ctx.move_to(0, -110)
    ctx.line_to(-80, -110)
    ctx.line_to(0, 20)
    ctx.close_path()
    renk(ctx, hx('#3A86FF'))
    ctx.fill()
    cizgi(ctx, [(0, -200), (0, 20)], K, 3)
    cizgi(ctx, [(-80, -110), (80, -110)], K, 3)
    # kuyruk
    pts = [(math.sin(t * 6 - i * 0.8) * 22, 20 + i * 28) for i in range(8)]
    cizgi(ctx, [(0, 20)] + pts, K, 3)
    for i, (px, py) in enumerate(pts[1::2]):
        ctx.save()
        ctx.translate(px, py)
        ctx.move_to(-14, -8); ctx.line_to(0, 0); ctx.line_to(-14, 8); ctx.close_path()
        ctx.move_to(14, -8); ctx.line_to(0, 0); ctx.line_to(14, 8); ctx.close_path()
        renk(ctx, hx(['#E63946', '#52B788', '#9B5DE5', '#FF9F1C'][i % 4]))
        ctx.fill()
        ctx.restore()
    ctx.restore()


def top(ctx, d):
    r = 55
    ctx.arc(0, -r, r, 0, TAU)
    doldur(ctx, _r(d, 'kirmizi'), K, 5)
    ctx.save()
    ctx.arc(0, -r, r, 0, TAU)
    ctx.clip()
    ctx.rectangle(-r, -r - 14, 2 * r, 28)
    renk(ctx, hx('#FFFFFF'))
    ctx.fill()
    ctx.restore()
    ctx.arc(0, -r, r, 0, TAU)
    ctx.set_line_width(5)
    renk(ctx, K)
    ctx.stroke()
    elips(ctx, -20, -r - 25, 12, 8, -0.5)
    renk(ctx, hx('#FFFFFF', 0.5))
    ctx.fill()


def balon(ctx, d):
    t = d.get('t', 0)
    sw = math.sin(t * 2 + d.get('x', 0)) * 10
    ctx.move_to(0, 0)
    ctx.curve_to(sw, -60, -sw, -120, 0, -170)
    ctx.set_line_width(3)
    renk(ctx, K)
    ctx.stroke()
    elips(ctx, 0, -250, 62, 78)
    doldur(ctx, _r(d, 'kirmizi'), K, 4)
    ctx.move_to(-8, -168); ctx.line_to(8, -168); ctx.line_to(0, -180); ctx.close_path()
    doldur(ctx, _r(d, 'kirmizi'), K, 3)
    elips(ctx, -22, -275, 12, 20, -0.4)
    renk(ctx, hx('#FFFFFF', 0.5))
    ctx.fill()


def hediye(ctx, d):
    yuvarlak_dikdortgen(ctx, -75, -130, 150, 130, 8)
    doldur(ctx, _r(d, 'mor'), K, 5)
    yuvarlak_dikdortgen(ctx, -85, -160, 170, 38, 8)
    doldur(ctx, _r(d, 'mor'), K, 5)
    ctx.rectangle(-14, -160, 28, 160)
    doldur(ctx, hx('#FFD23F'), K, 3)
    for s in (-1, 1):
        ctx.move_to(0, -160)
        ctx.curve_to(s * 60, -230, s * 70, -150, 0, -160)
        doldur(ctx, hx('#FFD23F'), K, 4)


def cicek(ctx, d):
    cizgi(ctx, [(0, 0), (0, -90)], hx('#2D6A4F'), 7)
    elips(ctx, 18, -40, 20, 9, -0.5)
    doldur(ctx, hx('#52B788'), hx('#1B4332'), 3)
    for i in range(6):
        a = i * TAU / 6
        elips(ctx, math.cos(a) * 22, -110 + math.sin(a) * 22, 16, 16)
        doldur(ctx, _r(d, 'pembe'), K, 3)
    ctx.arc(0, -110, 14, 0, TAU)
    doldur(ctx, hx('#FFD23F'), K, 3)


def kupa(ctx, d):
    t = d.get('t', 0)
    yuvarlak_dikdortgen(ctx, -45, -95, 90, 95, 16)
    doldur(ctx, _r(d, 'kirmizi'), K, 5)
    ctx.arc(52, -50, 24, -math.pi / 2, math.pi / 2)
    ctx.set_line_width(12)
    renk(ctx, K)
    ctx.stroke()
    ctx.arc(52, -50, 24, -math.pi / 2, math.pi / 2)
    ctx.set_line_width(6)
    renk(ctx, _r(d, 'kirmizi'))
    ctx.stroke()
    kalp(ctx, 0, -48, 40)
    renk(ctx, hx('#FFFFFF'))
    ctx.fill()
    for i in (-1, 1):
        pts = [(i * 14 + math.sin(t * 3 + k * 0.5 + i) * 8, -110 - k * 12) for k in range(6)]
        cizgi(ctx, pts, hx('#FFFFFF', 0.7), 6)


def kurabiye(ctx, d):
    elips(ctx, 0, -14, 120, 22)
    doldur(ctx, hx('#E9ECEF'), K, 4)
    for (x, y) in ((-50, -38), (0, -46), (50, -38), (-25, -70), (25, -70)):
        ctx.arc(x, y, 30, 0, TAU)
        doldur(ctx, hx('#D4A373'), K, 3.5)
        for dx, dy in ((-8, -6), (9, 2), (-2, 10)):
            ctx.arc(x + dx, y + dy, 4, 0, TAU)
            renk(ctx, hx('#5C3317'))
            ctx.fill()


def elma(ctx, d):
    ctx.arc(-14, -40, 34, 0, TAU)
    ctx.arc(14, -40, 34, 0, TAU)
    doldur(ctx, _r(d, 'kirmizi'), K, 4)
    cizgi(ctx, [(0, -70), (4, -88)], hx('#5C3317'), 5)
    elips(ctx, 18, -84, 14, 7, -0.4)
    doldur(ctx, hx('#52B788'), K, 3)


def sepet(ctx, d):
    ctx.arc(0, -110, 80, math.pi, TAU)
    ctx.set_line_width(14)
    renk(ctx, K)
    ctx.stroke()
    ctx.arc(0, -110, 80, math.pi, TAU)
    ctx.set_line_width(8)
    renk(ctx, hx('#C68B59'))
    ctx.stroke()
    ctx.move_to(-110, -110); ctx.line_to(110, -110); ctx.line_to(85, 0); ctx.line_to(-85, 0); ctx.close_path()
    doldur(ctx, hx('#C68B59'), K, 5)
    for y in (-80, -50, -20):
        cizgi(ctx, [(-100, y), (100, y)], hx('#9C6644'), 4)
    ctx.rectangle(-110, -125, 220, 22)
    doldur(ctx, hx('#E63946'), K, 4)


def fener(ctx, d):
    t = d.get('t', 0)
    radyal_parilti(ctx, 0, -70, 160 + 8 * math.sin(t * 6), hx('#FFD166'), 0.5)
    yuvarlak_dikdortgen(ctx, -40, -130, 80, 120, 14)
    doldur(ctx, hx('#FFE8A3'), K, 5)
    yuvarlak_dikdortgen(ctx, -50, -18, 100, 18, 6)
    doldur(ctx, hx('#6C757D'), K, 4)
    yuvarlak_dikdortgen(ctx, -50, -146, 100, 20, 6)
    doldur(ctx, hx('#6C757D'), K, 4)
    ctx.arc(0, -160, 18, math.pi, TAU)
    ctx.set_line_width(5)
    renk(ctx, K)
    ctx.stroke()


def un_torbasi(ctx, d):
    ctx.move_to(-70, 0)
    ctx.curve_to(-85, -60, -70, -130, -50, -150)
    ctx.line_to(50, -150)
    ctx.curve_to(70, -130, 85, -60, 70, 0)
    ctx.close_path()
    doldur(ctx, hx('#F1E3C8'), K, 5)
    cizgi(ctx, [(-50, -150), (-35, -175), (35, -175), (50, -150)], K, 5)
    ctx.arc(0, -70, 28, 0, TAU)
    doldur(ctx, hx('#FFD23F'), K, 3)


def kova(ctx, d):
    ctx.move_to(-55, -110); ctx.line_to(55, -110); ctx.line_to(42, 0); ctx.line_to(-42, 0); ctx.close_path()
    doldur(ctx, _r(d, 'mavi'), K, 5)
    ctx.arc(0, -110, 55, math.pi, TAU)
    ctx.set_line_width(5)
    renk(ctx, K)
    ctx.stroke()


def kardan_adam(ctx, d):
    for (y, r) in ((-90, 90), (-230, 65), (-340, 50)):
        ctx.arc(0, y, r, 0, TAU)
        doldur(ctx, hx('#FFFFFF'), hx('#5C7A99'), 5)
    for x in (-16, 16):
        ctx.arc(x, -350, 7, 0, TAU)
        renk(ctx, hx('#222222'))
        ctx.fill()
    ctx.move_to(0, -336); ctx.line_to(48, -326); ctx.line_to(0, -324); ctx.close_path()
    doldur(ctx, hx('#FF9F1C'), K, 3)
    for y in (-250, -215, -180):
        ctx.arc(0, y, 7, 0, TAU)
        renk(ctx, hx('#222222'))
        ctx.fill()
    for s in (-1, 1):
        cizgi(ctx, [(s * 60, -240), (s * 130, -290), (s * 150, -310)], hx('#6F4518'), 7)


def kizak(ctx, d):
    yuvarlak_dikdortgen(ctx, -110, -70, 220, 32, 10)
    doldur(ctx, _r(d, 'kirmizi'), K, 5)
    cizgi(ctx, [(-120, 0), (100, 0), (130, -30)], hx('#6C757D'), 8)
    for x in (-70, 60):
        cizgi(ctx, [(x, -38), (x, 0)], hx('#6C757D'), 7)


def kar_topu(ctx, d):
    iz = d.get('iz', False)          # iz: true → büyük topta ince kontur, gölge ve yuvarlanma izleri
    s = max(d.get('olcek', 1.0), 0.01)
    ctx.arc(0, -30, 30, 0, TAU)
    doldur(ctx, hx('#FFFFFF'), hx('#5C7A99'), min(4, 7 / s) if iz else 4)
    if not iz:
        return
    ctx.save()
    ctx.arc(0, -30, 29.2, 0, TAU)
    ctx.clip()
    ctx.set_fill_rule(1)
    ctx.arc(0, -30, 40, 0, TAU)
    ctx.new_sub_path()
    ctx.arc(-6, -37, 31, 0, TAU)
    renk(ctx, hx('#CFE3F5'))
    ctx.fill()
    ctx.set_fill_rule(0)
    ctx.translate(0, -30)
    ctx.rotate(d['x'] / (30 * s))    # yol aldıkça döner
    for (a, r, uz) in ((0.2, 19, 0.9), (1.9, 12, 1.1), (2.9, 21, 0.7), (4.2, 17, 1.0), (5.3, 9, 1.0)):
        ctx.arc(0, 0, r, a, a + uz)
        renk(ctx, hx('#9DBFDD'))
        ctx.set_line_width(1.6)
        ctx.set_line_cap(1)
        ctx.stroke()
    ctx.restore()


def yildiz_esya(ctx, d):
    yildiz(ctx, 0, -60, 60)
    doldur(ctx, hx('#FFD23F'), K, 5)


def kitap(ctx, d):
    ctx.move_to(-90, -20); ctx.line_to(0, 0); ctx.line_to(90, -20); ctx.line_to(90, -110)
    ctx.line_to(0, -90); ctx.line_to(-90, -110); ctx.close_path()
    doldur(ctx, hx('#FFFFFF'), K, 5)
    cizgi(ctx, [(0, 0), (0, -90)], K, 4)
    for y in (-80, -60, -40):
        cizgi(ctx, [(-70, y - 10), (-20, y + 2)], hx('#ADB5BD'), 4)
        cizgi(ctx, [(20, y + 2), (70, y - 10)], hx('#ADB5BD'), 4)


def battaniye(ctx, d):
    """Katlanmış battaniye (varsayılan) ya da `acik: true` ile omuza örtülmüş, sarkan battaniye."""
    ana = _r(d, 'mavi')
    if d.get('acik'):
        # Üst kenar y=-300 civarı (omuz), etek y=0; hafif dalgalı alt kenar
        ctx.new_path()
        ctx.move_to(-150, -290)
        ctx.curve_to(-60, -315, 60, -315, 150, -290)
        ctx.line_to(185, -20)
        ctx.curve_to(120, 10, 60, -15, 0, 5)
        ctx.curve_to(-60, -15, -120, 10, -185, -20)
        ctx.close_path()
        ctx.save()
        doldur(ctx, ana, K, 6)
        ctx.restore()
        # ekose desen
        for x in (-110, -40, 40, 110):
            cizgi(ctx, [(x * 0.82, -295), (x * 1.05, -5)], hx('#FFFFFF', 0.45), 12, 0)
        for y in (-220, -140, -60):
            cizgi(ctx, [(-160 - (y + 300) * 0.1, y), (160 + (y + 300) * 0.1, y)], hx('#FFFFFF', 0.35), 10, 0)
        # kıvrık üst kenar
        ctx.new_path()
        ctx.move_to(-155, -292)
        ctx.curve_to(-60, -318, 60, -318, 155, -292)
        ctx.line_to(158, -255)
        ctx.curve_to(60, -278, -60, -278, -158, -255)
        ctx.close_path()
        doldur(ctx, hx('#FFF3E0'), K, 5)
        return
    # katlanmış: üç kat
    for i, (w, y) in enumerate([(200, -40), (190, -80), (180, -120)]):
        yuvarlak_dikdortgen(ctx, -w, y, 2 * w, 42, 18)
        doldur(ctx, ana, K, 5)
        for x in range(-w + 30, w, 60):
            cizgi(ctx, [(x, y + 4), (x, y + 38)], hx('#FFFFFF', 0.55), 8, 0)


CIZICILER = {
    'pasta': pasta, 'bal_kavanozu': bal_kavanozu, 'sofra': sofra, 'yaprak': yaprak,
    'atki': atki, 'ucurtma': ucurtma, 'top': top, 'balon': balon, 'hediye': hediye,
    'cicek': cicek, 'kupa': kupa, 'kurabiye': kurabiye, 'elma': elma, 'sepet': sepet,
    'fener': fener, 'un_torbasi': un_torbasi, 'kova': kova, 'kardan_adam': kardan_adam,
    'kizak': kizak, 'kar_topu': kar_topu, 'yildiz': yildiz_esya, 'kitap': kitap,
    'battaniye': battaniye,
}


def ciz(ctx, d):
    f = CIZICILER[d['tur']]
    ctx.save()
    ctx.translate(d['x'], d['y'])
    ctx.rotate(d.get('aci', 0.0))
    s = d.get('olcek', 1.0)
    ctx.scale(s * d.get('yon', 1), s)
    f(ctx, d)
    ctx.restore()
