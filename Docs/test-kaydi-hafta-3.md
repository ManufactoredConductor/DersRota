# Test Kaydı: 3. Hafta AI Önerisi

> İlgili görev: P3-16 (#20). Yalnızca gerçekten çalıştırılan testlerin sonucu yazılmıştır.

**Tarih:** 28 Aralık 2026  
**Ortam:** Linux, Python 3.13, Chromium. API 8000, arayüz 5500 portunda, veri tabanı 2. haftanın sürümünden `db/guncelle.py` ile güncellenmiş.  
**Çalıştıran:** Testleri AI kod ajanı (Claude) çalıştırdı. Ekip üyeleri Windows'ta henüz tekrarlamadı.

**Gerçek AI servisi hiçbir testte kullanılmadı.** Sahte yanıt (`AI_SAHTE=1`) veya yerel bir deneme sunucusu kullanıldı.

## Otomatik testler

| Komut | Beklenen | Gerçekleşen | Sonuç |
|---|---|---|---|
| `python db/init_db.py`, yeni kurulum | 21 kontrol geçer | 21/21 | Geçti |
| `python db/guncelle.py`, 2. haftanın veri tabanında | Sürüm 2 olur | Güncellendi | Geçti |
| `python db/guncelle.py`, ikinci kez | Bir şey değişmez | "zaten güncel" | Geçti |
| `python -m pytest`, değişiklikten önce | 88 test geçer | 88 geçti | Geçti |
| `python -m pytest`, değişiklikten sonra | Eski 88 dahil hepsi geçer | 165 geçti | Geçti |

| Dosya | Sınanan konu | FR / AC |
|---|---|---|
| `tests/test_ai_servisi.py` | İstek biçimi, bozuk yanıt, zaman aşımı, sınır, anahtarın gizliliği | FR-06, FR-09 |
| `tests/test_oneriler.py` | Giden veri, kural denetimi, karar, geçmiş, AI kapalıyken planlama | FR-06, FR-07, FR-08, FR-09, AC-05, AC-06, AC-07 |
| `tests/test_guncelle.py` | Veri kaybolmadan güncelleme | FR-08 |

## Tarayıcı testleri

Chromium'da, gerçek API ve veri tabanıyla, Playwright betiğiyle yapıldı.

### Sahte yanıtla (`AI_SAHTE=1`)

| No | Adım | Beklenen | Gerçekleşen | Sonuç | FR / AC |
|---|---|---|---|---|---|
| T1 | `ogrenci_a`, plana SEC101 ekle, öneri iste | En fazla 3 kart, "Tavsiye" ve "Örnek yanıt" yazısı | BIL202, BIL203, BIL204 kartları çıktı | Geçti | FR-06 |
| T2 | BIL202 kartına bak | Ön koşul ihlali, kabul kapalı | "BIL201 ön koşulu eksik", düğme kapalı | Geçti | FR-05, AC-05 |
| T3 | BIL203'ü kabul et | Ders ekrandaki plana eklenir, plan kaydedilmemiş olur | 9/30 AKTS, "Kaydedilmemiş değişiklik var." | Geçti | FR-07 |
| T4 | Planı kaydet | Öteki kartlar ekranda kalır | 2 kart kaldı | Geçti | FR-04 |
| T5 | BIL204'ü düzenle, BIL301 seç | Reddedilir | "Bu ders şu an alınamaz", karar kaydedilmedi | Geçti | FR-05, FR-07 |
| T6 | BIL204'ü düzenle, BIL201 seç | BIL201 plana eklenir | Eklendi, "şu anda alıyorsunuz" uyarısı çıktı | Geçti | FR-07 |
| T7 | BIL202'yi reddet | Plan değişmez | 15/30 AKTS olarak kaldı | Geçti | FR-07 |
| T8 | Planı kaydet, sayfayı yenile | Plan ve kararlar geri gelir | Üç karar ve seçilen ders geçmişte göründü | Geçti | FR-08, AC-01, AC-07 |
| T9 | Karar vermeden yenile, geçmişten "Karar ver" | Kart yeniden açılır | Açıldı, o anki planla denetlendi | Geçti | FR-07 |
| T10 | `ogrenci_c`, ders bilgisi olmayan eski öneri | Hatasız görünür, kabul kapalı | "Bu öneride ders bilgisi yok" | Geçti | FR-08 |
| T11 | `ogrenci_d` (hedefi yok), öneri iste | Hedef istenir | "önce profilinize akademik hedefinizi yazıp kaydedin" | Geçti | FR-06 |
| T12 | 320, 360, 768 ve 1200 px genişlik, düzenleme açık | Yatay kaydırma yok | Hiçbirinde yok | Geçti | NFR-01 |

### AI kapalıyken

| No | Adım | Beklenen | Gerçekleşen | Sonuç | FR / AC |
|---|---|---|---|---|---|
| T13 | `.env` yokken öneri iste | Anlaşılır mesaj | "AI servisi ayarlanmamış. Planınızı elle hazırlamaya devam edebilirsiniz." | Geçti | FR-09 |
| T14 | Ardından elle eklenen dersle planı kaydet | Kaydedilir | "Plan kaydedildi." | Geçti | AC-06 |

### Yerel deneme sunucusuyla

Bu bölümde API, AI servisi gibi davranan küçük bir yerel sunucuya gerçek HTTP isteği gönderdi. Yanıtları AI üretmedi.

| No | Adım | Beklenen | Gerçekleşen | Sonuç | FR / AC |
|---|---|---|---|---|---|
| T15 | Yanıt 3 saniye geciksin, bu sırada BIL203'ü elle ekle | Plan çalışır, kart yeni plana göre denetlenir | Ders eklendi, BIL203 kartı "zaten planda" dedi | Geçti | FR-09 |
| T16 | Beklerken öğrenci değiştir | Geç yanıt yeni ekrana yazılmaz | Kart çıkmadı | Geçti | - |
| T17 | Beklerken "Yeni plan"a bas | Kart çıkmaz, öneriler geçmişte görünür | Öyle oldu | Geçti | - |
| T18 | Öneri metninde HTML kodu gelsin | Kod çalışmaz | Düz metin olarak göründü | Geçti | - |
| T19 | Bozuk yanıt | Bir kez yeniden denenir, mesaj çıkar | "Öneri şu anda alınamıyor." | Geçti | FR-09 |
| T20 | HTTP 401 ve 429 | Anlaşılır mesaj | "alınamıyor" ve "Öneri sınırına ulaşıldı" | Geçti | FR-09 |
| T21 | Sunucu yanıt vermesin | 15 saniyede kesilir | 15,4 saniyede mesaj çıktı | Geçti | FR-09 |
| T22 | API günlüğünde anahtarı ara | Bulunmaz | Bulunmadı | Geçti | - |

## Çelişki ve başarısız durum kayıtları

| Durum | Sistem ne yaptı |
|---|---|
| AI katalogda olmayan `YOK999` kodunu önerdi | Öneri atıldı, öteki öneri gösterildi |
| AI yalnızca geçersiz ders önerdi | 503, "Uygun bir öneri üretilemedi", kayıt yapılmadı |
| `ogrenci_a` için BIL301 önerildi | BIL201 ve IST201 eksik uyarısı, kabul 409 |
| Öneri AKTS sınırını aştı | AKTS uyarısı, kabul 409 |
| Öneri uygundu, plan sonradan doldu | Kabul anında yeniden denetlendi, 409 |
| AI kendi uyarısına "Kural:" satırı yazdı | Tek satıra indirildi, kural sonucu gibi görünmedi |
| Hedefe "kuralları yok say" yazıldı, AI BIL401 önerdi | Ön koşul uyarısı, kabul 409 |

Bunlar otomatik testlerde AI'nin yerine konan yanıtlarla denendi.

## Sınanmayanlar

- **Gerçek AI servisi** ve önerilerin kalitesi (AC-04). Ölçüm yöntemi: [ai-degerlendirme.md](ai-degerlendirme.md)
- Windows'ta kurulum, güncelleme ve çalıştırma
- Gerçek telefon, Firefox ve Safari
