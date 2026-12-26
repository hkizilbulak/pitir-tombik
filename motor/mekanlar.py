"""Mekân kütüphanesi. 1080x1920 dikey. Zemin çizgisi varsayılan y=1500.

Her mekân:  arka(ctx)  -> sabit arka plan (bir kez çizilip önbelleğe alınır)
            canli(ctx, t) -> (isteğe bağlı) hareketli arka plan ayrıntıları
            on(ctx, t)    -> (isteğe bağlı) karakterlerin önünde kalan katman
"""
import math
import random
from .cizim import (W, H, hx, yolu_gradyanla_doldur, elips, doldur, cizgi, yuvarlak_dikdortgen, dikey_gradyan,
                    radyal_parilti, bulut, yildiz, renk, karistir, TAU)

K = hx('#3B2314')
ZEMIN = 1500


# ------------------------------------------------------------ yardımcılar
GOK_TONU = {'ton': None}   # render, akşam/gece sahnelerinde gökyüzünü buradan değiştirir
GOK_PALETI = {
    'aksam': ('#7B4BB7', '#FFC09F', '#FF8E72'),
    'gece': ('#0B132B', '#3A506B', '#1C2541'),
}


def gok(ctx, ust, alt, orta=None):
    ton = GOK_TONU['ton']
    if ton in GOK_PALETI:
        ust, alt, orta = GOK_PALETI[ton]
    d = [(0, hx(ust)), (1, hx(alt))]
    if orta:
        d.insert(1, (0.55, hx(orta)))
    dikey_gradyan(ctx, 0, 0, W, H, d)


def tepe(ctx, cx, cy, rx, ry, c, kontur=None):
    elips(ctx, cx, cy, rx, ry)
    doldur(ctx, hx(c), hx(kontur) if kontur else None, 5)


def zemin(ctx, y, c, c2=None):
    if c2:
        dikey_gradyan(ctx, 0, y, W, H - y, [(0, hx(c)), (1, hx(c2))])
    else:
        ctx.rectangle(0, y, W, H - y)
        renk(ctx, hx(c))
        ctx.fill()


def agac(ctx, x, y, s=1.0, yaprak='#52B788', koyu='#2D6A4F', govde='#8D5524'):
    ctx.move_to(x - 28 * s, y)
    ctx.curve_to(x - 20 * s, y - 120 * s, x - 22 * s, y - 220 * s, x - 18 * s, y - 260 * s)
    ctx.line_to(x + 18 * s, y - 260 * s)
    ctx.curve_to(x + 22 * s, y - 220 * s, x + 20 * s, y - 120 * s, x + 28 * s, y)
    ctx.close_path()
    doldur(ctx, hx(govde), K, 5)
    for dx, dy, r in ((-70, -300, 95), (70, -300, 95), (0, -380, 115), (-40, -250, 80), (45, -250, 80)):
        ctx.new_sub_path()
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, TAU)
    doldur(ctx, hx(yaprak), hx(koyu), 5)
    rr = random.Random(int(x * 7 + y))
    for _ in range(6):
        a = rr.uniform(0, TAU)
        d = rr.uniform(20, 110) * s
        elips(ctx, x + math.cos(a) * d, y - 320 * s + math.sin(a) * d * 0.7, 14 * s, 8 * s, a)
        renk(ctx, hx(koyu, 0.5))
        ctx.fill()


def cam(ctx, x, y, s=1.0, karli=False):
    ctx.rectangle(x - 14 * s, y - 50 * s, 28 * s, 50 * s)
    doldur(ctx, hx('#6F4518'), K, 4)
    for i, (w, h, oy) in enumerate(((150, 150, -40), (120, 140, -140), (85, 130, -235))):
        ctx.move_to(x - w * s, y + oy * s)
        ctx.line_to(x, y + (oy - h) * s)
        ctx.line_to(x + w * s, y + oy * s)
        ctx.close_path()
        doldur(ctx, hx('#2D6A4F'), hx('#1B4332'), 5)
        if karli:
            ctx.move_to(x - w * 0.55 * s, y + (oy - h * 0.45) * s)
            ctx.line_to(x, y + (oy - h) * s)
            ctx.line_to(x + w * 0.55 * s, y + (oy - h * 0.45) * s)
            ctx.curve_to(x + 20 * s, y + (oy - h * 0.35) * s, x - 20 * s, y + (oy - h * 0.5) * s,
                         x - w * 0.55 * s, y + (oy - h * 0.45) * s)
            renk(ctx, hx('#FFFFFF'))
            ctx.fill()


def cimenler(ctx, y0, y1, adet, c='#2D6A4F', tohum=1):
    rr = random.Random(tohum)
    for _ in range(adet):
        x = rr.uniform(0, W)
        y = rr.uniform(y0, y1)
        s = rr.uniform(0.7, 1.3)
        for a in (-0.4, 0, 0.4):
            cizgi(ctx, [(x, y), (x + math.sin(a) * 26 * s, y - 26 * s)], hx(c), 4)


def cicekler(ctx, y0, y1, adet, tohum=2):
    rr = random.Random(tohum)
    renkler = ['#FF8FAB', '#FFD23F', '#FFFFFF', '#9B5DE5', '#FF9F1C']
    for _ in range(adet):
        x = rr.uniform(20, W - 20)
        y = rr.uniform(y0, y1)
        c = hx(rr.choice(renkler))
        s = rr.uniform(0.6, 1.0)
        for i in range(5):
            a = i * TAU / 5
            ctx.arc(x + math.cos(a) * 9 * s, y + math.sin(a) * 9 * s, 7 * s, 0, TAU)
            renk(ctx, c)
            ctx.fill()
        ctx.arc(x, y, 5 * s, 0, TAU)
        renk(ctx, hx('#FFB703'))
        ctx.fill()


def mantar(ctx, x, y, s=1.0):
    yuvarlak_dikdortgen(ctx, x - 12 * s, y - 40 * s, 24 * s, 40 * s, 8 * s)
    doldur(ctx, hx('#FFF1D0'), K, 4)
    ctx.arc(x, y - 38 * s, 34 * s, math.pi, TAU)
    ctx.close_path()
    doldur(ctx, hx('#E63946'), K, 4)
    for dx in (-16, 4, 18):
        ctx.arc(x + dx * s, y - 52 * s + abs(dx) * 0.3 * s, 6 * s, 0, TAU)
        renk(ctx, hx('#FFFFFF'))
        ctx.fill()


def gunes(ctx, x, y, r, c='#FFD23F'):
    if GOK_TONU['ton'] == 'gece':
        c = '#FFF3C4'
    elif GOK_TONU['ton'] == 'aksam':
        c = '#FFB347'
    radyal_parilti(ctx, x, y, r * 2.4, hx(c), 0.5)
    ctx.arc(x, y, r, 0, TAU)
    renk(ctx, hx(c))
    ctx.fill()


def suruklenen_bulutlar(ctx, t, liste, alfa=0.95):
    for (x0, y, s, hiz) in liste:
        x = (x0 + t * hiz) % (W + 500) - 250
        bulut(ctx, x, y, s, hx('#FFFFFF', alfa))


def tahta_zemin(ctx, y, c1='#C68B59', c2='#A9714B'):
    ctx.rectangle(0, y, W, H - y)
    renk(ctx, hx(c1))
    ctx.fill()
    i = 0
    yy = y
    while yy < H:
        h = 70 + i * 8
        cizgi(ctx, [(0, yy), (W, yy)], hx(c2), 4)
        off = (i * 170) % 300
        for x in range(off, W, 300):
            cizgi(ctx, [(x, yy), (x, yy + h)], hx(c2), 3)
        yy += h
        i += 1


def pencere(ctx, x, y, w, h, ic_ust='#9BD3F5', ic_alt='#DFF3FF', perde='#E63946', kar=False):
    yuvarlak_dikdortgen(ctx, x - 14, y - 14, w + 28, h + 28, 12)
    doldur(ctx, hx('#8D5524'), K, 5)
    dikey_gradyan(ctx, x, y, w, h, [(0, hx(ic_ust)), (1, hx(ic_alt))])
    if kar:
        rr = random.Random(5)
        for _ in range(25):
            ctx.arc(rr.uniform(x, x + w), rr.uniform(y, y + h), rr.uniform(3, 6), 0, TAU)
            renk(ctx, hx('#FFFFFF'))
            ctx.fill()
    cizgi(ctx, [(x + w / 2, y), (x + w / 2, y + h)], hx('#8D5524'), 10)
    cizgi(ctx, [(x, y + h / 2), (x + w, y + h / 2)], hx('#8D5524'), 10)
    for s in (0, 1):
        px = x - 30 if s == 0 else x + w - 30
        ctx.move_to(px, y - 30)
        ctx.line_to(px + 60, y - 30)
        ctx.curve_to(px + 50, y + h * 0.5, px + 70, y + h * 0.8, px + 60 - (0 if s else 20), y + h + 20)
        ctx.line_to(px + (20 if s else 0), y + h + 20)
        ctx.curve_to(px + 10, y + h * 0.6, px - 5, y + h * 0.3, px, y - 30)
        doldur(ctx, hx(perde), K, 4)


# ------------------------------------------------------------ mekânlar
def dag_ve_camlar(ctx, ufuk=1250, tohum=21):
    """Bal Kavanozu'ndaki gibi: uzak mavi dağlar + kontursuz çam sıraları."""
    from .cizim import radyal_parilti
    radyal_parilti(ctx, 900, 120, 520, hx('#FFF3C4'), 0.55)
    for (pts, c) in (([(0, 860), (250, 640), (520, 800), (780, 600), (1080, 780)], '#9FB8CC'),
                     ([(0, 940), (180, 780), (420, 900), (700, 760), (1080, 900)], '#B7CBD9')):
        ctx.move_to(0, ufuk)
        for p in pts:
            ctx.line_to(*p)
        ctx.line_to(W, ufuk)
        ctx.close_path()
        renk(ctx, hx(c))
        ctx.fill()
    rr = random.Random(tohum)
    for sira, (y0, s0, c) in enumerate(((ufuk - 150, 0.85, '#5E9A72'), (ufuk - 50, 1.2, '#3F7F55'),
                                        (ufuk + 40, 1.6, '#2A6640'))):
        x = -60 + rr.uniform(0, 60)
        while x < W + 80:
            s = s0 * rr.uniform(0.8, 1.2)
            if sira == 2 and 260 < x < 820:
                x += 150 * s
                continue
            ctx.rectangle(x - 10 * s, y0 - 10 * s, 20 * s, 40 * s)
            renk(ctx, hx('#5C3D2E'))
            ctx.fill()
            for (w, h, oy) in ((110, 120, 0), (88, 110, -80), (62, 100, -155)):
                ctx.move_to(x - w * s, y0 + oy * s)
                ctx.line_to(x, y0 + (oy - h) * s)
                ctx.line_to(x + w * s, y0 + oy * s)
                ctx.close_path()
                renk(ctx, hx(c))
                ctx.fill()
            x += rr.uniform(110, 170) * s


def orman_acikligi_arka(ctx):
    gok(ctx, '#BFDDF0', '#EAF4F2')
    dag_ve_camlar(ctx, 1300)
    ctx.move_to(0, 1330)
    ctx.curve_to(300, 1290, 700, 1300, W, 1320)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    yolu_gradyanla_doldur(ctx, 1290, H - 1290, [(0, hx('#9AD27A')), (1, hx('#5FA84E'))])
    cimenler(ctx, 1360, 1900, 70, '#4A8F3C', tohum=3)
    cicekler(ctx, 1380, 1900, 55, tohum=4)


def orman_acikligi_canli(ctx, t):
    suruklenen_bulutlar(ctx, t, [(100, 260, 1.2, 12), (700, 420, 0.9, 8), (1200, 180, 0.8, 10)])


def cayir_arka(ctx):
    gok(ctx, '#6EC6F5', '#E8F8FF')
    gunes(ctx, 860, 300, 90)
    tepe(ctx, 300, 1450, 750, 280, '#B7E4C7')
    tepe(ctx, 900, 1480, 600, 240, '#95D5B2')
    zemin(ctx, 1450, '#95D5B2', '#52B788')
    cimenler(ctx, 1470, 1900, 80, tohum=5)
    cicekler(ctx, 1480, 1900, 70, tohum=6)


def cayir_canli(ctx, t):
    suruklenen_bulutlar(ctx, t, [(0, 330, 1.1, 14), (550, 520, 0.8, 9), (1000, 230, 1.3, 11)])
    # kelebek
    x = (t * 70) % (W + 200) - 100
    y = 1150 + math.sin(t * 1.7) * 60
    k = abs(math.sin(t * 14))
    for s in (-1, 1):
        elips(ctx, x + s * 14 * k, y, 14 * k + 2, 18)
        renk(ctx, hx('#FF8FAB'))
        ctx.fill()


def agac_ev_arka(ctx):
    gok(ctx, '#90E0EF', '#E8F8FF')
    tepe(ctx, 300, 1460, 700, 250, '#B7E4C7')
    zemin(ctx, 1460, '#74C69D', '#52B788')
    # dev gövde
    x = 820
    ctx.move_to(x - 110, 1520)
    ctx.curve_to(x - 70, 1200, x - 80, 900, x - 60, 500)
    ctx.line_to(x + 60, 500)
    ctx.curve_to(x + 80, 900, x + 70, 1200, x + 110, 1520)
    ctx.close_path()
    doldur(ctx, hx('#8D5524'), K, 6)
    for yy in (700, 900, 1100, 1300):
        cizgi(ctx, [(x - 30, yy), (x - 10, yy + 60)], hx('#6F4518'), 5)
    # dallar ve yapraklar
    for dx, dy, r in ((-220, 420, 170), (180, 380, 180), (0, 280, 200), (-330, 560, 120), (300, 560, 130)):
        ctx.new_sub_path()
        ctx.arc(x + dx, dy, r, 0, TAU)
    doldur(ctx, hx('#52B788'), hx('#2D6A4F'), 6)
    # platform ve ev
    yuvarlak_dikdortgen(ctx, 520, 780, 520, 34, 8)
    doldur(ctx, hx('#A9714B'), K, 5)
    ctx.rectangle(600, 560, 300, 220)
    doldur(ctx, hx('#F4A259'), K, 5)
    ctx.move_to(570, 570); ctx.line_to(750, 430); ctx.line_to(930, 570); ctx.close_path()
    doldur(ctx, hx('#E63946'), K, 5)
    yuvarlak_dikdortgen(ctx, 700, 640, 90, 140, 40)
    doldur(ctx, hx('#8D5524'), K, 4)
    ctx.arc(840, 640, 34, 0, TAU)
    doldur(ctx, hx('#FFE8A3'), K, 4)
    # merdiven
    for xx in (560, 630):
        cizgi(ctx, [(xx, 814), (xx - 40, 1500)], hx('#6F4518'), 10)
    for i in range(10):
        yy = 860 + i * 66
        k = (yy - 814) / (1500 - 814)
        cizgi(ctx, [(560 - 40 * k, yy), (630 - 40 * k, yy)], hx('#6F4518'), 8)
    cimenler(ctx, 1480, 1900, 60, tohum=7)
    cicekler(ctx, 1500, 1880, 35, tohum=8)


def dere_koprusu_arka(ctx):
    gok(ctx, '#8ECAE6', '#E0F4FF')
    tepe(ctx, 150, 1350, 500, 220, '#95D5B2')
    tepe(ctx, 950, 1360, 500, 200, '#74C69D')
    agac(ctx, 90, 1380, 0.8)
    agac(ctx, 1000, 1390, 0.85)
    zemin(ctx, 1380, '#74C69D')
    # dere (köprünün altında, aşağı doğru akıyor)
    ctx.move_to(330, 1380)
    ctx.curve_to(300, 1550, 260, 1700, 200, H)
    ctx.line_to(880, H)
    ctx.curve_to(820, 1700, 780, 1550, 750, 1380)
    ctx.close_path()
    yolu_gradyanla_doldur(ctx, 1380, H - 1380, [(0, hx('#90E0EF')), (1, hx('#48CAE4'))], koru=True)
    ctx.set_line_width(6)
    renk(ctx, hx('#2D6A4F'))
    ctx.stroke()
    for x, y, r in ((260, 1650, 40), (850, 1700, 50), (300, 1820, 35), (800, 1500, 30)):
        elips(ctx, x, y, r * 1.3, r)
        doldur(ctx, hx('#ADB5BD'), hx('#495057'), 4)
    cimenler(ctx, 1400, 1900, 40, tohum=9)
    # köprü tahtası (karakterler y=1500'de üstünde yürür)
    yuvarlak_dikdortgen(ctx, 250, 1496, 580, 40, 10)
    doldur(ctx, hx('#A9714B'), K, 5)
    for x in range(270, 830, 46):
        cizgi(ctx, [(x, 1500), (x, 1532)], hx('#8D5524'), 3)


def dere_koprusu_canli(ctx, t):
    rr = random.Random(11)
    for i in range(14):
        x0 = rr.uniform(330, 740)
        y0 = rr.uniform(1400, 1900)
        y = 1400 + ((y0 - 1400 + t * 120) % 520)
        k = (y - 1380) / 540
        x = x0 + (x0 - 540) * k * 0.25
        cizgi(ctx, [(x - 18, y), (x + 18, y)], hx('#FFFFFF', 0.75), 5)


def dere_koprusu_on(ctx, t):
    # köprü korkuluğu (önde)
    for x in (270, 810):
        cizgi(ctx, [(x, 1420), (x, 1560)], hx('#6F4518'), 16)
    cizgi(ctx, [(270, 1440), (810, 1440)], hx('#8D5524'), 10)


def tepe_arka(ctx):
    gok(ctx, '#5EB8F2', '#E3F6FF')
    bulut(ctx, 200, 350, 1.2)
    bulut(ctx, 820, 520, 0.9)
    tepe(ctx, 540, 1980, 1100, 600, '#95D5B2', '#52B788')
    agac(ctx, 760, 1420, 1.0)
    cimenler(ctx, 1450, 1900, 60, tohum=12)
    cicekler(ctx, 1480, 1900, 30, tohum=13)


def gun_batimi_arka(ctx):
    gok(ctx, '#5A189A', '#FFB4A2', '#FF6D00')
    gunes(ctx, 540, 1300, 150, '#FFD166')
    tepe(ctx, 150, 1420, 600, 200, '#7B2CBF')
    tepe(ctx, 950, 1440, 560, 190, '#5A189A')
    zemin(ctx, 1450, '#3C096C', '#240046')
    rr = random.Random(14)
    for _ in range(40):
        x = rr.uniform(0, W)
        y = rr.uniform(1470, 1900)
        for a in (-0.4, 0, 0.4):
            cizgi(ctx, [(x, y), (x + math.sin(a) * 22, y - 22)], hx('#5A189A'), 4)
    for (x, y, s) in ((150, 300, 1.0), (800, 450, 0.8)):
        bulut(ctx, x, y, s, hx('#FFC8DD', 0.8))


def karli_ev_arka(ctx):
    gok(ctx, '#A2D2FF', '#F0F8FF')
    tepe(ctx, 250, 1420, 650, 220, '#FFFFFF', '#BDE0FE')
    tepe(ctx, 900, 1440, 600, 200, '#F8FBFF', '#BDE0FE')
    cam(ctx, 90, 1420, 0.8, True)
    cam(ctx, 1010, 1440, 0.9, True)
    # ev
    ctx.rectangle(420, 1100, 400, 340)
    doldur(ctx, hx('#E07A5F'), K, 6)
    ctx.move_to(380, 1120); ctx.line_to(620, 900); ctx.line_to(860, 1120); ctx.close_path()
    doldur(ctx, hx('#8D5524'), K, 6)
    ctx.move_to(380, 1120); ctx.line_to(620, 900); ctx.line_to(860, 1120)
    ctx.line_to(820, 1120); ctx.curve_to(700, 1060, 540, 1060, 420, 1120); ctx.close_path()
    doldur(ctx, hx('#FFFFFF'), hx('#BDE0FE'), 4)
    ctx.rectangle(720, 930, 50, 100)
    doldur(ctx, hx('#9C6644'), K, 5)
    for wx in (460, 680):
        radyal_parilti(ctx, wx + 50, 1220, 110, hx('#FFD166'), 0.4)
        ctx.rectangle(wx, 1170, 100, 100)
        doldur(ctx, hx('#FFE8A3'), K, 5)
        cizgi(ctx, [(wx + 50, 1170), (wx + 50, 1270)], K, 5)
        cizgi(ctx, [(wx, 1220), (wx + 100, 1220)], K, 5)
    yuvarlak_dikdortgen(ctx, 580, 1290, 80, 150, 30)
    doldur(ctx, hx('#6F4518'), K, 5)
    zemin(ctx, 1440, '#FFFFFF', '#E3F2FD')


def kar_yagisi_canli(ctx, t):
    suruklenen_bulutlar(ctx, t, [(100, 300, 1.0, 6), (800, 460, 0.8, 5)], 0.9)


def karli_ev_canli(ctx, t):
    kar_yagisi_canli(ctx, t)
    for i in range(4):
        k = ((t * 0.5 + i * 0.25) % 1.0)
        elips(ctx, 745 + math.sin(k * 6 + i) * 18, 920 - k * 260, 20 + k * 30, 16 + k * 22)
        renk(ctx, hx('#FFFFFF', 0.6 * (1 - k)))
        ctx.fill()


def kizak_yokusu_arka(ctx):
    gok(ctx, '#90C2E7', '#EEF7FF')
    tepe(ctx, 800, 1100, 700, 300, '#F8FBFF', '#BDE0FE')
    cam(ctx, 900, 1000, 0.6, True)
    # yokuş: soldan yukarıdan sağ aşağı
    ctx.move_to(0, 1150)
    ctx.curve_to(400, 1250, 700, 1450, W, 1520)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    yolu_gradyanla_doldur(ctx, 1150, H - 1150, [(0, hx('#FFFFFF')), (1, hx('#DCEBFA'))])
    cam(ctx, 120, 1180, 0.7, True)
    cam(ctx, 950, 1780, 1.0, True)


def donmus_golet_arka(ctx):
    gok(ctx, '#B8D8F8', '#F5FAFF')
    tepe(ctx, 200, 1350, 600, 200, '#FFFFFF', '#BDE0FE')
    tepe(ctx, 900, 1370, 560, 190, '#F8FBFF', '#BDE0FE')
    cam(ctx, 100, 1380, 0.8, True)
    cam(ctx, 980, 1390, 0.85, True)
    zemin(ctx, 1380, '#FFFFFF', '#E3F2FD')
    elips(ctx, 540, 1580, 520, 170)
    doldur(ctx, hx('#BDE0FE'), hx('#7FB3E6'), 6)
    for (x1, y1, x2, y2) in ((300, 1540, 420, 1600), (620, 1520, 760, 1560), (500, 1660, 640, 1640)):
        cizgi(ctx, [(x1, y1), (x2, y2)], hx('#FFFFFF', 0.85), 6)


def somine_odasi_arka(ctx):
    ctx.rectangle(0, 0, W, 1450)
    renk(ctx, hx('#F2CC8F'))
    ctx.fill()
    for x in range(0, W, 90):
        ctx.rectangle(x, 0, 40, 1450)
    renk(ctx, hx('#E9B872', 0.6))
    ctx.fill()
    cizgi(ctx, [(0, 1100), (W, 1100)], hx('#9C6644'), 16)
    pencere(ctx, 90, 500, 260, 340, '#355C7D', '#6C8EBF', kar=True)
    # şömine
    ctx.rectangle(560, 900, 440, 560)
    doldur(ctx, hx('#B56576'), K, 6)
    for y in range(930, 1440, 50):
        off = 0 if (y // 50) % 2 else 40
        for x in range(560 + off, 1000, 80):
            cizgi(ctx, [(x, y), (x, y + 50)], hx('#8E4A5A'), 3)
        cizgi(ctx, [(560, y), (1000, y)], hx('#8E4A5A'), 3)
    yuvarlak_dikdortgen(ctx, 530, 870, 500, 50, 10)
    doldur(ctx, hx('#6F4518'), K, 5)
    ctx.move_to(640, 1450)
    ctx.line_to(640, 1180)
    ctx.curve_to(640, 1080, 920, 1080, 920, 1180)
    ctx.line_to(920, 1450)
    ctx.close_path()
    doldur(ctx, hx('#2B2118'), K, 5)
    # çerçeve resim
    yuvarlak_dikdortgen(ctx, 650, 620, 260, 200, 8)
    doldur(ctx, hx('#FFF1D0'), hx('#8D5524'), 14)
    kalp_x, kalp_y = 780, 720
    from .cizim import kalp
    kalp(ctx, kalp_x, kalp_y, 110)
    doldur(ctx, hx('#E63946'), K, 4)
    tahta_zemin(ctx, 1450)
    elips(ctx, 400, 1680, 360, 110)
    doldur(ctx, hx('#E63946'), K, 5)
    elips(ctx, 400, 1680, 280, 80)
    renk(ctx, hx('#FFD23F', 0.7))
    ctx.set_line_width(10)
    ctx.stroke()


def somine_odasi_canli(ctx, t):
    radyal_parilti(ctx, 780, 1380, 420 + 20 * math.sin(t * 7), hx('#FF9F1C'), 0.35)
    for i, (dx, h) in enumerate(((-60, 120), (0, 170), (60, 120), (-25, 90), (30, 100))):
        f = 1 + 0.15 * math.sin(t * (11 + i * 2) + i)
        ctx.save()
        ctx.translate(780 + dx, 1420)
        ctx.scale(1, f)
        ctx.move_to(-40, 0)
        ctx.curve_to(-45, -h * 0.5, -5, -h * 0.7, 0, -h)
        ctx.curve_to(5, -h * 0.7, 45, -h * 0.5, 40, 0)
        ctx.close_path()
        renk(ctx, hx('#FF6D00' if i < 3 else '#FFD166'))
        ctx.fill()
        ctx.restore()
    for x in (720, 840):
        yuvarlak_dikdortgen(ctx, x - 70, 1415, 140, 34, 16)
        doldur(ctx, hx('#6F4518'), K, 4)


def mutfak_arka(ctx):
    ctx.rectangle(0, 0, W, 1450)
    renk(ctx, hx('#FFF1D0'))
    ctx.fill()
    for y in range(900, 1450, 60):
        for x in range(0 if (y // 60) % 2 else -30, W, 60):
            ctx.rectangle(x + 2, y + 2, 56, 56)
    renk(ctx, hx('#BDE0FE', 0.7))
    ctx.fill()
    if GOK_TONU['ton'] == 'gece':
        pencere(ctx, 380, 360, 320, 300, '#1C2541', '#3A506B', perde='#FFD23F')
        rr = random.Random(11)
        for _ in range(14):
            ctx.arc(rr.uniform(425, 655), rr.uniform(380, 560), rr.uniform(2, 4), 0, TAU)
            renk(ctx, hx('#FFF3C4'))
            ctx.fill()
    else:
        pencere(ctx, 380, 360, 320, 300, perde='#FFD23F')
    # raflar
    for y in (420, 640):
        yuvarlak_dikdortgen(ctx, 790, y, 250, 20, 6)
        doldur(ctx, hx('#A9714B'), K, 4)
        for i, c in enumerate(('#E63946', '#FFD23F', '#52B788')):
            yuvarlak_dikdortgen(ctx, 805 + i * 78, y - 80, 60, 80, 12)
            doldur(ctx, hx(c), K, 4)
    yuvarlak_dikdortgen(ctx, 40, 420, 250, 20, 6)
    doldur(ctx, hx('#A9714B'), K, 4)
    for i in range(3):
        ctx.arc(85 + i * 80, 370, 40, 0, TAU)
        doldur(ctx, hx('#FFFFFF'), K, 4)
    # tezgâh
    ctx.rectangle(0, 1040, W, 60)
    doldur(ctx, hx('#E9ECEF'), K, 5)
    ctx.rectangle(0, 1100, W, 350)
    doldur(ctx, hx('#80B3FF'), K, 5)
    for x in range(0, W, 270):
        yuvarlak_dikdortgen(ctx, x + 20, 1130, 230, 290, 14)
        doldur(ctx, hx('#99C2FF'), K, 4)
        ctx.arc(x + 135, 1180, 12, 0, TAU)
        doldur(ctx, hx('#FFD23F'), K, 3)
    tahta_zemin(ctx, 1450, '#D4A373', '#B5835A')


def sahil_arka(ctx):
    gok(ctx, '#48CAE4', '#CAF0F8')
    gunes(ctx, 850, 280, 100)
    dikey_gradyan(ctx, 0, 1150, W, 250, [(0, hx('#0096C7')), (1, hx('#48CAE4'))])
    ctx.move_to(0, 1380)
    for x in range(0, W + 60, 60):
        ctx.curve_to(x + 15, 1360, x + 45, 1360, x + 60, 1380)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    yolu_gradyanla_doldur(ctx, 1360, H - 1360, [(0, hx('#FFE5B4')), (1, hx('#F4C78F'))])
    rr = random.Random(15)
    for _ in range(12):
        x, y = rr.uniform(40, W - 40), rr.uniform(1550, 1880)
        elips(ctx, x, y, 14, 8, rr.uniform(0, 3))
        renk(ctx, hx(rr.choice(['#FF8FAB', '#FFFFFF', '#FFB4A2'])))
        ctx.fill()


def sahil_canli(ctx, t):
    suruklenen_bulutlar(ctx, t, [(200, 400, 1.0, 10), (900, 600, 0.7, 7)])
    for i in range(6):
        x = (i * 190 + t * 30) % (W + 100) - 50
        y = 1200 + i * 30
        cizgi(ctx, [(x - 30, y), (x, y - 8), (x + 30, y)], hx('#FFFFFF', 0.7), 5)
    k = (math.sin(t * 1.2) + 1) / 2
    ctx.move_to(0, 1385 + k * 30)
    for x in range(0, W + 60, 60):
        ctx.curve_to(x + 15, 1370 + k * 30, x + 45, 1370 + k * 30, x + 60, 1385 + k * 30)
    ctx.set_line_width(8)
    renk(ctx, hx('#FFFFFF', 0.8))
    ctx.stroke()


def gece_bahce_arka(ctx):
    gok(ctx, '#0B132B', '#3A506B', '#1C2541')
    ctx.arc(820, 320, 90, 0, TAU)
    renk(ctx, hx('#FFF3C4'))
    ctx.fill()
    ctx.arc(860, 290, 80, 0, TAU)
    renk(ctx, hx('#1C2541'))
    ctx.fill()
    tepe(ctx, 250, 1430, 650, 220, '#2D6A4F')
    tepe(ctx, 900, 1450, 600, 200, '#1B4332')
    agac(ctx, 110, 1460, 0.9, '#2D6A4F', '#1B4332', '#5C3D2E')
    zemin(ctx, 1450, '#1B4332', '#081C15')
    cimenler(ctx, 1470, 1900, 60, '#2D6A4F', tohum=16)


def gece_bahce_canli(ctx, t):
    rr = random.Random(17)
    for _ in range(45):
        x, y = rr.uniform(0, W), rr.uniform(40, 1100)
        p = rr.uniform(0, TAU)
        a = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 3 + p))
        yildiz(ctx, x, y, rr.uniform(5, 11) * a, 4, 0.35)
        renk(ctx, hx('#FFF3C4', a))
        ctx.fill()
    for i in range(10):
        x = 100 + (i * 97) % 900 + math.sin(t * 0.9 + i) * 40
        y = 1250 + (i * 53) % 300 + math.cos(t * 1.3 + i * 2) * 30
        a = 0.5 + 0.5 * math.sin(t * 4 + i)
        radyal_parilti(ctx, x, y, 26, hx('#FFF275'), 0.8 * a)


def bahce_arka(ctx):
    gok(ctx, '#8ECAE6', '#E8F8FF')
    gunes(ctx, 180, 280, 80)
    tepe(ctx, 700, 1430, 700, 230, '#B7E4C7')
    zemin(ctx, 1420, '#95D5B2', '#74C69D')
    # çit
    cizgi(ctx, [(0, 1300), (W, 1300)], hx('#C68B59'), 14)
    cizgi(ctx, [(0, 1370), (W, 1370)], hx('#C68B59'), 14)
    for x in range(30, W, 90):
        ctx.move_to(x - 22, 1430); ctx.line_to(x - 22, 1250); ctx.line_to(x, 1220)
        ctx.line_to(x + 22, 1250); ctx.line_to(x + 22, 1430); ctx.close_path()
        doldur(ctx, hx('#E9C46A'), K, 4)
    # ayçiçekleri
    for x, h in ((120, 380), (230, 440), (960, 400)):
        cizgi(ctx, [(x, 1440), (x, 1440 - h)], hx('#2D6A4F'), 10)
        for i in range(12):
            a = i * TAU / 12
            elips(ctx, x + math.cos(a) * 46, 1440 - h + math.sin(a) * 46, 26, 12, a)
            doldur(ctx, hx('#FFD23F'), K, 3)
        ctx.arc(x, 1440 - h, 34, 0, TAU)
        doldur(ctx, hx('#6F4518'), K, 4)
    # sebze tarlası
    for x in range(320, 900, 110):
        elips(ctx, x, 1700, 50, 20)
        renk(ctx, hx('#9C6644'))
        ctx.fill()
        for a in (-0.5, 0, 0.5):
            elips(ctx, x + math.sin(a) * 24, 1660, 10, 30, a)
            doldur(ctx, hx('#52B788'), hx('#2D6A4F'), 3)
    cimenler(ctx, 1450, 1900, 50, tohum=18)


MEKANLAR = {
    'orman_acikligi': dict(arka=orman_acikligi_arka, canli=orman_acikligi_canli),
    'cayir': dict(arka=cayir_arka, canli=cayir_canli),
    'agac_ev': dict(arka=agac_ev_arka, canli=orman_acikligi_canli),
    'dere_koprusu': dict(arka=dere_koprusu_arka, canli=dere_koprusu_canli, on=dere_koprusu_on),
    'tepe': dict(arka=tepe_arka, canli=None),
    'gun_batimi': dict(arka=gun_batimi_arka, canli=None),
    'karli_ev': dict(arka=karli_ev_arka, canli=karli_ev_canli),
    'kizak_yokusu': dict(arka=kizak_yokusu_arka, canli=kar_yagisi_canli),
    'donmus_golet': dict(arka=donmus_golet_arka, canli=kar_yagisi_canli),
    'somine_odasi': dict(arka=somine_odasi_arka, canli=somine_odasi_canli),
    'mutfak': dict(arka=mutfak_arka, canli=None),
    'sahil': dict(arka=sahil_arka, canli=sahil_canli),
    'gece_bahce': dict(arka=gece_bahce_arka, canli=gece_bahce_canli),
    'bahce': dict(arka=bahce_arka, canli=orman_acikligi_canli),
}

# Tonlar "çarpma" (multiply) ile uygulanır: beyaz = değişmez
# (üst renk, alt renk, parıltı rengi) – üstten alta gradyan
TONLAR = {
    'aksam': (hx('#FFE2CC'), hx('#FFD0A8'), hx('#FFB347')),
    'gece': (hx('#B4BEE8'), hx('#98A4D4'), None),
    'sabah': (hx('#FFE8D0'), hx('#FFF6EA'), hx('#FFF1C1')),
}
