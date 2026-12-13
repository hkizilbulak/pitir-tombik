#!/usr/bin/env python3
"""Pitir & Tombik bölüm motoru.

Kullanım:
  python3 uret.py senaryolar/2026-12-17-surpriz-pasta.yaml            # tam bölüm
  python3 uret.py SENARYO --onizleme                                   # yarı çözünürlük, hızlı
  python3 uret.py SENARYO --kareler 2.5,10,20                          # sadece kontrol kareleri (PNG)
  python3 uret.py SENARYO --dogrula                                    # sadece senaryoyu denetle
  python3 uret.py --liste                                              # mekân/eşya/eylem/efekt listesi

Çıktı: cikti/<tarih>-<kod>/  →  video.mp4, kucuk_resim.png, metinler.json, metinler.txt
"""
import argparse
import json
import os
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK))


def _yukle(yol):
    import yaml
    with open(yol, encoding='utf-8') as f:
        return yaml.safe_load(f)


def liste():
    from motor.mekanlar import MEKANLAR
    from motor.esyalar import CIZICILER
    from motor.ses import SES_ADLARI, MODLAR
    from motor import zaman
    print('Mekânlar :', ', '.join(MEKANLAR))
    print('Tonlar   : aksam, gece, sabah')
    print('Hava     : yagmur, kar, yapraklar, ates_bocegi, baloncuk')
    print('Eşyalar  :', ', '.join(CIZICILER))
    print('Hareket  :', ', '.join(sorted(zaman.HAREKET_EYLEMLERI)))
    print('Poz      :', ', '.join(sorted(zaman.POZ_EYLEMLERI)))
    print('Diğer    : ifade, don, bak, otur, kalk, al, birak, bin, in, gizle, goster, buyu, dondur, durum')
    print('İfadeler : mutlu, gulme, sasirmis, korkmus, uzgun, kizgin, kararli, sevgi, utangac, uyu, ufle')
    print('Efektler : kalpler, yildizlar, konfeti, toz, unlem, soru, ampul, ter, zzz, notalar, parilti, ruzgar, duman')
    print('Kamera   : salla, yakinlas, normal')
    print('Müzik    :', ', '.join(MODLAR))
    print('Sesler   :', ', '.join(SES_ADLARI))


def main():
    ap = argparse.ArgumentParser(description='Pitir & Tombik bölüm motoru')
    ap.add_argument('senaryo', nargs='?')
    ap.add_argument('--cikti', default=None, help='çıktı klasörü (varsayılan cikti/<tarih>-<kod>)')
    ap.add_argument('--onizleme', action='store_true', help='540x960 hızlı önizleme')
    ap.add_argument('--kareler', default=None, help='virgülle saniyeler; sadece PNG kareler üretir')
    ap.add_argument('--dogrula', action='store_true')
    ap.add_argument('--liste', action='store_true')
    a = ap.parse_args()

    if a.liste:
        liste()
        return
    if not a.senaryo:
        ap.error('senaryo dosyası gerekli')
    from motor.zaman import Bolum
    from motor import render, ses, cikti

    veri = _yukle(a.senaryo)
    bolum = Bolum(veri)
    ayar = json.loads((KOK / 'config.json').read_text(encoding='utf-8'))
    kod = veri.get('kod') or Path(a.senaryo).stem
    ad = f"{veri.get('tarih', '')}-{kod}".strip('-') if not kod.startswith(str(veri.get('tarih', ''))) else kod
    klasor = Path(a.cikti) if a.cikti else KOK / 'cikti' / ad
    klasor.mkdir(parents=True, exist_ok=True)

    # denetim: her sahnenin ortasında ve sonunda bir durum hesapla
    for s in bolum.sahneler:
        for oy in s.oyuncular.values():
            for tt in (0.0, s.sure / 2, s.sure - 0.01):
                oy.durum(tt)
    metin = cikti.metinler(bolum, ayar)
    sure_ok = 30 <= bolum.sure <= 36
    print(f"Bölüm: {bolum.baslik}  |  {len(bolum.sahneler)} sahne  |  {bolum.sure:.1f} sn"
          + ('' if sure_ok else '  (UYARI: hedef 30–36 sn)'))
    if a.dogrula:
        print('Senaryo geçerli.')
        return

    if a.kareler:
        cz = render.Cizer(bolum, 0.5 if a.onizleme else 1.0)
        for x in a.kareler.split(','):
            t = float(x)
            y = cz.kare(t)
            yol = klasor / f'kare_{t:05.2f}.png'
            y.write_to_png(str(yol))
            print(yol)
        return

    print('Ses üretiliyor…')
    st = ses.bolum_sesi(bolum)
    ses_yolu = klasor / 'ses.wav'
    ses.wav_yaz(ses_yolu, st)
    print('Video çiziliyor…')
    video = klasor / ('onizleme.mp4' if a.onizleme else 'video.mp4')
    render.video_yaz(bolum, video, ses_yolu, 0.5 if a.onizleme else 1.0)
    ses_yolu.unlink()
    if not a.onizleme:
        cikti.kucuk_resim(bolum, klasor / 'kucuk_resim.png')
        cikti.metinleri_yaz(metin, klasor / 'metinler.json', klasor / 'metinler.txt')
    print('Bitti →', klasor)


if __name__ == '__main__':
    main()
