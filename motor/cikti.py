"""Küçük resim (kapak) ve paylaşım metinleri."""
import datetime as dt
import json
from .cizim import W, H, hx, dikey_gradyan
from .render import Cizer

ALT_BILGI_YT = ("🐻 Tombik: Koca yürekli, biraz sakar ayı\n"
                "🐦 Pıtır: Minik ama cesur mavi kuş\n\n"
                "🎬 Konuşmasız çizgi film – her yaşta, her dilde izlenir\n"
                "📅 Her gün yeni bölüm! Abone olmayı unutmayın 🔔")
ALT_BILGI_IG = "📅 Her gün yeni bölüm • New episode every day"


def kapak_zamani(bolum):
    k = bolum.veri.get('kucuk_resim') or {}
    if 'sahne' in k:
        s = bolum.sahneler[int(k['sahne']) - 1]
        return s.t0 + float(k.get('t', s.sure / 2))
    return float(k.get('zaman', bolum.sure * 0.66))


def kucuk_resim(bolum, yol):
    t = kapak_zamani(bolum)
    cz = Cizer(bolum, 1.0)
    y = cz.kare(t, yazilar=False, gecisler=False)
    ctx = cz.ctx
    dikey_gradyan(ctx, 0, 0, W, 760, [(0, hx('#000000', 0.45)), (1, hx('#000000', 0))])
    cz.baslik_yazisi(ctx, bolum.baslik, 1.0, ust=230, buyuk=1.25)
    y.write_to_png(str(yol))
    return t


def yayin_saatleri(tarih, ayar):
    gun = dt.date.fromisoformat(str(tarih))
    tur = 'weekend' if gun.weekday() >= 5 else 'weekday'
    saatler = ayar['schedule_istanbul'][tur]
    return {k: f'{gun.isoformat()}T{v}:00+03:00' for k, v in saatler.items()}


def metinler(bolum, ayar):
    m = bolum.veri.get('metinler') or {}
    gerekli = ['youtube_baslik', 'ozet_tr', 'kanca_tr', 'kanca_en', 'etiket_tr', 'etiket_en']
    eksik = [g for g in gerekli if not m.get(g)]
    if eksik:
        raise ValueError(f"Senaryoda 'metinler' altında eksik alanlar: {', '.join(eksik)}")
    hs = ayar['hashtags']
    yt_baslik = f"{m['youtube_baslik']} #pitirandtombik #çizgifilm #shorts"
    if len(yt_baslik) > 100:
        raise ValueError(f'YouTube başlığı 100 karakteri aşıyor ({len(yt_baslik)})')
    yt_aciklama = (f"{m['ozet_tr']}\n\n{ALT_BILGI_YT}\n\n"
                   + ' '.join(hs['brand'] + hs['tr'][:3] + [m['etiket_tr']]))
    ig = (f"{m['kanca_tr']}\n\n{m['kanca_en']}\n\n{ALT_BILGI_IG}\n\n"
          + ' '.join(hs['brand'] + hs['tr'][:3] + [hs['en'][0], hs['en'][2]] + [m['etiket_en']]))
    tt = f"{m['kanca_tr']} #pitirandtombik #çizgifilm #cartoon {m['etiket_en']} #fyp"
    sonuc = {
        'bolum': bolum.baslik,
        'tarih': str(bolum.veri.get('tarih', '')),
        'sure_sn': round(bolum.sure, 2),
        'kapak_ofset_ms': int(kapak_zamani(bolum) * 1000),
        'youtube': {'baslik': yt_baslik, 'aciklama': yt_aciklama, 'cocuklar_icin': True},
        'instagram': {'metin': ig},
        'tiktok': {'metin': tt},
    }
    if bolum.veri.get('tarih'):
        sonuc['planlanan_saatler'] = yayin_saatleri(bolum.veri['tarih'], ayar)
    return sonuc


def metinleri_yaz(veri, json_yol, txt_yol):
    json_yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding='utf-8')
    satirlar = [f"BÖLÜM: {veri['bolum']}  ({veri['tarih']}, {veri['sure_sn']} sn)", '',
                '== YOUTUBE ==', 'Başlık: ' + veri['youtube']['baslik'], '',
                veri['youtube']['aciklama'], '', 'Çocuklar için: EVET', '',
                '== INSTAGRAM ==', veri['instagram']['metin'], '',
                '== TIKTOK ==', veri['tiktok']['metin'], '',
                f"Kapak karesi: {veri['kapak_ofset_ms']} ms"]
    if veri.get('planlanan_saatler'):
        satirlar += ['', 'Planlanan saatler (İstanbul):']
        satirlar += [f'  {k}: {v}' for k, v in veri['planlanan_saatler'].items()]
    txt_yol.write_text('\n'.join(satirlar) + '\n', encoding='utf-8')
