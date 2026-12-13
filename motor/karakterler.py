"""Tombik (ayı) ve Pıtır (kuş) çizimleri – "Bal Kavanozu" bölümündeki tasarıma göre.

Tombik önden görünür (tombul armut gövde, boncuk gözler, patilerde açık yastıklar).
Pıtır yandan görünür (yuvarlak mavi gövde, tek göz, krem göğüs, küçük sarı tepe tüyü).
Her karakter yerel koordinatta, ayak tabanı (0,0) olacak ve sağa bakacak şekilde çizilir.
Durum sözlüğü (d) zaman.py tarafından üretilir.
"""
import math
import cairocffi as cairo
from .cizim import hx, elips, doldur, cizgi, kapsul, renk, TAU

KONTUR = hx('#3B2314')
POS = hx('#E26D6D', 0.45)          # yanak allığı

# --- Tombik renkleri ---
T_KURK_ACIK = hx('#A56A3C')
T_KURK = hx('#8A5530')
T_KURK_KOYU = hx('#6B3F22')
T_ACIK = hx('#E3B98A')
T_BURUN = hx('#2B1A10')
ATKI = hx('#D93A3A')
ATKI_KOYU = hx('#A82424')
ATKI_CIZGI = hx('#F3DFC1')
DIL = hx('#FF7088')
AGIZ_IC = hx('#4A1A16')
GOZYASI = hx('#8FD3FF', 0.85)

# --- Pıtır renkleri ---
P_MAVI_ACIK = hx('#7CC0FF')
P_MAVI = hx('#3A8BEA')
P_MAVI_KOYU = hx('#2457B8')
P_SARI = hx('#FFC21A')
P_KREM = hx('#FFF5E1')
P_TURUNCU = hx('#FFA41B')

# Efekt bağlama noktaları (ölçek 1, sağa bakarken)
BAS_NOKTASI = {'tombik': (8, -345), 'pitir': (24, -92)}


def _kurk(cx, cy, r, acik, koyu):
    g = cairo.RadialGradient(cx - r * 0.3, cy - r * 0.35, r * 0.1, cx, cy, r * 1.1)
    g.add_color_stop_rgba(0, *acik)
    g.add_color_stop_rgba(1, *koyu)
    return g


def _doldur_desen(ctx, desen, kontur=KONTUR, kal=6):
    ctx.set_source(desen)
    ctx.fill_preserve()
    ctx.set_line_width(kal)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    renk(ctx, kontur)
    ctx.stroke()


# ================================================================ Tombik
def _tombik_kol_hedefleri(d, poz, t, faz):
    """(sol pati, sağ pati) yerel koordinatları. Sağ = yüzün döndüğü taraf."""
    dinlen = ((-128, -122), (128, -122))
    if d.get('tasiyor'):
        return (-74, -150), (74, -150)
    if poz == 'yuru':
        s = math.sin(faz) * 14
        return (-130, -122 + s), (130, -122 - s)
    if poz == 'kos':
        s = math.sin(faz) * 32
        return (-155, -175 + s), (155, -175 - s)
    if poz == 'salla':
        a = math.sin(t * 12) * 28
        return dinlen[0], (172 + a * 0.4, -350 + abs(a) * 0.3)
    if poz == 'sevin':
        a = math.sin(t * 14) * 18
        return (-165 - a * 0.3, -385 + a), (165 + a * 0.3, -385 - a)
    if poz == 'saril':
        return (-190, -240), (190, -240)
    if poz in ('zipla', 'dus'):
        return (-175, -335), (175, -335)
    if poz == 'kay':
        return (-195, -255), (195, -255)
    if poz == 'titre':
        return (-70, -262), (70, -262)
    if poz == 'otur':
        return (-118, -112), (118, -112)
    return dinlen


def _tombik_kollar(ctx, d, poz, t, faz):
    sol, sag = _tombik_kol_hedefleri(d, poz, t, faz)
    for omuz, pati in (((-112, -228), sol), ((112, -228), sag)):
        kapsul(ctx, omuz[0], omuz[1], pati[0], pati[1], 31, T_KURK, KONTUR, 5.5)
        ctx.arc(pati[0], pati[1], 35, 0, TAU)
        doldur(ctx, T_KURK, KONTUR, 5.5)
        ctx.arc(pati[0], pati[1] + 4, 18, 0, TAU)
        doldur(ctx, T_ACIK)


def _tombik_donusum(ctx, d):
    s = d.get('olcek', 1.0)
    ctx.translate(d['x'], d['y'])
    ctx.scale(s * d.get('yon', 1), s)
    ctx.rotate(d.get('egim', 0.0))
    ez = d.get('ezil', 0.0)
    ctx.scale(1 + ez * 0.45, 1 - ez)


def _tombik_govde_kaydir(poz, t, faz):
    bob = 0.0
    if poz == 'yuru':
        bob = -abs(math.sin(faz)) * 10
    elif poz == 'kos':
        bob = -abs(math.sin(faz)) * 18
    nefes = math.sin(t * 2.4) * 3 if poz in ('dur', 'otur', 'uyu', 'saril') else 0
    return bob + nefes * 0.5 + (16 if poz == 'otur' else 0)


def tombik(ctx, d, sadece_kollar=False):
    t = d.get('t', 0.0)
    poz = d.get('poz', 'dur')
    faz = d.get('faz', 0.0)
    ifade = d.get('ifade', 'mutlu')

    ctx.save()
    if not sadece_kollar and abs(d.get('egim', 0)) < 0.3:
        s = d.get('olcek', 1.0)
        elips(ctx, d['x'], d['y'] + 2, 150 * s, 20 * s)
        renk(ctx, hx('#1E3A14', 0.16))
        ctx.fill()
    _tombik_donusum(ctx, d)
    kay = _tombik_govde_kaydir(poz, t, faz)

    if sadece_kollar:
        ctx.translate(0, kay)
        _tombik_kollar(ctx, d, poz, t, faz)
        ctx.restore()
        return

    # ayaklar
    if poz in ('yuru', 'kos'):
        h = 18 if poz == 'yuru' else 30
        kalk = (max(0, math.sin(faz)) * h, max(0, -math.sin(faz)) * h)
    else:
        kalk = (0, 0)
    disa = 0.3 if poz == 'otur' else 0.12
    for i, sx in enumerate((-1, 1)):
        ctx.save()
        ctx.translate(sx * (84 if poz != 'otur' else 98), -24 - kalk[i])
        ctx.rotate(sx * disa)
        elips(ctx, 0, 0, 56, 32)
        doldur(ctx, T_KURK, KONTUR, 5.5)
        elips(ctx, 0, 5, 32, 17)
        doldur(ctx, T_ACIK)
        ctx.restore()

    ctx.translate(0, kay)

    # gövde
    elips(ctx, 0, -168, 152, 150)
    _doldur_desen(ctx, _kurk(0, -168, 152, T_KURK_ACIK, T_KURK_KOYU))
    elips(ctx, 0, -128, 108, 104)
    g = cairo.RadialGradient(0, -150, 10, 0, -128, 115)
    g.add_color_stop_rgba(0, *hx('#EDC9A0'))
    g.add_color_stop_rgba(1, *hx('#D9AA78'))
    ctx.set_source(g)
    ctx.fill()

    # atkı (boyun bandı)
    elips(ctx, 0, -262, 122, 34)
    doldur(ctx, ATKI, KONTUR, 5)
    ctx.save()
    elips(ctx, 0, -262, 122, 34)
    ctx.clip()
    for sx in range(-130, 140, 26):
        cizgi(ctx, [(sx, -300), (sx + 12, -225)], ATKI_KOYU, 3)
    ctx.restore()

    # atkı ucu (sağ önden sarkar, koşarken arkaya uçuşur)
    hiz = {'yuru': 0.2, 'kos': 0.8, 'kay': 1.0, 'zipla': 0.5, 'dus': 0.6}.get(poz, 0.0)
    _atki_ucu(ctx, 58, -248, t, hiz)

    # kollar (taşıyorsa render eşyanın önüne tekrar çizer)
    _tombik_kollar(ctx, d, poz, t, faz)

    # baş
    ctx.save()
    ctx.translate(0, -345)
    ctx.rotate(d.get('bas_egim', 0.0) + (math.sin(t * 30) * 0.04 if poz == 'titre' else 0))
    for ex in (-90, 90):
        ctx.arc(ex, -84, 44, 0, TAU)
        doldur(ctx, T_KURK, KONTUR, 6)
        ctx.arc(ex * 1.04, -88, 25, 0, TAU)
        doldur(ctx, T_ACIK)
    elips(ctx, 0, 0, 120, 110)
    _doldur_desen(ctx, _kurk(0, 0, 120, T_KURK_ACIK, T_KURK))
    fx = 8   # yüz hafifçe yöne döner
    if ifade == 'zorlan':
        elips(ctx, fx, 5, 112, 100)
        renk(ctx, hx('#E04040', 0.28))
        ctx.fill()
    bl = 1.35 if ifade in ('sevgi', 'utangac', 'zorlan') else 1.0
    for cx in (-80, 80):
        elips(ctx, cx + fx, 28, 27 * bl, 17 * bl)
        renk(ctx, POS)
        ctx.fill()
    elips(ctx, fx, 42, 60, 46)
    doldur(ctx, T_ACIK, KONTUR, 4)
    bak = d.get('bak', (0.0, 0.0))
    for gx in (-48, 48):
        _ayi_goz(ctx, gx + fx, -18, ifade, d.get('kirp', False), bak, gx > 0)
    _ayi_kas(ctx, fx, ifade)
    if ifade == 'uzgun':
        for gx in (-48, 48):
            ctx.move_to(gx + fx - 7, 2)
            ctx.line_to(gx + fx - 9, 70)
            ctx.line_to(gx + fx + 5, 70)
            ctx.line_to(gx + fx + 7, 2)
            ctx.close_path()
            renk(ctx, GOZYASI)
            ctx.fill()
    elips(ctx, fx, 20, 24, 16)
    renk(ctx, T_BURUN)
    ctx.fill()
    elips(ctx, fx - 2, 14, 9, 4.5)
    renk(ctx, hx('#9E9E9E'))
    ctx.fill()
    _ayi_agiz(ctx, fx, 40, ifade, t)
    ctx.restore()
    ctx.restore()


def _atki_ucu(ctx, x, y, t, hiz):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.12 - hiz * 1.1 + math.sin(t * 8) * (0.05 + 0.12 * hiz))
    L = 112
    ctx.move_to(-17, 0)
    ctx.line_to(17, 0)
    ctx.line_to(21, L)
    ctx.line_to(-13, L)
    ctx.close_path()
    doldur(ctx, ATKI, KONTUR, 5)
    for yy in (26, 54, 82):
        ctx.move_to(-17 + yy * 0.04, yy)
        ctx.line_to(18 + yy * 0.03, yy)
        ctx.line_to(18 + yy * 0.03, yy + 11)
        ctx.line_to(-17 + yy * 0.04, yy + 11)
        ctx.close_path()
        renk(ctx, ATKI_CIZGI)
        ctx.fill()
    for i in range(5):
        px = -10 + i * 7.5
        cizgi(ctx, [(px, L + 2), (px + 1, L + 20)], ATKI, 4.5)
    ctx.restore()


def _ayi_goz(ctx, x, y, ifade, kirp, bak, sag):
    bx, by = bak
    if kirp or ifade in ('uyu', 'ufle'):
        ctx.new_path()
        ctx.arc(x, y - 4, 17, 0.15 * math.pi, 0.85 * math.pi)
        ctx.set_line_width(6)
        renk(ctx, KONTUR)
        ctx.stroke()
        return
    if ifade in ('gulme', 'sevin', 'sevgi'):
        cizgi(ctx, [(x - 18, y + 6), (x, y - 12), (x + 18, y + 6)], KONTUR, 7)
        return
    if ifade == 'zorlan':
        dd = -1 if sag else 1
        cizgi(ctx, [(x - dd * 16, y - 14), (x + dd * 12, y), (x - dd * 16, y + 14)], KONTUR, 7)
        return
    if ifade in ('sasirmis', 'korkmus'):
        ctx.arc(x, y, 31, 0, TAU)
        doldur(ctx, hx('#FFFFFF'), KONTUR, 5)
        px, py = x + bx * 9, y + by * 9
        ctx.arc(px, py, 13 if ifade == 'sasirmis' else 9, 0, TAU)
        renk(ctx, hx('#1A1A1A'))
        ctx.fill()
        ctx.arc(px + 4, py - 5, 4, 0, TAU)
        renk(ctx, hx('#FFFFFF'))
        ctx.fill()
        return
    px, py = x + bx * 4, y + by * 4
    ctx.arc(px, py, 21, 0, TAU)
    renk(ctx, hx('#17100C'))
    ctx.fill()
    ctx.arc(px + 7, py - 7, 7, 0, TAU)
    renk(ctx, hx('#FFFFFF'))
    ctx.fill()
    ctx.arc(px - 6, py + 6, 3, 0, TAU)
    ctx.fill()


def _ayi_kas(ctx, fx, ifade):
    for sx in (-1, 1):
        x = sx * 48 + fx
        y = -50
        if ifade == 'uzgun':
            p = [(x + sx * 18, y + 6), (x - sx * 14, y - 8)]
        elif ifade in ('kizgin', 'kararli'):
            dd = 10 if ifade == 'kizgin' else 5
            p = [(x + sx * 18, y - dd), (x - sx * 14, y + dd * 0.6)]
        elif ifade in ('sasirmis', 'korkmus'):
            p = [(x - 16, y - 8), (x, y - 16), (x + 16, y - 8)]
        else:
            continue
        cizgi(ctx, p, KONTUR, 6)


def _ayi_agiz(ctx, x, y, ifade, t):
    if ifade in ('mutlu', 'utangac', 'sevgi'):
        elips(ctx, x, y + 14, 9, 9)
        renk(ctx, DIL)
        ctx.fill()
        for sx in (-1, 1):
            ctx.new_path()
            ctx.arc(x + sx * 11, y, 11, 0.05 * math.pi, 0.95 * math.pi)
            ctx.set_line_width(4.5)
            renk(ctx, KONTUR)
            ctx.stroke()
    elif ifade == 'kararli':
        ctx.new_path()
        ctx.arc(x, y - 6, 16, 0.25 * math.pi, 0.75 * math.pi)
        ctx.set_line_width(5)
        renk(ctx, KONTUR)
        ctx.stroke()
    elif ifade in ('gulme', 'sevin'):
        ctx.move_to(x - 24, y - 2)
        ctx.curve_to(x - 20, y + 36, x + 20, y + 36, x + 24, y - 2)
        ctx.close_path()
        doldur(ctx, AGIZ_IC, KONTUR, 4.5)
        elips(ctx, x, y + 18, 12, 7)
        renk(ctx, DIL)
        ctx.fill()
    elif ifade in ('sasirmis', 'korkmus'):
        elips(ctx, x, y + 10, 20, 24)
        doldur(ctx, AGIZ_IC, KONTUR, 5)
        elips(ctx, x, y + 22, 12, 8)
        renk(ctx, DIL)
        ctx.fill()
    elif ifade == 'ufle':
        elips(ctx, x + 6, y + 6, 9, 9)
        doldur(ctx, AGIZ_IC, KONTUR, 4)
    elif ifade in ('uzgun', 'kizgin'):
        ctx.new_path()
        ctx.arc(x, y + 18, 14, 1.2 * math.pi, 1.8 * math.pi)
        ctx.set_line_width(5)
        renk(ctx, KONTUR)
        ctx.stroke()
    elif ifade == 'zorlan':
        cizgi(ctx, [(x - 20, y + 8), (x - 10, y), (x, y + 8), (x + 10, y), (x + 20, y + 8)], KONTUR, 4.5)
    elif ifade == 'uyu':
        elips(ctx, x, y + 6, 6, 4 + 2 * math.sin(t * 2))
        renk(ctx, AGIZ_IC)
        ctx.fill()
    else:
        cizgi(ctx, [(x - 12, y + 4), (x + 12, y + 4)], KONTUR, 5)


# ================================================================ Pıtır
def _pitir_kanat(ctx, aci):
    ctx.save()
    ctx.translate(2, -76)
    ctx.rotate(aci)
    elips(ctx, -28, 6, 34, 19, 0.12)
    doldur(ctx, P_MAVI_KOYU, KONTUR, 4.5)
    for k in (0, 1, 2):
        cizgi(ctx, [(-50 + k * 13, 6 + k * 2), (-40 + k * 13, 12 + k * 2)], hx('#5B8FE0'), 3.5)
    ctx.restore()


def pitir(ctx, d, sadece_kollar=False):
    if sadece_kollar:
        return
    t = d.get('t', 0.0)
    poz = d.get('poz', 'dur')
    faz = d.get('faz', 0.0)
    ifade = d.get('ifade', 'mutlu')
    s = d.get('olcek', 1.0)
    ucuyor = poz == 'uc'

    ctx.save()
    if not ucuyor and abs(d.get('egim', 0)) < 0.3 and poz != 'otur':
        elips(ctx, d['x'], d['y'] + 1, 50 * s, 9 * s)
        renk(ctx, hx('#1E3A14', 0.16))
        ctx.fill()
    ctx.translate(d['x'], d['y'])
    ctx.scale(s * d.get('yon', 1), s)
    ctx.rotate(d.get('egim', 0.0))
    ez = d.get('ezil', 0.0)
    ctx.scale(1 + ez * 0.45, 1 - ez)

    hop = 0.0
    if poz in ('yuru', 'kos'):
        hop = -abs(math.sin(faz)) * (16 if poz == 'yuru' else 24)
    nefes = math.sin(t * 3.2) * 2.5 if poz in ('dur', 'uyu', 'otur', 'saril') else 0

    if not ucuyor and poz != 'otur':
        for lx in (-10, 12):
            y0 = min(hop, 0) * 0.3
            cizgi(ctx, [(lx, -18 + hop), (lx + 2, y0)], P_TURUNCU, 5)
            cizgi(ctx, [(lx - 8, y0), (lx + 12, y0)], P_TURUNCU, 4.5)
    elif ucuyor:
        for lx in (-10, 8):
            cizgi(ctx, [(lx, -16), (lx - 10, -6)], P_TURUNCU, 4.5)

    ctx.translate(0, hop + nefes * 0.5 + (12 if poz == 'otur' else 0))

    # kanat açısı (0 = gövdeye yapışık, eksi = yukarı kalkık)
    kanat = 0.0
    if ucuyor:
        kanat = 0.5 + math.sin(t * 26) * 0.8
    elif poz == 'salla':
        kanat = 1.4 + math.sin(t * 12) * 0.35
    elif poz == 'sevin':
        kanat = 1.1 + math.sin(t * 20) * 0.55
    elif poz in ('saril', 'tasi') or d.get('tasiyor'):
        kanat = 1.5
    elif poz == 'zipla':
        kanat = 0.9
    elif poz in ('yuru', 'kos'):
        kanat = math.sin(faz * 2) * 0.12

    # kuyruk (tek sivri tüy)
    ctx.save()
    ctx.translate(-56, -86)
    ctx.rotate(math.sin(t * 5) * 0.08)
    ctx.move_to(4, -12)
    ctx.line_to(-46, -40)
    ctx.line_to(-30, -4)
    ctx.line_to(4, 14)
    ctx.close_path()
    doldur(ctx, P_MAVI, KONTUR, 4.5)
    ctx.restore()

    # tepe tüyü
    ctx.save()
    ctx.translate(10, -132)
    ctx.rotate(0.15 + math.sin(t * 6) * 0.08)
    ctx.move_to(0, 4)
    ctx.curve_to(-4, -10, -2, -22, 4, -28)
    ctx.set_line_width(7)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    renk(ctx, P_SARI)
    ctx.stroke()
    ctx.arc(6, -30, 6, 0, TAU)
    renk(ctx, P_SARI)
    ctx.fill()
    ctx.restore()

    # gövde
    elips(ctx, 0, -78, 66, 62)
    g = cairo.RadialGradient(-18, -108, 8, 0, -78, 78)
    g.add_color_stop_rgba(0, *P_MAVI_ACIK)
    g.add_color_stop_rgba(1, *P_MAVI)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    elips(ctx, 26, -38, 58, 46)
    renk(ctx, P_KREM)
    ctx.fill()
    ctx.restore()
    elips(ctx, 0, -78, 66, 62)
    ctx.set_line_width(5)
    renk(ctx, KONTUR)
    ctx.stroke()

    bl = 1.35 if ifade in ('sevgi', 'utangac') else 1.0
    elips(ctx, 42, -70, 13 * bl, 8 * bl)
    renk(ctx, hx('#FF8FA3', 0.6))
    ctx.fill()

    _kus_goz(ctx, 30, -94, ifade, d.get('kirp', False), d.get('bak', (0.0, 0.0)))

    acik = ifade in ('gulme', 'sevin', 'sasirmis', 'korkmus')
    if acik:
        ctx.move_to(58, -88); ctx.line_to(84, -84); ctx.line_to(60, -79); ctx.close_path()
        doldur(ctx, P_TURUNCU, KONTUR, 3.5)
        ctx.move_to(60, -75); ctx.line_to(78, -68); ctx.line_to(58, -66); ctx.close_path()
        doldur(ctx, hx('#E68A00'), KONTUR, 3.5)
    elif ifade == 'ufle':
        elips(ctx, 68, -78, 10, 8)
        doldur(ctx, P_TURUNCU, KONTUR, 3.5)
    else:
        ctx.move_to(58, -86); ctx.line_to(84, -78); ctx.line_to(58, -70); ctx.close_path()
        doldur(ctx, P_TURUNCU, KONTUR, 3.5)

    _pitir_kanat(ctx, kanat)
    ctx.restore()


def _kus_goz(ctx, x, y, ifade, kirp, bak):
    bx, by = bak
    if kirp or ifade in ('uyu', 'ufle'):
        ctx.new_path()
        ctx.arc(x, y - 3, 12, 0.15 * math.pi, 0.85 * math.pi)
        ctx.set_line_width(5)
        renk(ctx, KONTUR)
        ctx.stroke()
        return
    if ifade in ('gulme', 'sevin', 'sevgi'):
        cizgi(ctx, [(x - 12, y + 4), (x, y - 9), (x + 12, y + 4)], KONTUR, 5.5)
        return
    if ifade in ('sasirmis', 'korkmus'):
        ctx.arc(x, y, 18, 0, TAU)
        doldur(ctx, hx('#FFFFFF'), KONTUR, 4)
        ctx.arc(x + bx * 5, y + by * 5, 8, 0, TAU)
        renk(ctx, hx('#17100C'))
        ctx.fill()
        return
    px, py = x + bx * 3, y + by * 3
    ctx.arc(px, py, 14, 0, TAU)
    renk(ctx, hx('#17100C'))
    ctx.fill()
    ctx.arc(px + 5, py - 5, 5, 0, TAU)
    renk(ctx, hx('#FFFFFF'))
    ctx.fill()
    ctx.arc(px - 4, py + 5, 2, 0, TAU)
    ctx.fill()
    if ifade in ('uzgun', 'kizgin', 'kararli'):
        if ifade == 'uzgun':
            p = [(x - 16, y - 18), (x + 12, y - 26)]
        else:
            p = [(x - 16, y - 28), (x + 14, y - 18)]
        cizgi(ctx, p, KONTUR, 4.5)
    if ifade == 'uzgun':
        elips(ctx, x - 4, y + 24, 5, 8)
        renk(ctx, GOZYASI)
        ctx.fill()


CIZICILER = {'tombik': tombik, 'pitir': pitir}
