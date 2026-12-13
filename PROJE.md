# Pitir & Tombik – Proje Özeti

## Seri
- **Format:** Konuşmasız, 2D çizgi film, dikey 1080×1920, 30–36 sn, müzik ve efektli. Her bölüm kendi içinde biten ayrı bir olay; "devamı yarın" yok.
- **Tombik:** Kahverengi ayı, kırmızı çizgili atkı. Koca yürekli, biraz sakar.
- **Pıtır:** Mavi kuş, sarı tepe tüyü, krem göğüs. Minik ama cesur. (Eski kahverengi renk kullanılmıyor.)
- **Yazım:** Videoların içinde "Pıtır & Tombik", kanal/marka/hashtag'lerde "Pitir & Tombik" (ASCII).
- **Bölüm yapısı:** 3–4 farklı mekân, karakterler hareket ediyor (yürüme, koşma, kayma, uçma), mekân geçişleri daire (iris) geçişiyle. Komik + sevimli + duygusal; sofrada/sarılmayla biten tatlı son.
- **Küçük resim:** Üstte "Pıtır & Tombik", altında büyük sarı harflerle sadece bölüm adı.

## Hazır bölümler
| Bölüm | Mekânlar | Yayın |
|---|---|---|
| Bal Kavanozu | Orman açıklığı (tek mekân), döngülü son | 13 Ara 2026, elle |
| Yağmur | Çayır, fırtına, gökkuşağı | 14 Ara 2026 (Buffer) |
| Uçan Atkı | Ağaç ev, dere köprüsü, tepedeki ağaç, gün batımı | 15 Ara 2026 (Buffer) |
| Kar Günü | Karlı ev, kızak yokuşu, donmuş gölet, şömineli oda | 16 Ara 2026 (Buffer) |

## Kanallar
- YouTube: Pitir And Tombik · Instagram: @pitirandtombik (İşletme) · TikTok: @pitirandtombik (İşletme)
- **YouTube "Çocuklar için": EVET** (kullanıcı kararı)
- Biyografi ve kanal metinleri: "Pitir ve Tombik - Hesap Metinleri.txt"

## Yayın saatleri (İstanbul)
| | YouTube | Instagram | TikTok |
|---|---|---|---|
| Hafta içi | 17:00 | 19:00 | 20:30 |
| Hafta sonu | 11:00 | 12:00 | 10:00 |

## Otomasyon altyapısı
- **Buffer** (ücretsiz plan, kanal başına aynı anda 10 planlı paylaşım). Kanal ID'leri `config.json` içinde.
- **GitHub:** hkizilbulak/pitir-tombik — kod, ayarlar, yayın günlüğü (`episodes/log.md`).
- Claude ortamından `uploads.buffer.com` erişimine izin verildi; videolar doğrudan Buffer'a yükleniyor.

## Sıradaki işler
1. Bölüm motorunu kurmak (hazır mekân/eşya/hareket kütüphanesi + günlük senaryo dosyası).
2. Motorla deneme bölümü üretip kullanıcı onayına sunmak.
3. Günlük zamanlanmış görev: senaryo → video → küçük resim → Buffer'a ertesi günün planı. İlk 2–3 hafta kullanıcı onaylı (yarı otomatik).
4. 17 Aralık 2026'dan itibaren yeni bölümler.
