# Senaryo yazım rehberi

Her bölüm `senaryolar/` altında tek bir YAML dosyasıdır. Motor bu dosyadan videoyu, kapağı ve paylaşım metinlerini üretir:

```bash
pip install -r requirements.txt          # bir kez (ffmpeg de gerekli)
python3 uret.py senaryolar/2026-12-17-surpriz-pasta.yaml
python3 uret.py SENARYO --kareler 3,12.5,30   # sadece kontrol kareleri
python3 uret.py SENARYO --onizleme            # yarı çözünürlükte hızlı video
python3 uret.py SENARYO --dogrula             # sadece hataları denetle
python3 uret.py --liste                       # mekân, eşya, eylem, efekt listesi
```

Çıktı `cikti/<tarih>-<kod>/` klasörüne gider: `video.mp4` (1080×1920, 30 fps), `kucuk_resim.png`, `metinler.json`, `metinler.txt`.

## Ekran ve zaman
- Ekran 1080 geniş, 1920 yüksek. `x` soldan sağa, `y` yukarıdan aşağı artar.
- Zemin çizgisi y = **1500** (karakterler ayak tabanından konumlanır). Pıtır'ı havaya koymak için y'yi küçült.
- Olay zamanları `t` **sahnenin başından** saniyedir. Bölüm hedefi 30–36 sn; motor dışına çıkarsa uyarır.
- Her sahne iris (daire) geçişiyle açılır ve kapanır; geçiş, sahnenin son 0,45 sn'sini kullanır.

## Dosya yapısı
```yaml
baslik: Sürpriz Pasta          # videodaki ve kapaktaki bölüm adı
kod: surpriz-pasta             # klasör adı
tarih: 2026-12-17              # yayın günü → yayın saatleri hesaplanır
acilis_yazisi: true            # ilk 2,5 sn'de "Pıtır & Tombik / BAŞLIK"
kucuk_resim: {sahne: 2, t: 2.6} # kapak karesi (Buffer'daki kapak ofseti de buradan)
metinler:
  youtube_baslik: "…"          # sonuna #pitirandtombik #çizgifilm #shorts eklenir
  ozet_tr: "…"                 # YouTube açıklaması
  kanca_tr: "…"                # Instagram/TikTok
  kanca_en: "…"
  etiket_tr: "#doğumgünü"
  etiket_en: "#birthday"
sahneler:
  - mekan: mutfak
    sure: 8.5
    muzik: neseli
    ton: aksam                 # isteğe bağlı: aksam, gece, sabah
    hava: kar                  # isteğe bağlı: yagmur, kar, yapraklar, ates_bocegi, baloncuk
    oyuncular:
      tombik: {x: 200, y: 1500, yon: sag, olcek: 1.05}
      pitir:  {x: 760, y: 1500, yon: sol, olcek: 1.15}
    esyalar:
      - {id: pasta, tur: pasta, x: 760, y: 1045, olcek: 0.85, mum: false}
    olaylar:
      - {t: 0.4, kim: tombik, eylem: yuru, hedef: [560, 1500], sure: 1.7}
```

## Kütüphane
| Tür | Seçenekler |
|---|---|
| Mekân | orman_acikligi, cayir, agac_ev, dere_koprusu (köprü y=1500), tepe, gun_batimi, karli_ev, kizak_yokusu, donmus_golet, somine_odasi, mutfak (tezgâh üstü y≈1045), sahil, gece_bahce, bahce |
| Eşya | pasta (`mum: true/false/sonuk`), bal_kavanozu, sofra (üstü y−300), yaprak, atki, ucurtma, top, balon, hediye, cicek, kupa, kurabiye, elma, sepet, fener, un_torbasi, kova, kardan_adam, kizak, kar_topu, yildiz, kitap, battaniye. Çoğu `renk:` alır (kirmizi, mavi, sari, yesil, mor, pembe, turuncu ya da #RRGGBB). |
| Müzik | neseli, macera, komik, gerilim, duygusal, sakin, uyku (kodla üretilir, telifsiz) |
| İfade | mutlu, gulme, sasirmis, korkmus, uzgun, kizgin, kararli, sevgi, utangac, uyu, ufle |

Eşya ve karakterlerde `katman: arka | normal | on` ve `z:` (sıralama) kullanılabilir. Örnek: sofranın arkasındaki ayı `normal`, masanın üstündeki pasta `katman: on, z: 2000`.

## Eylemler (`kim` + `eylem`)
`kim` tek ad ya da liste olabilir: `kim: [tombik, pitir]`.

**Hareket** (`hedef` + `sure`): `yuru`, `kos`, `kay` (kayarak), `uc` (Pıtır; havada kalırsa kanat çırpar), `kon` (uçup konar), `zipla` (hedefsiz: yerinde; `yukseklik`), `git` (eşya kaydırma), `firlat` (eşyayı yay çizerek atar; `yukseklik`, `donme` radyan).
`hedef` şunlardan biri olabilir: `[x, y]`, `tombik` (konumu), `tombik.el`, `tombik.bas`, `{kim: pitir, dx: -150, dy: 0}`. Hedef, hareketin bittiği andaki konuma göre hesaplanır; yani uçan pastayı kayan ayının eline göndermek için `hedef: tombik.el` yeterli.
Yön kendiliğinden hareket yönüne döner; geri geri yürümek için `geri: true`.

**Poz** (`sure`): `dus` (sakar düşüş + toz + yıldızlar + ses), `salla` (el/kanat sallama), `sevin` (zıplayarak sevinç), `saril` (kalpler), `uyu` (zzz), `titre`, `ufle` (mum üfleme), `egil`.

**Diğer**: `ifade` (`ifade:`, isteğe bağlı `sure:`), `don` (`yon: sag/sol`), `bak` (`hedef: pitir / yukari / asagi / ileri`), `otur` / `kalk`, `al` (`esya:` eline alır) / `birak` (`hedef:` isteğe bağlı), `bin` (`uzerine: tombik`, başına konar) / `in`, `gizle` / `goster`, `buyu` (`olcek:`), `dondur` (`derece:`), `durum` (eşya özelliği, ör. `mum: sonuk`).

## Efekt, ses, kamera
```yaml
- {t: 2.3, efekt: ampul, kim: tombik}          # kalpler, yildizlar, konfeti, toz, unlem, soru,
- {t: 6.0, efekt: konfeti, x: 600, y: 1150}    # ampul, ter, zzz, notalar, parilti, ruzgar, duman
- {t: 3.1, efekt: konfeti, sure: 3.0}          # konum yoksa tüm ekrana konfeti
- {t: 1.0, ses: gok_gurultusu}                 # python3 uret.py --liste → tüm sesler
- {t: 2.6, kamera: salla, guc: 14, sure: 0.4}
- {t: 5.7, kamera: yakinlas, kim: tombik, olcek: 1.3, sure: 1.2}
- {t: 8.0, kamera: normal}
```
Adım, kanat, zıplama, düşme, kayma, iris geçişi gibi sesler kendiliğinden eklenir; istemezsen olaya `ses: false` yaz.

## Bölüm kuralları (seri kimliği)
- Konuşma yok; 3–4 farklı mekân; karakterler hareket etsin (yürüme, koşma, kayma, uçma).
- Komik + sevimli + duygusal; sofrada ya da sarılmayla biten tatlı son.
- Her bölüm kendi içinde biter, "devamı yarın" yok.
