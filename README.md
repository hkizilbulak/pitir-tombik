# Pitir & Tombik

Konuşmasız çizgi film serisi için bölüm motoru ve otomatik yayın sistemi.

## Bölüm motoru
Bir bölüm, `senaryolar/` altındaki tek bir YAML dosyasıdır. Motor bu dosyadan 1080×1920 videoyu (müzik ve efekt sesleriyle), kapak görselini ve YouTube / Instagram / TikTok metinlerini üretir.

```bash
pip install -r requirements.txt   # ffmpeg de kurulu olmalı
python3 uret.py senaryolar/2026-12-17-surpriz-pasta.yaml
```

Senaryo nasıl yazılır: [SENARYO_REHBERI.md](SENARYO_REHBERI.md)

| Klasör | İçerik |
|---|---|
| `motor/karakterler.py` | Tombik ve Pıtır çizimleri, pozlar, ifadeler |
| `motor/mekanlar.py` | 14 hazır mekân |
| `motor/esyalar.py` | 23 hazır eşya |
| `motor/zaman.py` | Senaryo → zaman çizelgesi (hareket, poz, taşıma, kamera) |
| `motor/efektler.py` | Kalpler, konfeti, yıldızlar, hava durumu, iris geçişi |
| `motor/ses.py` | Kodla üretilen müzik ve ses efektleri (telifsiz) |
| `motor/render.py` | Kare çizimi ve ffmpeg ile kodlama |
| `motor/cikti.py` | Kapak görseli ve paylaşım metinleri |
| `episodes/log.md` | Yayın günlüğü |

Çıktılar (`cikti/`) depoya eklenmez.
