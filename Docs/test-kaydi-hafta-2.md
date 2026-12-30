# Test Kaydı: 2. Hafta Erken Entegrasyon

> İlgili görev: P3-12 (#12). Yalnızca gerçekten çalıştırılan testlerin sonucu yazılmıştır.

**Tarih:** 28 Aralık 2026  
**Ortam:** Linux, Python 3.13, Chromium. API 8000, arayüz 5500 portunda, veri tabanı `db/init_db.py` ile yeni kurulmuş.  
**Çalıştıran:** Testleri AI kod ajanı (Claude) çalıştırdı. Ekip üyeleri Windows'ta henüz tekrarlamadı.

## Otomatik testler

| Komut | Beklenen | Gerçekleşen | Sonuç |
|---|---|---|---|
| `python db/init_db.py` | 21 kontrol geçer | 21/21 | Geçti |
| `python -m pytest`, değişiklikten önce | 37 test geçer | 37 geçti | Geçti |
| `python -m pytest`, değişiklikten sonra | Eski 37 dahil hepsi geçer | 88 geçti | Geçti |

| Dosya | Sınanan konu | FR / AC |
|---|---|---|
| `tests/test_api.py` | Öğrenci, ders, dönem CRUD ve ön koşullar | FR-01, FR-02 |
| `tests/test_kural_motoru.py` | Ön koşul, AKTS sınırı, tamamlanmış ve devam eden ders | FR-05, AC-02, AC-03 |
| `tests/test_kayitlar.py` | Ders kaydı CRUD, durum ve sonuç uyumu | FR-03 |
| `tests/test_planlar.py` | Plan CRUD, onay engeli, yarım kayıt kalmaması | FR-04, FR-05, AC-01 |

## Tarayıcı testleri

Chromium'da, gerçek API ve veri tabanıyla, Playwright betiğiyle yapıldı. "API kapalı" testinde istekler tarayıcıda engellendi.

| No | Adım | Beklenen | Gerçekleşen | Sonuç | FR / AC |
|---|---|---|---|---|---|
| T1 | `ogrenci_b` seç, BIL201 ekle | BIL102 eksik uyarısı | "BIL102 ön koşulu eksik" ihlali çıktı | Geçti | FR-05, AC-02 |
| T2 | Bu planı "Onaylandı" yapıp kaydet | Reddedilir | "Kural ihlali olan plan onaylanamaz" | Geçti | FR-05 |
| T3 | BIL201'i çıkar (SEC101 kalır) | İhlal kaybolur | 3/30 AKTS, "Kurallara uygun" | Geçti | FR-05 |
| T4 | Kaydet ve sayfayı yenile | Plan geri gelir | Aynı plan, ders ve durumla açıldı | Geçti | FR-04, AC-01 |
| T5 | BIL201 ekleyip taslak kaydet | Kaydedilir, ihlal bildirilir | Taslak kaydedildi, uyarı mesajı çıktı | Geçti | FR-04 |
| T6 | Planı sil | Plan kalkar | "Plan silindi." | Geçti | FR-04 |
| T7 | `ogrenci_c`, Plan 3'ü aç | 31/30 AKTS işaretlenir | 31/30 ve AKTS ihlali görüldü | Geçti | FR-05, AC-03 |
| T8 | `ogrenci_c` akademik durum | BIL102 "Başarısız" altında | Göründü | Geçti | FR-03 |
| T9 | Yeni profil oluştur, düzenle, yenile | Değerler kalır | Hedef ve seviye geri geldi | Geçti | FR-01 |
| T10 | Var olan takma adı yaz | Reddedilir | "Bu takma ad zaten kullanılıyor." | Geçti | FR-01 |
| T11 | Takma ada HTML kodu yaz | Kod çalışmaz | Düz metin olarak göründü | Geçti | - |
| T12 | Kaydedilmemiş değişiklikle öğrenci değiştir, vazgeç | Aynı öğrenci kalır | Kaldı | Geçti | FR-04 |
| T13 | Adreste olmayan öğrenci, başkasına ait plan | Anlaşılır mesaj | İkisinde de "bulunamadı" mesajı | Geçti | - |
| T14 | API'ye erişim yokken yenile, sonra yeniden dene | Mesaj, sonra sayfa açılır | "API'ye ulaşılamıyor", sonra açıldı | Geçti | - |
| T15 | 320, 360, 768 ve 1200 px genişlik | Yatay kaydırma yok | Hiçbirinde yok | Geçti | NFR-01 |

## API üzerinden ek test

| No | Adım | Beklenen | Gerçekleşen | Sonuç | FR / AC |
|---|---|---|---|---|---|
| T16 | Plan kaydet, API'yi kapatıp aç, planı oku | Plan durur | Aynı plan geldi | Geçti | AC-01 |

## Sınanmayanlar

- Windows'ta kurulum ve çalıştırma. Adımlar: [arayuz/README.md](../arayuz/README.md)
- Gerçek telefon, Firefox ve Safari
- AI ile ilgili kriterler (AC-04, AC-05, AC-06, AC-07), 3. haftanın işidir

## Bulunan hatalar: issue taslakları

Aşağıdakiler 2. haftada bulundu ve 4. haftada giderildi. Sonuç: [kabul-testi.md](kabul-testi.md)

### Taslak 1: Dönem sınırı değişince onaylı plan ihlalli kalabiliyor

- **Adım:** 1 numaralı plan onaylıyken `PUT /donemler/6` ile `maks_akts` 10 yapılır.
- **Beklenen:** Planın yeniden gözden geçirilmesi gerektiği belli olmalı.
- **Gerçekleşen:** Denetim ihlali gösteriyor (14/10 AKTS), ama plan `onaylandi` durumunda kalıyor. Ders kaydı, ön koşul veya AKTS değişince de aynısı olabilir.
- **Öneri:** Ekip, planın kendiliğinden taslağa dönüp dönmeyeceğine karar vermeli.

### Taslak 2: Dönem yılı için sınır yok

- **Adım:** `POST /donemler` ile `{"yil": -5, "ad": "Güz", "maks_akts": 30}` gönderilir.
- **Beklenen:** 422
- **Gerçekleşen:** 201, dönem ekleniyor.
- **Öneri:** `api/modeller.py` içindeki `yil` alanına makul bir alt ve üst sınır koymak.

### Taslak 3: Liste içindeki hatada alan adı yerine sıra numarası yazıyor

- **Adım:** `POST /planlar/denetle` ile `"ders_idler": ["x"]` gönderilir.
- **Beklenen:** Alan adını söyleyen bir mesaj
- **Gerçekleşen:** `0: tam sayı olmalıdır`
- **Öneri:** `api/main.py` içindeki `gecersiz_giris`, son parça sayıysa bir önceki alan adını kullanmalı.
