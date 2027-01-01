"""Kare çizimi ve video kodlama."""
import math
import subprocess
import sys
import time
import cairocffi as cairo
from .cizim import W, H, hx, yazi, renk, ease_io, ease_out, kenet, dikey_gradyan
from .mekanlar import MEKANLAR, TONLAR
from .karakterler import CIZICILER as KARAKTER_CIZ
from . import esyalar, efektler

FPS = 30
GECIS = 0.45          # iris kapanma/açılma süresi (sn)
ACILIS = (0.35, 2.7)  # açılış yazısının görünür olduğu aralık
FONT = 'DejaVu Sans Bold'


class Cizer:
    def __init__(self, bolum, olcek=1.0):
        self.bolum = bolum
        self.olcek = olcek
        self.w, self.h = int(W * olcek), int(H * olcek)
        self.yuzey = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.w, self.h)
        self.ctx = cairo.Context(self.yuzey)
        self._arka = {}

    def _arka_plan(self, sahne):
        if sahne.indeks not in self._arka:
            y = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            c = cairo.Context(y)
            from . import mekanlar
            mekanlar.GOK_TONU['ton'] = sahne.ton
            try:
                MEKANLAR[sahne.mekan]['arka'](c)
            finally:
                mekanlar.GOK_TONU['ton'] = None
            self._arka[sahne.indeks] = y
        return self._arka[sahne.indeks]

    # ------------------------------------------------------------------
    def kare(self, t, yazilar=True, gecisler=True):
        ctx = self.ctx
        b = self.bolum
        s, lt = b.sahne_bul(t)
        ctx.save()
        ctx.scale(self.olcek, self.olcek)

        # kamera
        o, mx, my, sx, sy = s.kamera_durum(lt)
        ctx.save()
        if o != 1.0 or sx or sy:
            yw, yh = W / 2 / o, H / 2 / o
            mx = min(max(mx, yw), W - yw)
            my = min(max(my, yh), H - yh)
            ctx.translate(W / 2 + sx, H / 2 + sy)
            ctx.scale(o, o)
            ctx.translate(-mx, -my)

        ctx.set_source_surface(self._arka_plan(s), 0, 0)
        ctx.paint()
        m = MEKANLAR[s.mekan]
        if m.get('canli'):
            m['canli'](ctx, t)

        # oyuncular
        durumlar = []
        for ad, oy in s.oyuncular.items():
            d = oy.durum(lt)
            if not d.get('gorunur', True):
                continue
            katman = s.katman.get(ad, 'normal')
            sira = {'arka': 0, 'normal': 1, 'on': 2}.get(katman, 1)
            anahtar = float(oy.bas.get('z', d['y']))
            p = oy._parca(lt)
            if p.tur == 'bag' and lt < p.t1:
                hedef = s.oyuncular[p.hedef]
                anahtar = hedef.konum(lt)[1] + (0.5 if p.nokta == 'el' else 0.6)
                sira = max(sira, {'arka': 0, 'normal': 1, 'on': 2}.get(s.katman.get(p.hedef, 'normal'), 1))
                # eşya üstündeki eşya (ör. kovadaki çiçek): taşıyan eşyanın zincirini izle,
                # onun hemen arkasına çiz (taşıyan bir karakterin elindeyse karakterin önüne)
                derinlik = 0
                while not hedef.karakter and derinlik < 5:
                    hp = hedef._parca(lt)
                    if hp.tur == 'bag' and lt < hp.t1:
                        ust = s.oyuncular[hp.hedef]
                        anahtar = ust.konum(lt)[1] + (0.5 if hp.nokta == 'el' else 0.6) - 0.01 * (derinlik + 1)
                        sira = max(sira, {'arka': 0, 'normal': 1, 'on': 2}.get(s.katman.get(hp.hedef, 'normal'), 1))
                        hedef = ust
                    else:
                        if derinlik == 0:
                            anahtar = float(hedef.bas.get('z', hedef.konum(lt)[1])) - 0.01
                        break
                    derinlik += 1
            durumlar.append((sira, anahtar, ad, oy, d))
        durumlar.sort(key=lambda r: (r[0], r[1]))
        karakterler = {ad: d for (_, _, ad, oy, d) in durumlar if oy.karakter}
        for (_, _, ad, oy, d) in durumlar:
            if oy.karakter:
                d['bak'] = self._bakis(s, oy, d, karakterler, lt)
                if d['poz'] in ('kay', 'kos') or (d['poz'] == 'uc' and self._hizli(oy, lt)):
                    efektler.hiz_cizgileri(ctx, d['x'], d['y'], d['yon'], t,
                                           d['olcek'] * (1 if oy.tur == 'tombik' else 0.5))
                KARAKTER_CIZ[oy.tur](ctx, d)
            else:
                esyalar.ciz(ctx, d)
                p = oy._parca(lt)
                if p.tur == 'bag' and lt < p.t1 and p.nokta == 'el' and p.hedef in karakterler:
                    tasiyan = s.oyuncular[p.hedef]
                    KARAKTER_CIZ[tasiyan.tur](ctx, karakterler[p.hedef], sadece_kollar=True)

        if m.get('on'):
            m['on'](ctx, t)
        for e in s.efektler:
            efektler.ciz(ctx, e, lt, s)
        efektler.hava(ctx, s.hava, t, b.tohum + s.indeks)
        if s.ton:
            ust, alt, parilti = TONLAR[s.ton]
            ctx.save()
            ctx.set_operator(cairo.OPERATOR_MULTIPLY)
            dikey_gradyan(ctx, 0, 0, W, H, [(0, ust), (0.75, alt), (1, alt)])
            ctx.restore()
            if parilti:
                ctx.save()
                ctx.set_operator(cairo.OPERATOR_SCREEN)
                dikey_gradyan(ctx, 0, 0, W, H, [(0, hx('#000000', 0)), (0.5, (*parilti[:3], 0.22)),
                                                (0.8, hx('#000000', 0))])
                ctx.restore()
        ctx.restore()

        # iris geçişleri
        if gecisler:
            rmax = math.hypot(W, H)
            if s.gecis == 'iris' or s.indeks == 0:
                if lt < GECIS:
                    cx, cy = s.iris_merkezi(0.0)
                    efektler.iris(ctx, cx, cy, rmax * ease_io(lt / GECIS))
            if s.gecis == 'iris' and lt > s.sure - GECIS:
                cx, cy = s.iris_merkezi(s.sure - 0.01)
                k = (s.sure - lt) / GECIS
                efektler.iris(ctx, cx, cy, rmax * ease_io(k) * (1 if k > 0.04 else 0))

        # açılış yazısı
        if yazilar and b.veri.get('acilis_yazisi', True) and ACILIS[0] <= t <= ACILIS[1]:
            k = min((t - ACILIS[0]) / 0.35, (ACILIS[1] - t) / 0.4, 1.0)
            self.baslik_yazisi(ctx, b.baslik, kenet(k), ust=250)
        ctx.restore()
        return self.yuzey

    def baslik_yazisi(self, ctx, baslik, alfa=1.0, ust=250, buyuk=1.0):
        sc = 0.85 + 0.15 * ease_out(alfa)
        ctx.save()
        ctx.translate(W / 2, ust)
        ctx.scale(sc, sc)
        yazi(ctx, 'Pıtır & Tombik', 0, 0, 74 * buyuk, hx('#FFFFFF', alfa), hx('#3B2314', alfa), 12 * buyuk,
             font=FONT)
        boy = 118 * buyuk
        satirlar = _sar(ctx, baslik, boy, 990)
        for i, satir in enumerate(satirlar):
            yazi(ctx, satir, 0, 30 * buyuk + boy * (i + 1) * 1.02, _uygun_boy(ctx, satir, boy, 1000),
                 hx('#FFE14A', alfa), hx('#3B2314', alfa), 18 * buyuk, font=FONT)
        ctx.restore()

    def _hizli(self, oy, lt):
        p = oy._parca(lt)
        if p.tur != 'hareket' or lt >= p.t1:
            return False
        p0, p1 = oy._uclar(p)
        return math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / max(p.t1 - p.t0, 0.01) > 500

    def _bakis(self, s, oy, d, karakterler, lt):
        hedef = d.get('bak_hedef')
        if hedef in ('ileri', None) and hedef is not None:
            return (0.5, 0.0)
        hx_ = hy_ = None
        if isinstance(hedef, str) and hedef in s.oyuncular:
            o2 = s.oyuncular[hedef]
            hx_, hy_ = o2.bas_konum(lt) if o2.karakter else o2.konum(lt)
            if not o2.karakter:
                hy_ -= 80
        elif hedef == 'yukari':
            return (0.2, -1.0)
        elif hedef == 'asagi':
            return (0.3, 1.0)
        elif isinstance(hedef, (list, tuple)):
            hx_, hy_ = hedef
        else:
            digerleri = [a for a in karakterler if a != oy.ad]
            if not digerleri:
                return (0.5, 0.0)
            hx_, hy_ = s.oyuncular[digerleri[0]].bas_konum(lt)
        bx, by = oy.bas_konum(lt)
        dx, dy = (hx_ - bx) * d['yon'], hy_ - by
        n = math.hypot(dx, dy) or 1
        return (dx / n, dy / n * 0.8)


def _uygun_boy(ctx, metin, boy, genislik):
    from .cizim import yazi_genislik
    w = yazi_genislik(ctx, metin, boy, FONT)
    return boy if w <= genislik else boy * genislik / w


def _sar(ctx, metin, boy, genislik):
    from .cizim import yazi_genislik
    kelimeler = metin.split()
    if yazi_genislik(ctx, metin, boy, FONT) <= genislik or len(kelimeler) == 1:
        return [metin]
    satirlar, cur = [], ''
    for k in kelimeler:
        dene = (cur + ' ' + k).strip()
        if yazi_genislik(ctx, dene, boy, FONT) <= genislik or not cur:
            cur = dene
        else:
            satirlar.append(cur)
            cur = k
    satirlar.append(cur)
    return satirlar


def video_yaz(bolum, yol, ses_yolu, olcek=1.0, ilerleme=True, crf=20):
    cz = Cizer(bolum, olcek)
    n = int(round(bolum.sure * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error',
           '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{cz.w}x{cz.h}', '-r', str(FPS), '-i', '-',
           '-i', str(ses_yolu),
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(yol)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    bas = time.time()
    for i in range(n):
        y = cz.kare(i / FPS)
        y.flush()
        p.stdin.write(bytes(y.get_data()))
        if ilerleme and (i % 60 == 0 or i == n - 1):
            gecen = time.time() - bas
            sys.stderr.write(f'\r  kare {i + 1}/{n}  ({(i + 1) / max(gecen, 1e-3):.1f} kare/sn)')
            sys.stderr.flush()
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError('ffmpeg başarısız oldu')
    if ilerleme:
        sys.stderr.write('\n')
