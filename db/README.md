# DersRota Veritabanı

İlgili görev: P3-07 (#7). Tasarım: [Docs/er-diyagrami.md](../Docs/er-diyagrami.md)

| Dosya | Görevi |
|---|---|
| `schema.sql` | Tablolar, anahtarlar ve bütünlük kısıtları (ilk migration, sürüm 1) |
| `seed.sql` | Sentetik örnek veri |
| `init_db.py` | Veritabanını kurar, örnek veriyi yükler ve ilişkileri doğrular |

## Kurulum

Python 3 yeterlidir, ek paket gerekmez. Proje klasöründe:

```
python db/init_db.py
```

Komut `db/db.sqlite3` dosyasını oluşturur ve kontrol sonuçlarını yazdırır. Var olan veritabanını silip baştan kurmak için `python db/init_db.py --sifirla` kullanılır. `db.sqlite3` üretilen bir dosyadır; `.gitignore` içindedir ve repoya yüklenmez.

## Örnek veri

Öğrenciler yalnızca takma adla tutulur. Dersler, AKTS değerleri, notlar ve sınırlar varsayımsaldır.

| Öğrenci | Örnek durum |
|---|---|
| `ogrenci_a` | Kurallara uygun plan (14 AKTS) |
| `ogrenci_b` | Ön koşulu eksik plan, **bilerek hatalı** (AC-02) |
| `ogrenci_c` | 31 AKTS'lik plan, sınır 30, **bilerek hatalı** (AC-03); BIL102'yi ikinci alışında geçmiştir |
| `ogrenci_d` | Hedefi, kaydı ve planı olmayan boş profil |

`AI_Oneri` satırları elle yazılmış örneklerdir, gerçek model çıktısı değildir.

## Geliştiriciler için notlar

- SQLite'ta yabancı anahtarlar varsayılan olarak kapalıdır. API her bağlantıda `PRAGMA foreign_keys = ON` çalıştırmalıdır.
- Ön koşul ve AKTS sınırı bir planın kaydedilmesini engellemez; bunları kural motoru denetleyecektir (P3-10).
- Ön koşul döngüsünü (A → B → A) şema engellemez. `init_db.py` örnek veride döngü olmadığını kontrol eder; yeni ön koşul eklenirken API de kontrol etmelidir.
- Bir önerinin planı ile öğrencisinin eşleştiğini uygulama denetler.
