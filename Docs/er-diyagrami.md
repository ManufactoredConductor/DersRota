# DersRota ER Diyagramı ve Veri Sözlüğü

> İlgili görev: P3-04 (#4). Bu bir tasarım taslağıdır. Kaynak: Proje 3 Teknik Şartname, bölüm 4.

## ER diyagramı

```mermaid
erDiagram
    Ogrenci ||--o{ DersKaydi : "ders alır"
    Ders ||--o{ DersKaydi : "kaydedilir"
    Donem ||--o{ DersKaydi : "döneminde alınır"
    Ders ||--o{ DersOnkosul : "ön koşul ister"
    Ders ||--o{ DersOnkosul : "ön koşul olur"
    Ders ||--o{ DonemPlaniDetay : "planlanır"
    DonemPlani ||--o{ DonemPlaniDetay : "içerir"
    Ogrenci ||--o{ DonemPlani : "plan yapar"
    Donem ||--o{ DonemPlani : "için hazırlanır"
    Ogrenci ||--o{ AI_Oneri : "öneri alır"
    DonemPlani |o--o{ AI_Oneri : "için üretilir"
    AI_Oneri ||--o{ AI_OneriDers : "ders önerir"
    Ders ||--o{ AI_OneriDers : "önerilir"

    Ogrenci {
        int id PK
        string takma_ad UK "gerçek ad değil"
        string hedef
        int seviye "sınıf 1-4"
    }
    Ders {
        int id PK
        string kod UK
        string ad
        int akts
    }
    DersOnkosul {
        int ders_id PK, FK
        int onkosul_ders_id PK, FK
    }
    Donem {
        int id PK
        int yil
        string ad "Güz veya Bahar"
        int maks_akts "örnek sınır"
    }
    DersKaydi {
        int id PK
        int ogrenci_id FK
        int ders_id FK
        int donem_id FK
        string durum
        string sonuc "boş olabilir"
    }
    DonemPlani {
        int id PK
        int ogrenci_id FK
        int donem_id FK
        string durum
    }
    DonemPlaniDetay {
        int id PK
        int plan_id FK
        int ders_id FK
    }
    AI_Oneri {
        int id PK
        int ogrenci_id FK
        int plan_id FK "boş olabilir"
        string ozet
        string gerekce
        string uyari "boş olabilir"
        string durum "kullanıcı kararı"
        string model_surumu
        datetime olusturma_tarihi
    }
    AI_OneriDers {
        int oneri_id PK, FK
        int ders_id PK, FK
        string kaynak PK "ai veya kullanici"
    }
```

Diyagramın resim hali: [er-diyagrami.png](er-diyagrami.png)

**Gösterim:** PK birincil anahtar, FK yabancı anahtar, UK benzersiz alandır. `||--o{` "bire çok", `|o--o{` ise "bire çok, ama bağlantı boş olabilir" demektir.

## Veri sözlüğü

### Ogrenci

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| id | INTEGER | PK | Öğrenci kimliği |
| takma_ad | VARCHAR(50) | UK, NOT NULL | Sentetik takma ad; gerçek ad veya numara tutulmaz |
| hedef | TEXT | boş olabilir | Akademik hedef, örneğin "veri bilimi alanında uzmanlaşmak" |
| seviye | INTEGER | NOT NULL, 1-4 | Sınıf düzeyi |

### Ders

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| id | INTEGER | PK | Ders kimliği |
| kod | VARCHAR(10) | UK, NOT NULL | Ders kodu, örneğin BIL101 |
| ad | VARCHAR(100) | NOT NULL | Ders adı |
| akts | INTEGER | NOT NULL, > 0 | Dersin AKTS değeri |

### DersOnkosul

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| ders_id | INTEGER | PK, FK → Ders.id | Ön koşulu olan ders |
| onkosul_ders_id | INTEGER | PK, FK → Ders.id | Önce tamamlanması gereken ders |

İki alan birlikte birincil anahtardır. Bir ders kendisinin ön koşulu olamaz: `CHECK (ders_id <> onkosul_ders_id)`.

### Donem

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| id | INTEGER | PK | Dönem kimliği |
| yil | INTEGER | NOT NULL | Akademik yılın başlangıcı, örneğin 2026 |
| ad | VARCHAR(20) | NOT NULL | Güz veya Bahar |
| maks_akts | INTEGER | NOT NULL, > 0 | Dönemlik AKTS üst sınırı; örnek değer 30, varsayımsaldır |

`(yil, ad)` birlikte benzersizdir.

### DersKaydi

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| id | INTEGER | PK | Kayıt kimliği |
| ogrenci_id | INTEGER | FK → Ogrenci.id, NOT NULL | Dersi alan öğrenci |
| ders_id | INTEGER | FK → Ders.id, NOT NULL | Alınan ders |
| donem_id | INTEGER | FK → Donem.id, NOT NULL | Dersin alındığı dönem |
| durum | VARCHAR(20) | NOT NULL | `devam_ediyor`, `tamamlandi`, `basarisiz` |
| sonuc | VARCHAR(5) | boş olabilir | Harf notu; ders sürerken boştur |

`(ogrenci_id, ders_id, donem_id)` birlikte benzersizdir. Öğrenci bir dersi farklı dönemlerde tekrar alabilir, ama aynı dönemde aynı derse iki kez kaydedilemez.

### DonemPlani

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| id | INTEGER | PK | Plan kimliği |
| ogrenci_id | INTEGER | FK → Ogrenci.id, NOT NULL | Planın sahibi |
| donem_id | INTEGER | FK → Donem.id, NOT NULL | Planlanan dönem |
| durum | VARCHAR(20) | NOT NULL | `taslak`, `onaylandi` |

### DonemPlaniDetay

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| id | INTEGER | PK | Satır kimliği |
| plan_id | INTEGER | FK → DonemPlani.id, NOT NULL | Bağlı olduğu plan |
| ders_id | INTEGER | FK → Ders.id, NOT NULL | Plana eklenen ders |

`(plan_id, ders_id)` birlikte benzersizdir; aynı ders bir plana iki kez eklenemez.

### AI_Oneri

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| id | INTEGER | PK | Öneri kimliği |
| ogrenci_id | INTEGER | FK → Ogrenci.id, NOT NULL | Önerinin sunulduğu öğrenci |
| plan_id | INTEGER | FK → DonemPlani.id, boş olabilir | İlgili plan; plan oluşmadan öneri alınırsa boştur |
| ozet | TEXT | NOT NULL | Önerinin kısa metni |
| gerekce | TEXT | NOT NULL | Önerinin nedeni, kullanılan hedef ve bilgiler |
| uyari | TEXT | boş olabilir | Belirsizlik veya kural çelişkisi uyarısı |
| durum | VARCHAR(20) | NOT NULL | Kullanıcı kararı: `beklemede`, `kabul`, `ret`, `duzenlendi` |
| model_surumu | VARCHAR(50) | NOT NULL | Öneriyi üreten model ve sürümü |
| olusturma_tarihi | DATETIME | NOT NULL | Önerinin üretildiği zaman |

### AI_OneriDers

3. haftada `db/migration_002.sql` ile eklendi (P3-15, #23).

| Alan | Tip | Anahtar / kısıt | Açıklama |
|---|---|---|---|
| oneri_id | INTEGER | PK, FK → AI_Oneri.id | İlgili öneri |
| ders_id | INTEGER | PK, FK → Ders.id | Önerilen veya onun yerine seçilen ders |
| kaynak | VARCHAR(10) | PK, NOT NULL | `ai`: AI'nin önerdiği ders, `kullanici`: öneri düzenlenirken seçilen ders |

Üç alan birlikte birincil anahtardır. Tablo eklenmeden önceki örnek önerilerin burada satırı yoktur.

## Şartnamedeki modele göre değişiklikler

| Değişiklik | Gerekçe |
|---|---|
| `Ders.onkosul` yerine `DersOnkosul` tablosu | Bir dersin birden çok ön koşulu olabilir. Tek alanda liste tutmak 1NF'yi, dolayısıyla 3NF'yi bozar. |
| `DersKaydi.donem_id` | Dersin hangi dönemde alındığını gösterir; tekrar alınan dersleri ayırır ve aynı dönemde çift kaydı engeller. |
| `Donem.maks_akts` | AKTS sınırı kodda sabit kalmaz, veriden okunur (AC-03). |
| `AI_Oneri.uyari`, `model_surumu`, `olusturma_tarihi` | Uyarı alanı, model sürümü ve öneri geçmişi istenmektedir (şartname bölüm 5, P3-15). |
| `AI_OneriDers` tablosu | Önerilen ders yalnızca metinde geçmez, kural motoruna yeniden verilebilir ve düzenlemede neyin değiştiği görülür. |

## 3NF kontrolü

- **1NF:** Her alan tek değer tutar. Ön koşullar ve plan dersleri ayrı satırlardadır.
- **2NF:** Bileşik anahtarlı tablolar `DersOnkosul` ve `AI_OneriDers`'tir, ikisinin de anahtar dışında alanı yoktur.
- **3NF:** Ders adı ve AKTS yalnızca `Ders` tablosundadır. Planın toplam AKTS'si saklanmaz, hesaplanır.
- **Dikkat edilecek nokta:** `AI_Oneri.plan_id` doluyken öğrenciye plan üzerinden de ulaşılabilir. `plan_id` boş olabildiği için `ogrenci_id` bilinçli olarak tutulur; ikisi doluysa uygulama aynı öğrenciye ait olduklarını denetler.
