"""Müzik ve ses efektleri sentezi (numpy). Dış ses dosyası gerekmez; telifsizdir."""
import math
import random
import numpy as np
from scipy.signal import lfilter, butter

SR = 44100


def _t(sure):
    return np.arange(int(sure * SR)) / SR


def mf(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _alcak(x, fc):
    b, a = butter(2, min(fc / (SR / 2), 0.99), 'low')
    return lfilter(b, a, x)


def _yuksek(x, fc):
    b, a = butter(2, min(fc / (SR / 2), 0.99), 'high')
    return lfilter(b, a, x)


def _bant(x, f1, f2):
    b, a = butter(2, [f1 / (SR / 2), min(f2 / (SR / 2), 0.99)], 'band')
    return lfilter(b, a, x)


def _gurultu(sure, tohum=0):
    return np.random.default_rng(tohum).uniform(-1, 1, int(sure * SR))


def _sweep(f0, f1, sure, egri='exp'):
    t = _t(sure)
    if egri == 'exp':
        f = f0 * (f1 / f0) ** (t / sure)
    else:
        f = f0 + (f1 - f0) * t / sure
    faz = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(faz)


# ------------------------------------------------------------ enstrümanlar
def marimba(f, sure, v=1.0):
    t = _t(max(sure, 0.5))
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 22)
    return x * v * np.minimum(1, t / 0.003)


def celesta(f, sure, v=1.0):
    t = _t(max(sure, 1.2))
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4)
         + 0.15 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 6)) * np.exp(-t * 2.6)
    return x * v * np.minimum(1, t / 0.004)


def pluck(f, sure, v=1.0):
    t = _t(max(sure, 0.4))
    x = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
         + 0.2 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 14)) * np.exp(-t * 5)
    return x * v * np.minimum(1, t / 0.003)


def pizz(f, sure, v=1.0):
    t = _t(0.35)
    x = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 13)
    return x * v * np.minimum(1, t / 0.004)


def bas(f, sure, v=1.0):
    t = _t(sure)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.sin(2 * np.pi * 3 * f * t)
    env = np.exp(-t * 2.2) * np.minimum(1, t / 0.01) * np.minimum(1, (sure - t) / 0.05)
    return x * env * v


def ped(f, sure, v=1.0):
    t = _t(sure)
    x = sum(np.sin(2 * np.pi * f * d * t + i) for i, d in enumerate((1.0, 1.004, 0.996, 2.001)))
    env = np.minimum(1, t / 0.35) * np.minimum(1, (sure - t) / 0.4)
    return x * env * v * 0.25


def kick(v=1.0):
    x = _sweep(130, 45, 0.25) * np.exp(-_t(0.25) * 16)
    return x * v


def shaker(v=1.0, tohum=0):
    n = _yuksek(_gurultu(0.07, tohum), 5000) * np.exp(-_t(0.07) * 55)
    return n * v


ENSTRUMAN = {'marimba': marimba, 'celesta': celesta, 'pluck': pluck, 'pizz': pizz}

MODLAR = {
    'neseli':   dict(bpm=112, kok=60, ilerleme=[(0, 'M'), (7, 'M'), (9, 'm'), (5, 'M')], mel='marimba', akor='pluck', perk=True, ped=False, yogunluk=0.75),
    'macera':   dict(bpm=128, kok=60, ilerleme=[(0, 'M'), (5, 'M'), (7, 'M'), (5, 'M')], mel='pluck', akor='marimba', perk=True, ped=False, yogunluk=0.85),
    'komik':    dict(bpm=120, kok=60, ilerleme=[(0, 'M'), (5, 'M'), (0, 'M'), (7, 'M')], mel='pizz', akor='pizz', perk=True, ped=False, yogunluk=0.6, staccato=True),
    'gerilim':  dict(bpm=100, kok=57, ilerleme=[(0, 'm'), (8, 'M'), (10, 'M'), (7, 'M')], mel='pizz', akor='pizz', perk=False, ped=True, yogunluk=0.5, staccato=True),
    'duygusal': dict(bpm=84, kok=60, ilerleme=[(0, 'M'), (9, 'm'), (5, 'M'), (7, 'M')], mel='celesta', akor='pluck', perk=False, ped=True, yogunluk=0.45),
    'sakin':    dict(bpm=92, kok=60, ilerleme=[(0, 'M'), (5, 'M'), (0, 'M'), (7, 'M')], mel='marimba', akor='pluck', perk=False, ped=True, yogunluk=0.5),
    'uyku':     dict(bpm=72, kok=60, ilerleme=[(0, 'M'), (5, 'M'), (7, 'M'), (0, 'M')], mel='celesta', akor='celesta', perk=False, ped=True, yogunluk=0.35),
}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]
RITIMLER = [  # sekizlik birimlerle (8 = bir ölçü), None = es
    [2, 2, 2, 2], [1, 1, 2, 2, 2], [3, 1, 2, 2], [2, 1, 1, 2, 2], [2, 2, 4], [1, 1, 1, 1, 2, 2],
    [4, 2, 2], [2, 2, 1, 1, 2],
]


def _melodi(mod, rr, olcu_sayisi=8):
    """Akor tonlarına dayalı, tekrar eden 8 ölçülük melodi: [(olcu, sekizlik, uzunluk, midi)]."""
    kok = mod['kok']
    dizi = MINOR if mod['ilerleme'][0][1] == 'm' else MAJOR
    notalar = []
    motifler = []
    for i in range(4):
        motifler.append((rr.choice(RITIMLER), [rr.choice([0, 1, 2, 2, 4, 4, 5]) for _ in range(8)]))
    yapi = [0, 1, 0, 2, 0, 1, 3, 3]   # A B A C A B D D
    son = 7
    for olcu in range(olcu_sayisi):
        ritim, adimlar = motifler[yapi[olcu] % 4]
        kok_ofs, tur = mod['ilerleme'][olcu % len(mod['ilerleme'])]
        akor = [kok_ofs, kok_ofs + (4 if tur == 'M' else 3), kok_ofs + 7]
        pos = 0
        for j, uz in enumerate(ritim):
            if rr.random() < 1 - mod['yogunluk'] and j > 0:
                pos += uz
                continue
            if j == 0 or rr.random() < 0.55:
                hedef = rr.choice(akor) + 12 * rr.choice([0, 0, 1])
            else:
                idx = (son + rr.choice([-1, 1, 1, 2])) % 7
                hedef = dizi[idx] + 12 * (1 if rr.random() < 0.3 else 0)
            son = min(range(7), key=lambda k: abs(dizi[k] - hedef % 12))
            notalar.append((olcu, pos, uz, kok + 12 + hedef))
            pos += uz
    return notalar


def muzik_parcasi(mod_adi, sure, tohum, baslangic_olcu=0):
    mod = MODLAR.get(mod_adi, MODLAR['neseli'])
    rr = random.Random(tohum * 31 + sum(ord(c) for c in mod_adi))
    vurus = 60.0 / mod['bpm']
    olcu_s = 4 * vurus
    sek = vurus / 2
    n = int((sure + 2.5) * SR)
    sol = np.zeros(n)
    mel = _melodi(mod, rr)
    mel_f = ENSTRUMAN[mod['mel']]
    akor_f = ENSTRUMAN[mod['akor']]

    def ekle(x, t0, v):
        i = int(t0 * SR)
        if i >= n:
            return
        j = min(n, i + len(x))
        sol[i:j] += x[:j - i] * v

    olcu_sayisi = int(math.ceil(sure / olcu_s)) + 1
    for o in range(olcu_sayisi):
        t_olcu = o * olcu_s
        kok_ofs, tur = mod['ilerleme'][(o + baslangic_olcu) % len(mod['ilerleme'])]
        kok = mod['kok'] + kok_ofs
        akor = [kok, kok + (4 if tur == 'M' else 3), kok + 7]
        # bas
        bf = mf(kok - 24 if kok - 24 >= 33 else kok - 12)
        if mod.get('staccato'):
            for b in range(4):
                ekle(bas(bf if b % 2 == 0 else bf * 1.5, vurus * 0.45), t_olcu + b * vurus, 0.5)
        else:
            ekle(bas(bf, vurus * 2), t_olcu, 0.55)
            ekle(bas(bf * (1.5 if o % 2 else 1.0), vurus * 2), t_olcu + 2 * vurus, 0.45)
        # akor
        if mod['ped']:
            for m in akor:
                ekle(ped(mf(m), olcu_s + 0.3), t_olcu, 0.22)
        for b in range(4):
            if mod.get('staccato') and b % 2 == 0:
                continue
            for m in akor:
                ekle(akor_f(mf(m), vurus * 0.6), t_olcu + b * vurus + (sek if not mod['ped'] else 0), 0.1)
        # perküsyon
        if mod['perk']:
            for b in range(4):
                if b in (0, 2):
                    ekle(kick(), t_olcu + b * vurus, 0.45)
                for h in range(2):
                    ekle(shaker(tohum=o * 8 + b * 2 + h), t_olcu + b * vurus + h * sek, 0.18 if h else 0.1)
        # melodi
        for (mo, pos, uz, m) in mel:
            if mo == (o + baslangic_olcu) % 8:
                ekle(mel_f(mf(m), uz * sek * (0.5 if mod.get('staccato') else 1.0)), t_olcu + pos * sek, 0.32)
    return sol


# ------------------------------------------------------------ ses efektleri
def sfx(ad, tohum=0):
    t = None
    if ad == 'adim':
        x = _sweep(95, 55, 0.12) * np.exp(-_t(0.12) * 30)
        x += 0.3 * _alcak(_gurultu(0.12, tohum), 400) * np.exp(-_t(0.12) * 40)
        return x * 0.9
    if ad == 'tip':
        return np.sin(2 * np.pi * 1700 * _t(0.04)) * np.exp(-_t(0.04) * 120) * 0.5
    if ad == 'kanat':
        return _bant(_gurultu(0.12, tohum), 300, 1500) * np.sin(np.pi * _t(0.12) / 0.12) * 0.8
    if ad == 'boing':
        s = 0.42
        tt = _t(s)
        f = 180 + 520 * (tt / s) ** 0.5 + 40 * np.sin(2 * np.pi * 18 * tt)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * 0.8
    if ad in ('kayis_asagi', 'kayis_yukari'):
        s = 0.55
        tt = _t(s)
        a, b = (1300, 320) if ad == 'kayis_asagi' else (320, 1300)
        f = a + (b - a) * tt / s
        f = f * (1 + 0.02 * np.sin(2 * np.pi * 7 * tt))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR)
        return x * np.minimum(1, tt / 0.03) * np.minimum(1, (s - tt) / 0.08) * 0.45
    if ad == 'gum':
        x = _sweep(80, 35, 0.35) * np.exp(-_t(0.35) * 11)
        x += 0.5 * _alcak(_gurultu(0.35, tohum), 300) * np.exp(-_t(0.35) * 15)
        return x * 1.1
    if ad in ('swish', 'iris', 'kayma'):
        s = {'swish': 0.3, 'iris': 0.45, 'kayma': 0.55}[ad]
        n = _gurultu(s, tohum)
        tt = _t(s)
        x = _bant(n, 500, 3500) * np.sin(np.pi * tt / s) ** 2
        return x * (0.9 if ad != 'iris' else 0.45)
    if ad == 'pop':
        s = 0.08
        return _sweep(500, 1400, s) * np.exp(-_t(s) * 45) * 0.7
    if ad == 'ding':
        return celesta(mf(91), 1.0) * 0.5
    if ad == 'damla':
        s = 0.15
        return _sweep(1100, 450, s) * np.exp(-_t(s) * 25) * 0.6
    if ad == 'hmm':
        return np.concatenate([celesta(mf(79), 0.18)[:int(0.18 * SR)], celesta(mf(83), 0.8)]) * 0.35
    if ad == 'parilti':
        out = np.zeros(int(1.4 * SR))
        for i, m in enumerate((84, 88, 91, 96, 100)):
            x = celesta(mf(m), 0.9) * 0.22
            j = int(i * 0.07 * SR)
            out[j:j + len(x)] += x[:len(out) - j]
        return out
    if ad == 'konfeti':
        return np.concatenate([sfx('pop') * 1.2, sfx('parilti')])
    if ad in ('sicak', 'yay'):
        out = np.zeros(int(1.6 * SR))
        dizi = (72, 76, 79, 84) if ad == 'sicak' else (67, 72, 76, 79, 84)
        aralik = 0.11 if ad == 'sicak' else 0.08
        f = celesta if ad == 'sicak' else marimba
        for i, m in enumerate(dizi):
            x = f(mf(m), 1.0) * 0.25
            j = int(i * aralik * SR)
            out[j:j + len(x)] += x[:len(out) - j]
        return out
    if ad == 'ufleme':
        s = 0.6
        tt = _t(s)
        return _alcak(_gurultu(s, tohum), 1200) * np.sin(np.pi * tt / s) * 1.2
    if ad == 'titreme':
        s = 0.6
        tt = _t(s)
        return np.sin(2 * np.pi * 220 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * tt)) * np.exp(-tt * 3) * 0.3
    if ad == 'gok_gurultusu':
        s = 1.8
        tt = _t(s)
        return _alcak(_gurultu(s, tohum), 140) * np.exp(-tt * 1.8) * 3.0
    if ad == 'ruzgar':
        s = 2.0
        tt = _t(s)
        return _bant(_gurultu(s, tohum), 250, 900) * np.sin(np.pi * tt / s) * 0.8
    if ad == 'tada':
        return sfx('yay') * 1.3
    if ad == 'hapsirik':
        s = 0.5
        tt = _t(s)
        return _bant(_gurultu(s, tohum), 800, 5000) * np.exp(-((tt - 0.15) / 0.06) ** 2) * 1.2
    raise ValueError(f'Bilinmeyen ses: {ad}')


SES_ADLARI = ['adim', 'tip', 'kanat', 'boing', 'kayis_asagi', 'kayis_yukari', 'gum', 'swish', 'iris',
              'kayma', 'pop', 'ding', 'damla', 'hmm', 'parilti', 'konfeti', 'sicak', 'yay', 'ufleme',
              'titreme', 'gok_gurultusu', 'ruzgar', 'tada', 'hapsirik']


def _ortam(tur, sure, tohum):
    if tur == 'yagmur':
        return _alcak(_gurultu(sure, tohum), 2500) * 0.12
    if tur == 'ruzgar':
        tt = _t(sure)
        return _bant(_gurultu(sure, tohum), 200, 700) * (0.6 + 0.4 * np.sin(tt * 0.9)) * 0.35
    return None


def bolum_sesi(bolum, gecis_sure=0.45):
    """Tüm bölümün stereo ses kanalını üretir (float32, -1..1)."""
    n = int((bolum.sure + 0.5) * SR)
    muz = np.zeros(n)
    efx = np.zeros(n)
    olcu = 0
    for s in bolum.sahneler:
        parca = muzik_parcasi(s.muzik, s.sure, bolum.tohum, olcu)
        mod = MODLAR.get(s.muzik, MODLAR['neseli'])
        olcu += int(round(s.sure / (240.0 / mod['bpm'])))
        L = int((s.sure + 0.35) * SR)
        parca = parca[:L]
        tt = np.arange(len(parca)) / SR
        env = np.minimum(1, tt / 0.08) * np.clip((s.sure + 0.35 - tt) / 0.5, 0, 1)
        i = int(s.t0 * SR)
        j = min(n, i + len(parca))
        muz[i:j] += (parca * env)[:j - i]
        ort = _ortam(s.hava if s.hava == 'yagmur' else s.veri.get('ortam'), s.sure, bolum.tohum)
        if ort is not None:
            j = min(n, i + len(ort))
            efx[i:j] += ort[:j - i] * np.minimum(1, np.arange(j - i) / (0.3 * SR))
        for (t, ad, kaz) in s.sesler:
            x = sfx(ad, tohum=int(t * 1000) % 9999)
            a = int((s.t0 + t) * SR)
            if a >= n:
                continue
            b = min(n, a + len(x))
            efx[a:b] += x[:b - a] * kaz
        # geçiş sesi
        if s.gecis == 'iris':
            x = sfx('iris')
            a = int((s.t0 + s.sure - gecis_sure) * SR)
            b = min(n, a + len(x))
            if a < n:
                efx[a:b] += x[:b - a] * 0.6
    # müzik bitişi
    son = int(bolum.sure * SR)
    fade = int(1.2 * SR)
    muz[son - fade:son] *= np.linspace(1, 0, fade)
    muz[son:] = 0
    # basit oda yankısı (müziğe)
    yanki = np.zeros_like(muz)
    for d, g in ((0.043, 0.25), (0.071, 0.18), (0.113, 0.12), (0.19, 0.08)):
        k = int(d * SR)
        yanki[k:] += muz[:-k] * g
    muz = muz + _alcak(yanki, 3500)
    muz /= max(1e-6, np.max(np.abs(muz)))
    efx_tepe = np.max(np.abs(efx))
    if efx_tepe > 1:
        efx /= efx_tepe
    karisim = muz * 0.42 + efx * 0.6
    sol = karisim + np.concatenate([np.zeros(int(0.012 * SR)), muz[:-int(0.012 * SR)]]) * 0.04
    sag = karisim
    st = np.stack([sol, sag], axis=1)
    st /= max(1e-6, np.max(np.abs(st))) / 0.89
    return st.astype(np.float32)


def wav_yaz(yol, st):
    import wave
    x = (np.clip(st, -1, 1) * 32767).astype('<i2')
    with wave.open(str(yol), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(x.tobytes())
