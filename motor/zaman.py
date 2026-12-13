"""Senaryo zaman çizelgesi: olayları okuyup her an için oyuncu durumlarını hesaplar.

Tüm durumlar zamanın saf fonksiyonudur; herhangi bir kare bağımsız çizilebilir.
"""
import math
import random
from .cizim import ease_io, ease_out, ease_in, kenet, lerp
from .karakterler import BAS_NOKTASI

SONSUZ = 1e9
EPS = 1e-4
KARAKTERLER = ('tombik', 'pitir')

# eylem → varsayılan süre
VARSAYILAN_SURE = {
    'yuru': 2.0, 'kos': 1.2, 'kay': 1.0, 'uc': 1.5, 'kon': 1.2, 'zipla': 0.6, 'git': 1.0,
    'dus': 1.6, 'salla': 1.2, 'sevin': 1.5, 'saril': 2.0, 'uyu': 2.0, 'titre': 0.8,
    'ufle': 0.8, 'egil': 1.0, 'firlat': 0.9, 'buyu': 0.5, 'dondur': 0.6, 'tasi': 1.5,
}
HAREKET_EYLEMLERI = {'yuru', 'kos', 'kay', 'uc', 'kon', 'zipla', 'git', 'firlat', 'tasi'}
POZ_EYLEMLERI = {'dus', 'salla', 'sevin', 'saril', 'uyu', 'titre', 'ufle', 'egil'}
ADIM = {'tombik': {'yuru': 70, 'kos': 85}, 'pitir': {'yuru': 30, 'kos': 40}}


class Hata(Exception):
    pass


def _bas_noktasi(d, tur):
    """Karakterin baş merkezinin dünya koordinatı (eğim dahil)."""
    lx, ly = BAS_NOKTASI[tur]
    s = d.get('olcek', 1.0)
    e = d.get('egim', 0.0)
    rx = lx * math.cos(e) - ly * math.sin(e)
    ry = lx * math.sin(e) + ly * math.cos(e)
    return d['x'] + rx * s * d.get('yon', 1), d['y'] + ry * s


class Parca:
    """Konum zaman çizelgesindeki bir parça."""
    def __init__(self, tur, t0, t1=SONSUZ, **kw):
        self.tur, self.t0, self.t1 = tur, t0, t1
        self.__dict__.update(kw)


class Oyuncu:
    def __init__(self, sahne, ad, tur, bas):
        self.sahne = sahne
        self.ad = ad
        self.tur = tur
        self.karakter = tur in KARAKTERLER
        self.bas = dict(bas)
        x, y = bas.get('x', 540), bas.get('y', sahne.zemin)
        self.parcalar = [Parca('sabit', -SONSUZ, p=(x, y))]
        self.pozlar = []        # (t0, t1, poz, params)
        self.ifadeler = []      # (t0, t1, ifade)
        self.yonler = []        # (t, yon)
        self.gorunur = [(-SONSUZ, bas.get('gorunur', True))]
        self.ozellik = []       # (t, anahtar, değer)
        self.olcekler = []      # (t0, t1, s0, s1)
        self.acilar = []        # (t0, t1, a0, a1)
        self.bakislar = []      # (t, hedef)
        self.oturma = []        # (t0, t1)
        self.tohum = sum(ord(c) for c in ad)
        yon = bas.get('yon', 'sag')
        self.yonler.append((-SONSUZ, 1 if yon in ('sag', 1) else -1))
        self._memo = {}

    # -------------------------------------------------- konum
    def _parca(self, t):
        sec = self.parcalar[0]
        for p in self.parcalar:
            if p.t0 <= t:
                sec = p
            else:
                break
        return sec

    def bag_noktasi(self, nokta, t):
        d = self.durum(t)
        s = d.get('olcek', 1.0)
        yon = d.get('yon', 1)
        if self.tur == 'tombik':
            if nokta == 'el':
                lx, ly = (0, -82) if d['poz'] != 'otur' else (0, -66)
            else:   # baş üstü
                lx, ly = (8, -468)
        elif self.tur == 'pitir':
            if nokta == 'el':
                lx, ly = (0, 28) if d['poz'] == 'uc' else (14, -160)
            else:
                lx, ly = (10, -160)
        else:
            lx, ly = (0, -d.get('ust', 150))
        return d['x'] + lx * s * yon, d['y'] + ly * s

    def konum(self, t):
        key = round(t, 5)
        if key in self._memo:
            return self._memo[key]
        p = self._parca(t)
        if p.tur == 'sabit':
            r = p.p
        elif p.tur == 'bag':
            hedef = self.sahne.oyuncular[p.hedef]
            r = hedef.bag_noktasi(p.nokta, min(t, p.t1))
        else:
            r = self._hareket_konum(p, t)
        if len(self._memo) > 4000:
            self._memo.clear()
        self._memo[key] = r
        return r

    def _cozumle(self, spec, t):
        if isinstance(spec, (list, tuple)):
            return (float(spec[0]), float(spec[1]))
        if isinstance(spec, str):          # "tombik.el" / "tombik.bas" / "tombik"
            ad, _, nokta = spec.partition('.')
            o = self.sahne.oyuncular[ad]
            if nokta:
                return o.bag_noktasi(nokta, t)
            return o.konum(t)
        if isinstance(spec, dict):
            o = self.sahne.oyuncular[spec['kim']]
            if spec.get('nokta'):
                x, y = o.bag_noktasi(spec['nokta'], t)
            else:
                x, y = o.konum(t)
            return (x + spec.get('dx', 0), y + spec.get('dy', 0))
        raise Hata(f'{self.ad}: hedef anlaşılamadı: {spec!r}')

    def _uclar(self, p):
        if getattr(p, '_p0', None) is None:
            p._p0 = self.konum(p.t0 - EPS)
        if getattr(p, '_p1', None) is None:
            if p.hedef is None:
                p._p1 = p._p0
            else:
                p._p1 = self._cozumle(p.hedef, p.t1)
                if isinstance(p.hedef, dict) and p.hedef.get('y') is not None:
                    p._p1 = (p._p1[0], p.hedef['y'])
        return p._p0, p._p1

    def _hareket_konum(self, p, t):
        p0, p1 = self._uclar(p)
        k = kenet((t - p.t0) / max(p.t1 - p.t0, EPS))
        if p.eylem in ('yuru', 'kos', 'tasi'):
            e = 0.65 * k + 0.35 * ease_io(k)
        elif p.eylem == 'kay':
            e = ease_out(k)
        elif p.eylem in ('zipla', 'firlat'):
            e = k
        else:
            e = ease_io(k)
        x = lerp(p0[0], p1[0], e)
        y = lerp(p0[1], p1[1], e)
        if p.eylem in ('zipla', 'firlat'):
            y -= 4 * p.yukseklik * k * (1 - k)
        elif p.eylem in ('uc', 'kon') and p.yukseklik:
            y -= math.sin(k * math.pi) * p.yukseklik
        return (x, y)

    # -------------------------------------------------- durum
    def yon(self, t):
        yon = 1
        aday_t = -SONSUZ
        for (tt, y) in self.yonler:
            if tt <= t and tt >= aday_t:
                yon, aday_t = y, tt
        for p in self.parcalar:
            if p.tur == 'hareket' and aday_t <= p.t0 <= t:
                if getattr(p, 'yon', None) is not None:
                    yon, aday_t = p.yon, p.t0
                    continue
                p0, p1 = self._uclar(p)
                dx = p1[0] - p0[0]
                if abs(dx) > 12:
                    y = 1 if dx > 0 else -1
                    if getattr(p, 'geri', False):
                        y = -y
                    yon, aday_t = y, p.t0
        return yon

    def _aktif_poz(self, t):
        sec = None
        for (t0, t1, poz, prm) in self.pozlar:
            if t0 <= t < t1:
                sec = (t0, t1, poz, prm)
        return sec

    def _ifade(self, t):
        ifade = self.bas.get('ifade', 'mutlu')
        en = -SONSUZ
        for (t0, t1, f) in self.ifadeler:
            if t0 <= t < t1 and t0 >= en:
                ifade, en = f, t0
        return ifade

    def gorunur_mu(self, t):
        g = True
        for (tt, v) in self.gorunur:
            if tt <= t:
                g = v
        return g

    def _olcek(self, t):
        s = self.bas.get('olcek', 1.0)
        for (t0, t1, s0, s1) in self.olcekler:
            if t >= t0:
                s = lerp(s0, s1, ease_out((t - t0) / max(t1 - t0, EPS)))
        return s

    def _aci(self, t):
        a = self.bas.get('aci', 0.0)
        for (t0, t1, a0, a1) in self.acilar:
            if t >= t0:
                a = lerp(a0, a1, ease_io((t - t0) / max(t1 - t0, EPS)))
        return a

    def ozellikler(self, t):
        o = {}
        for (tt, k, v) in self.ozellik:
            if tt <= t:
                o[k] = v
        return o

    def tasiyor_mu(self, t):
        for o in self.sahne.oyuncular.values():
            if o is self:
                continue
            p = o._parca(t)
            if p.tur == 'bag' and p.hedef == self.ad and p.nokta == 'el' and t < p.t1:
                return True
        return False

    def durum(self, t):
        x, y = self.konum(t)
        d = {'x': x, 'y': y, 't': self.sahne.t0 + t, 'tur': self.tur, 'ad': self.ad,
             'olcek': self._olcek(t), 'yon': self.yon(t), 'ifade': self._ifade(t),
             'gorunur': self.gorunur_mu(t)}
        if not self.karakter:
            d.update(self.bas)
            d.update(self.ozellikler(t))
            d['x'], d['y'] = x, y
            d['olcek'] = self._olcek(t)
            d['aci'] = self._aci(t)
            d['t'] = self.sahne.t0 + t
            p = self._parca(t)
            if p.tur == 'bag' and t < p.t1:
                d['yon'] = self.sahne.oyuncular[p.hedef].yon(t) * (1 if self.bas.get('yon', 'sag') in ('sag', 1) else -1)
            elif p.tur == 'hareket' and p.eylem == 'firlat' and p.donme:
                k = kenet((t - p.t0) / max(p.t1 - p.t0, EPS))
                d['aci'] = d['aci'] + p.donme * k
            return d

        p = self._parca(t)
        poz = 'dur'
        faz = 0.0
        bagli = p.tur == 'bag' and t < p.t1
        hareketli = p.tur == 'hareket' and t < p.t1
        if hareketli:
            p0, p1 = self._uclar(p)
            mesafe = math.hypot(*(a - b for a, b in zip(self.konum(t), p0)))
            if p.eylem in ('yuru', 'kos', 'tasi'):
                poz = 'kos' if p.eylem == 'kos' else 'yuru'
                faz = mesafe / ADIM[self.tur][poz] * math.pi
            elif p.eylem in ('uc', 'kon'):
                poz = 'uc'
            elif p.eylem == 'kay':
                poz = 'kay'
            elif p.eylem == 'zipla':
                poz = 'zipla'
            elif p.eylem == 'git':
                poz = 'dur'
        else:
            havada = y < self.sahne.zemin - 6
            son_kon = p.tur == 'hareket' and p.eylem == 'kon'
            if self.tur == 'pitir' and havada and not bagli and not son_kon:
                poz = 'uc'
                d['y'] += math.sin((self.sahne.t0 + t) * 3.0 + self.tohum) * 10
        for (t0, t1) in self.oturma:
            if t0 <= t < t1 and not hareketli:
                poz = 'otur'
        aktif = self._aktif_poz(t)
        egim = 0.0
        ezil = 0.0
        bas_egim = 0.0
        if aktif:
            t0, t1, apoz, prm = aktif
            k = (t - t0) / max(t1 - t0, EPS)
            yerel = t - t0
            poz = apoz
            if apoz == 'dus':
                if k < 0.28:
                    egim = 1.35 * ease_in(k / 0.28)
                elif k < 0.7:
                    egim = 1.35 + math.sin((k - 0.28) * 40) * 0.03 * (1 - k)
                else:
                    egim = 1.35 * (1 - ease_out((k - 0.7) / 0.3))
                if self.tur == 'pitir':
                    egim *= 1.0
                if k > 0.85:
                    poz = 'dur'
                d['ifade'] = 'sasirmis' if k < 0.3 else ('uzgun' if k < 0.85 else d['ifade'])
            elif apoz == 'sevin':
                d['y'] -= abs(math.sin(yerel * 9)) * (34 if self.tur == 'tombik' else 26)
                if d['ifade'] in ('mutlu',):
                    d['ifade'] = 'sevin'
            elif apoz == 'saril':
                if d['ifade'] in ('mutlu',):
                    d['ifade'] = 'sevgi'
            elif apoz == 'uyu':
                d['ifade'] = 'uyu'
                bas_egim = 0.12
            elif apoz == 'titre':
                d['x'] += math.sin(yerel * 70) * 6
                if d['ifade'] == 'mutlu':
                    d['ifade'] = 'korkmus'
            elif apoz == 'ufle':
                d['ifade'] = 'ufle'
                ezil = -0.04 * math.sin(kenet(k) * math.pi)
            elif apoz == 'egil':
                bas_egim = 0.25
                egim = 0.18 * math.sin(kenet(k) * math.pi)
        if poz == 'zipla' and hareketli:
            k = kenet((t - p.t0) / max(p.t1 - p.t0, EPS))
            ezil = -0.08 if 0.1 < k < 0.9 else 0.1
        # iniş/kalkış ezilmesi (zıplama sonrası)
        if p.tur == 'hareket' and p.eylem == 'zipla' and p.t1 <= t < p.t1 + 0.15:
            ezil = 0.12 * (1 - (t - p.t1) / 0.15)
        d.update(poz=poz, faz=faz, egim=egim, ezil=ezil, bas_egim=bas_egim,
                 tasiyor=self.tasiyor_mu(t))
        # göz kırpma
        tg = self.sahne.t0 + t + self.tohum * 0.37
        d['kirp'] = (tg % 3.6) < 0.13
        # bakış
        d['bak_hedef'] = None
        for (tt, h) in self.bakislar:
            if tt <= t:
                d['bak_hedef'] = h
        return d

    def bas_konum(self, t):
        return _bas_noktasi(self.durum(t), self.tur)


class Sahne:
    def __init__(self, veri, indeks, t0, tohum):
        self.veri = veri
        self.indeks = indeks
        self.t0 = t0
        self.sure = float(veri['sure'])
        self.mekan = veri['mekan']
        self.zemin = float(veri.get('zemin', 1500))
        self.ton = veri.get('ton')
        self.hava = veri.get('hava')
        self.muzik = veri.get('muzik', 'neseli')
        self.gecis = veri.get('gecis', 'iris')
        self.oyuncular = {}
        self.efektler = []   # dict(t, tur, kim/x,y, sure, tohum, ...)
        self.sesler = []     # (t, ad, kazanc)
        self.kamera = []     # dict(t, tur, ...)
        self.rr = random.Random(tohum * 1000 + indeks)
        for ad, bas in (veri.get('oyuncular') or {}).items():
            if bas is None:
                continue
            self.oyuncular[ad] = Oyuncu(self, ad, ad, bas)
        for e in veri.get('esyalar') or []:
            e = dict(e)
            self.oyuncular[e['id']] = Oyuncu(self, e['id'], e['tur'], e)
        self.katman = {ad: o.bas.get('katman', 'normal') for ad, o in self.oyuncular.items()}
        olaylar = sorted(veri.get('olaylar') or [], key=lambda o: float(o['t']))
        for o in olaylar:
            self._olay(o)
        self._otomatik_sesler()

    # -------------------------------------------------- olay işleme
    def _olay(self, o):
        t = float(o['t'])
        if 'efekt' in o:
            e = dict(o)
            e['tur'] = e.pop('efekt')
            e['t'] = t
            e.setdefault('tohum', self.rr.randint(0, 99999))
            self.efektler.append(e)
            ses = EFEKT_SESI.get(e['tur'])
            if ses and o.get('ses', True):
                self.sesler.append((t, ses, 0.8))
            return
        if 'ses' in o and 'eylem' not in o:
            self.sesler.append((t, o['ses'], float(o.get('kazanc', 1.0))))
            return
        if 'kamera' in o:
            k = dict(o)
            k['tur'] = k.pop('kamera')
            k['t'] = t
            self.kamera.append(k)
            return
        kim = o.get('kim')
        kimler = kim if isinstance(kim, list) else [kim]
        for ad in kimler:
            if ad not in self.oyuncular:
                raise Hata(f"Sahne {self.indeks + 1}: '{ad}' bu sahnede yok (olay t={t})")
            self._eylem(self.oyuncular[ad], dict(o, kim=ad), t)

    def _bagi_kapat(self, oy, t):
        p = oy._parca(t)
        if p.tur == 'bag' and p.t1 > t:
            p.t1 = t
            oy._memo.clear()
            return True
        return False

    def _eylem(self, oy, o, t):
        eylem = o['eylem']
        sure = float(o.get('sure', VARSAYILAN_SURE.get(eylem, 1.0)))
        oy._memo.clear()
        if eylem in HAREKET_EYLEMLERI:
            self._bagi_kapat(oy, t)
            hedef = o.get('hedef')
            if eylem == 'zipla' and hedef is None:
                hedef = None
            yuk = float(o.get('yukseklik', {'zipla': 140, 'firlat': 260, 'uc': 0, 'kon': 0}.get(eylem, 0)))
            yon = o.get('yon')
            yon = None if yon is None else (1 if yon == 'sag' else -1)
            oy.parcalar.append(Parca('hareket', t, t + sure, eylem=eylem, hedef=hedef, yukseklik=yuk,
                                     yon=yon, geri=bool(o.get('geri', False)),
                                     donme=float(o.get('donme', 0.0))))
            oy.parcalar.sort(key=lambda p: p.t0)
            if o.get('ifade'):
                oy.ifadeler.append((t, t + sure if o.get('ifade_sure', True) else SONSUZ, o['ifade']))
            if eylem == 'zipla' and o.get('ses', True):
                self.sesler.append((t, 'boing', 0.7))
            if eylem == 'kay' and o.get('ses', True):
                self.sesler.append((t, 'kayma', 0.6))
            if eylem == 'firlat' and o.get('ses', True):
                self.sesler.append((t, 'swish', 0.7))
            # oturuyorsa kalkar
            for i, (a, b) in enumerate(oy.oturma):
                if a <= t < b:
                    oy.oturma[i] = (a, t)
            return
        if eylem in POZ_EYLEMLERI:
            oy.pozlar.append((t, t + sure, eylem, o))
            if o.get('ifade'):
                oy.ifadeler.append((t, t + sure, o['ifade']))
            if eylem == 'dus':
                if o.get('ses', True):
                    self.sesler.append((t, 'kayis_asagi', 0.7))
                    self.sesler.append((t + sure * 0.28, 'gum', 1.0))
                self.efektler.append(dict(t=t + sure * 0.28, tur='toz', kim=oy.ad, nokta='bas', sure=0.8,
                                          tohum=self.rr.randint(0, 99999)))
                self.efektler.append(dict(t=t + sure * 0.32, tur='yildizlar', kim=oy.ad, sure=sure * 0.6,
                                          tohum=self.rr.randint(0, 99999)))
            elif eylem == 'saril':
                self.efektler.append(dict(t=t + 0.3, tur='kalpler', kim=oy.ad, sure=min(sure, 2.2),
                                          tohum=self.rr.randint(0, 99999)))
                if o.get('ses', True):
                    self.sesler.append((t + 0.2, 'sicak', 0.6))
            elif eylem == 'uyu':
                self.efektler.append(dict(t=t + 0.2, tur='zzz', kim=oy.ad, sure=sure - 0.2,
                                          tohum=self.rr.randint(0, 99999)))
            elif eylem == 'ufle':
                self.efektler.append(dict(t=t + 0.1, tur='ruzgar', kim=oy.ad, sure=sure * 0.8,
                                          tohum=self.rr.randint(0, 99999)))
                if o.get('ses', True):
                    self.sesler.append((t + 0.05, 'ufleme', 0.8))
            elif eylem == 'sevin' and o.get('ses', True):
                self.sesler.append((t, 'yay', 0.5))
            elif eylem == 'titre' and o.get('ses', True):
                self.sesler.append((t, 'titreme', 0.5))
            return
        if eylem == 'ifade':
            sure = float(o['sure']) if 'sure' in o else SONSUZ
            oy.ifadeler.append((t, t + sure, o['ifade']))
            return
        if eylem == 'don':
            yon = o.get('yon')
            if yon is None:
                yon = 'sol' if oy.yon(t) == 1 else 'sag'
            oy.yonler.append((t, 1 if yon == 'sag' else -1))
            return
        if eylem == 'bak':
            oy.bakislar.append((t, o.get('hedef')))
            return
        if eylem == 'otur':
            oy.oturma.append((t, SONSUZ))
            return
        if eylem == 'kalk':
            for i, (a, b) in enumerate(oy.oturma):
                if a <= t < b:
                    oy.oturma[i] = (a, t)
            return
        if eylem in ('al', 'bin'):
            # al: kim=taşıyan, esya=eşya id  |  bin: kim=binen, uzerine=hedef
            if eylem == 'al':
                esya = self.oyuncular[o['esya']]
                self._bagi_kapat(esya, t)
                esya.parcalar.append(Parca('bag', t, SONSUZ, hedef=oy.ad, nokta='el'))
                esya.parcalar.sort(key=lambda p: p.t0)
                esya._memo.clear()
                if o.get('ses', True):
                    self.sesler.append((t, 'pop', 0.5))
            else:
                self._bagi_kapat(oy, t)
                oy.parcalar.append(Parca('bag', t, SONSUZ, hedef=o['uzerine'], nokta='bas'))
                oy.parcalar.sort(key=lambda p: p.t0)
            return
        if eylem in ('birak', 'in'):
            if eylem == 'birak':
                hedefler = [self.oyuncular[o['esya']]] if o.get('esya') else [
                    e for e in self.oyuncular.values()
                    if e._parca(t).tur == 'bag' and e._parca(t).hedef == oy.ad and e._parca(t).nokta == 'el']
            else:
                hedefler = [oy]
            for e in hedefler:
                if not self._bagi_kapat(e, t):
                    continue
                hedef = o.get('hedef')
                if hedef is None:
                    yon = oy.yon(t)
                    x, y = oy.konum(t)
                    hedef = [x + yon * (130 if oy.tur == 'tombik' else 60), self.zemin if eylem == 'birak' else y]
                    if eylem == 'in':
                        hedef = [x + yon * 120, self.zemin]
                e.parcalar.append(Parca('hareket', t, t + float(o.get('sure', 0.35)),
                                        eylem='git' if eylem == 'birak' else 'zipla', hedef=hedef,
                                        yukseklik=60.0 if eylem == 'in' else 0.0, yon=None, geri=False,
                                        donme=0.0))
                e.parcalar.sort(key=lambda p: p.t0)
                e._memo.clear()
            return
        if eylem == 'gizle':
            oy.gorunur.append((t, False))
            return
        if eylem == 'goster':
            oy.gorunur.append((t, True))
            return
        if eylem == 'buyu':
            s0 = oy._olcek(t)
            oy.olcekler.append((t, t + sure, s0, float(o.get('olcek', 1.0))))
            return
        if eylem == 'dondur':
            a0 = oy._aci(t)
            oy.acilar.append((t, t + sure, a0, a0 + math.radians(float(o.get('derece', 360)))))
            return
        if eylem == 'durum':
            for k, v in o.items():
                if k not in ('t', 'kim', 'eylem'):
                    oy.ozellik.append((t, k, v))
            return
        raise Hata(f"Bilinmeyen eylem: '{eylem}' (kim={oy.ad}, t={t})")

    # -------------------------------------------------- otomatik sesler
    def _otomatik_sesler(self):
        for oy in self.oyuncular.values():
            if not oy.karakter:
                continue
            for p in oy.parcalar:
                if p.tur != 'hareket':
                    continue
                if p.eylem in ('yuru', 'kos', 'tasi'):
                    poz = 'kos' if p.eylem == 'kos' else 'yuru'
                    son = -1
                    n = int((p.t1 - p.t0) * 60)
                    for i in range(n + 1):
                        tt = p.t0 + i / 60
                        p0, _ = oy._uclar(p)
                        m = math.hypot(*(a - b for a, b in zip(oy.konum(tt), p0)))
                        adim = int(m / ADIM[oy.tur][poz])
                        if adim != son and i > 0:
                            ad = 'adim' if oy.tur == 'tombik' else 'tip'
                            self.sesler.append((tt, ad, 0.35 if poz == 'yuru' else 0.45))
                        son = adim
                elif p.eylem in ('uc', 'kon'):
                    tt = p.t0
                    while tt < p.t1:
                        self.sesler.append((tt, 'kanat', 0.25))
                        tt += 0.24

    # -------------------------------------------------- kamera
    def kamera_durum(self, t):
        olcek, mx, my = 1.0, 540.0, 960.0
        sx = sy = 0.0
        once = (1.0, 540.0, 960.0)
        for k in self.kamera:
            if k['t'] > t:
                continue
            if k['tur'] == 'salla':
                dt = t - k['t']
                sure = float(k.get('sure', 0.5))
                if dt < sure:
                    a = float(k.get('guc', 18)) * (1 - dt / sure)
                    sx += math.sin(dt * 55) * a
                    sy += math.cos(dt * 47) * a
            elif k['tur'] in ('yakinlas', 'normal'):
                hedef_o = float(k.get('olcek', 1.35)) if k['tur'] == 'yakinlas' else 1.0
                if k['tur'] == 'normal':
                    hx_, hy_ = 540.0, 960.0
                elif 'kim' in k:
                    hx_, hy_ = self.oyuncular[k['kim']].bas_konum(k['t'])
                else:
                    hx_, hy_ = k.get('merkez', [540, 960])
                kk = ease_io((t - k['t']) / float(k.get('sure', 0.6)))
                olcek = lerp(once[0], hedef_o, kk)
                mx = lerp(once[1], hx_, kk)
                my = lerp(once[2], hy_, kk)
                if kk >= 1:
                    once = (hedef_o, hx_, hy_)
                else:
                    once = (olcek, mx, my)
        return olcek, mx, my, sx, sy

    def iris_merkezi(self, t):
        ks = [o for o in self.oyuncular.values() if o.karakter and o.gorunur_mu(t)]
        if not ks:
            return (540, 1100)
        pts = [o.bas_konum(t) for o in ks]
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


EFEKT_SESI = {
    'kalpler': 'parilti', 'konfeti': 'konfeti', 'unlem': 'ding', 'ampul': 'ding',
    'soru': 'hmm', 'parilti': 'parilti', 'notalar': None, 'ter': 'damla', 'toz': None,
}


class Bolum:
    def __init__(self, veri):
        self.veri = veri
        self.baslik = veri['baslik']
        self.tohum = int(veri.get('tohum', sum(ord(c) for c in self.baslik)))
        self.sahneler = []
        t = 0.0
        for i, s in enumerate(veri['sahneler']):
            if s['mekan'] not in _mekan_adlari():
                raise Hata(f"Sahne {i + 1}: bilinmeyen mekân '{s['mekan']}'. Seçenekler: {', '.join(_mekan_adlari())}")
            sh = Sahne(s, i, t, self.tohum)
            self.sahneler.append(sh)
            t += sh.sure
        self.sure = t

    def sahne_bul(self, t):
        for s in self.sahneler:
            if t < s.t0 + s.sure:
                return s, t - s.t0
        s = self.sahneler[-1]
        return s, s.sure - EPS


def _mekan_adlari():
    from .mekanlar import MEKANLAR
    return list(MEKANLAR)
