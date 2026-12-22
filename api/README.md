# DersRota API

İlgili görev: P3-08 (#8). Öğrenci, ders, dönem ve ön koşul kayıtlarını yöneten FastAPI uygulaması.

| Dosya | Görevi |
|---|---|
| `main.py` | Uygulama, CORS ayarı ve Türkçe hata mesajları |
| `veritabani.py` | Her istek için SQLite bağlantısı |
| `modeller.py` | Gelen ve giden verinin biçimi ve sınırları |
| `rotalar/` | Öğrenci, ders (ön koşullarla birlikte) ve dönem uçları |

## Kurulum (Windows)

Komut İstemi'ni (cmd) proje kök klasöründe açın:

```
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python db/init_db.py
```

`db.sqlite3 zaten var` mesajı çıkarsa veri tabanı hazırdır, devam edin.

## Çalıştırma

```
python -m uvicorn api.main:app --reload
```

- API: http://127.0.0.1:8000
- Uçları tarayıcıdan denemek için: http://127.0.0.1:8000/docs
- Durdurmak için: `Ctrl + C`

## Test

```
python -m pytest
```

Testler geçici bir veri tabanı kullanır, `db/db.sqlite3` dosyasına dokunmaz.

## Uçlar

| Yol | Yöntemler |
|---|---|
| `/saglik` | GET |
| `/ogrenciler`, `/dersler`, `/donemler` | GET (liste), POST |
| `/ogrenciler/{id}`, `/dersler/{id}`, `/donemler/{id}` | GET, PUT, DELETE |
| `/dersler/{id}/onkosullar` | GET, POST |
| `/dersler/{id}/onkosullar/{onkosul_id}` | DELETE |

PUT kaydın tamamını değiştirir. Örneğin öğrenci güncellenirken `hedef` gönderilmezse boşaltılır.
Bir öğrenci silinince ders kayıtları, planları ve AI önerileri de silinir.

## Örnek istekler

`/docs` sayfasında ilgili ucu açıp **Try it out** düğmesine basın, gövdeyi yapıştırıp **Execute** deyin.

**POST /ogrenciler**, yanıt 201:

```json
{"takma_ad": "ogrenci_e", "hedef": "Mobil geliştirici olmak", "seviye": 1}
```

**POST /dersler**, yanıt 201:

```json
{"kod": "BIL305", "ad": "Mobil Programlama", "akts": 5}
```

**POST /donemler**, yanıt 201:

```json
{"yil": 2027, "ad": "Güz", "maks_akts": 30}
```

**POST /dersler/10/onkosullar**, yanıt 201 (BIL204 dersine BIL101 ön koşulunu ekler):

```json
{"onkosul_ders_id": 1}
```

**POST /dersler/1/onkosullar**, yanıt 409 (BIL102 zaten BIL101'i gerektirir, döngü oluşur):

```json
{"onkosul_ders_id": 2}
```

Komut İstemi'nden örnek:

```
curl http://127.0.0.1:8000/dersler/2/onkosullar
curl -X POST http://127.0.0.1:8000/dersler -H "Content-Type: application/json" -d "{\"kod\": \"BIL306\", \"ad\": \"Bulut Sistemleri\", \"akts\": 5}"
```

## Durum kodları

Hatalar her zaman `{"detail": "Türkçe açıklama"}` biçiminde döner.

| Kod | Anlamı |
|---|---|
| 200 / 201 / 204 | Başarılı okuma veya güncelleme / ekleme / silme |
| 404 | Kayıt bulunamadı |
| 409 | Kayıt tekrar ediyor, başka yerde kullanılıyor veya ön koşul döngüsü oluşuyor |
| 422 | Geçersiz giriş (ders kendisinin ön koşulu yapılmak istenirse de) |
| 500 | Beklenmeyen veri tabanı hatası (ayrıntı yalnızca sunucu günlüğünde) |
| 503 | Veri tabanı dosyası yok, `python db/init_db.py` çalıştırılmalı |
