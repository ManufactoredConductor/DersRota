# Örnek Akademik Kurallar

> İlgili görev: P3-03 (#3). Kod: `api/kural_motoru.py` (P3-10, #10).

**Bu kurallar varsayımsaldır.** Proje için yazılmıştır, hiçbir kurumun gerçek mevzuatını yansıtmaz.

Örneklerdeki öğrenci, ders ve dönemler `db/seed.sql` dosyasındaki sentetik verilerdir. Aksi yazmıyorsa planın dönemi 2026-2027 Bahar'dır.

## Özet

| Kod | Kural | Sonuç |
|---|---|---|
| `ONKOSUL_EKSIK` | Dersin her ön koşulu, plan döneminden önceki bir dönemde tamamlanmış olmalıdır. | İhlal |
| `AKTS_ASIMI` | Plandaki toplam AKTS, dönemin `maks_akts` değerini aşamaz. | İhlal |
| `DERS_TAMAMLANMIS` | Plan döneminden önce tamamlanmış ders plana eklenemez. | İhlal |
| `DERS_DEVAM_EDIYOR` | Ders şu anda alınıyorsa öğrenci bilgilendirilir. | Uyarı |
| (kod yok) | Ders saatleri çakışmamalıdır. | Şu an denetlenmiyor |

**İhlal** planı geçersiz yapar: plan taslak olarak kaydedilir, ama onaylanamaz. **Uyarı** yalnızca bilgi verir.

## Dönem sırası

Dönemler önce `yil` değerine göre sıralanır. Aynı yıl içinde Güz, Bahar'dan önce gelir, çünkü `yil` akademik yılın başlangıcıdır: 2026 Güz, sonra 2026 Bahar. Kayıtların `id` değeri sıralamada kullanılmaz.

## Kural 1: Ön koşul

Ön koşul dersinin kaydı `tamamlandi` olmalı ve plan döneminden önceki bir döneme ait olmalıdır. Birden çok ön koşul varsa hepsi gerekir. Şunlar ön koşulu karşılamaz:

- `devam_ediyor` veya `basarisiz` kaydı
- Aynı planda yer alan ders
- Plan dönemiyle aynı veya daha sonraki dönemde tamamlanan ders

| Durum | Örnek |
|---|---|
| Geçerli | `ogrenci_a`, BIL203: ön koşul BIL102, 2025 Bahar'da AA ile tamamlandı. |
| Geçersiz | `ogrenci_b`, BIL201: ön koşul BIL102 hiç alınmadı (2 numaralı plan). |
| Geçersiz | `ogrenci_a`, BIL301: BIL201 ve IST201 hâlâ devam ediyor. |

## Kural 2: Dönem yükü

Sınır her dönem için `Donem.maks_akts` alanından okunur, kodda sabit değildir. Sınıra eşit toplam geçerlidir.

| Durum | Örnek |
|---|---|
| Geçerli | `ogrenci_a`, 1 numaralı plan: 14/30 AKTS. |
| Geçersiz | `ogrenci_c`, 3 numaralı plan: 31/30 AKTS. |

## Kural 3: Tamamlanmış ders

Başarısız olunan ders yeniden planlanabilir. Not yükseltmek için tekrar alma bu projede desteklenmez.

| Durum | Örnek |
|---|---|
| Geçerli | `ogrenci_c`, BIL102, 2025 Güz planı: ders 2024 Bahar'da FF ile kalmış, yeniden alınabilir. |
| Geçersiz | `ogrenci_a`, MAT101: 2025 Güz'de BB ile tamamlandı. |

## Kural 4: Devam eden ders

Öğrenci dersten geçerse planın değişmesi gerekir. Sonuç henüz belli olmadığı için bu bir ihlal değil, uyarıdır.

| Durum | Örnek |
|---|---|
| Uyarı yok | `ogrenci_a`, BIL204: bu ders için kaydı yok. |
| Uyarı var | `ogrenci_a`, BIL201: 2026 Güz'de devam ediyor. Plan geçerli kalır. |

## Kural 5: Ders saati çakışması (denetlenmiyor)

Aynı dönemde alınan iki dersin gün ve saatleri kesişmemelidir. Veri tabanında ders saati bulunmadığı için bu kural **şu an denetlenmez** ve örnek veride karşılığı yoktur. Aşağıdaki saatler yalnızca kuralı açıklamak için uydurulmuştur.

| Durum | Örnek |
|---|---|
| Geçerli | BIL203 Pazartesi 09.00-12.00, BIL204 Pazartesi 13.00-16.00 |
| Geçersiz | BIL203 Pazartesi 09.00-12.00, BIL204 Pazartesi 11.00-14.00 |

Denetlenebilmesi için dersin döneme göre gün, başlangıç ve bitiş bilgisini tutan ayrı bir tablo gerekir.

## Test veri seti

| Plan | Öğrenci | Beklenen sonuç |
|---|---|---|
| 1 | `ogrenci_a` | Geçerli, 14/30 AKTS |
| 2 | `ogrenci_b` | `ONKOSUL_EKSIK`: BIL201 için BIL102 (AC-02) |
| 3 | `ogrenci_c` | `AKTS_ASIMI`: 31/30 AKTS (AC-03) |

Sınır durumları `tests/test_kural_motoru.py` içinde sınanır.
