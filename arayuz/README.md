# DersRota Arayüzü

İlgili görev: P3-09 (#9). Sade HTML, CSS ve JavaScript ile yazılmıştır, ek paket veya derleme gerektirmez.

| Dosya | Görevi |
|---|---|
| `giris.html`, `giris.js` | Açılıştaki rol seçimi |
| `rol.js` | Rol seçilmeden veya başka rolle açılan sayfayı girişe yönlendirir. Güvenlik sağlamaz, yalnızca ekranları ayırır |
| `index.html` | Öğrenci ekranının bölümleri ve formları |
| `stil.css` | Görünüm, mobil ve masaüstü düzeni |
| `ayarlar.js` | API adresi (yalnızca burada yazılır) |
| `ortak.js` | API isteği, mesajlar ve ortak yardımcılar |
| `profil.js` | Öğrenci listesi ve profil formu |
| `akademik-durum.js` | Tamamlanan, devam eden, başarısız ve planlanan dersler |
| `plan.js` | Dönem planı, denetim sonucu, kaydetme ve silme |
| `oneri.js` | AI önerileri, karar düğmeleri ve öneri geçmişi (P3-14, #19) |
| `uygulama.js` | Sayfanın açılışı ve öğrenci değiştirme |
| `danisman.html`, `danisman.js` | Danışman görünümü: geçmiş, planlar, ihlaller ve öneri kararları, yalnızca okunur (FR-10) |
| `yonetim.html`, `yonetim.js` | Ders, ön koşul, dönem ve ders kaydı yönetimi (FR-02) |

Kurallar JavaScript'te yazılı değildir. Plan her değiştiğinde API'ye gönderilir ve `api/kural_motoru.py` sonucu gösterilir.

## Kurulum (Windows)

Komut İstemi'ni (cmd) proje kök klasöründe açın. Bu adımlar bir kez yapılır:

```
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python db/init_db.py
```

`db.sqlite3 zaten var` mesajı çıkarsa veri tabanını silmeden yeni sürüme geçirin:

```
python db/guncelle.py
```

AI önerisi için ayrıca `.env` dosyası gerekir: [Docs/ai-kullanimi.md](../Docs/ai-kullanimi.md). Dosya yoksa öneri dışındaki her şey çalışır.

## Çalıştırma

İki ayrı Komut İstemi penceresi gerekir. İkisini de proje kök klasöründe açın ve açık bırakın.

**1. pencere, API:**

```
.venv\Scripts\activate
python -m uvicorn api.main:app --reload
```

**2. pencere, arayüz:**

```
.venv\Scripts\activate
python -m http.server 5500 --directory arayuz
```

Tarayıcıda http://127.0.0.1:5500 adresini açın. Durdurmak için iki pencerede de `Ctrl + C` tuşlarına basın.

Arayüz 5500 portunda çalışmalıdır, çünkü API yalnızca bu porttan gelen isteklere izin verir. `index.html` dosyasını çift tıklayarak açmak bu yüzden çalışmaz.

## Deneme

1. `ogrenci_b` öğrencisini seçin.
2. Plana BIL201 ekleyin. "BIL102 ön koşulu eksik" ihlali görünür.
3. BIL201'i çıkarın, SEC101 ekleyin. Plan kurallara uygun olur.
4. **Planı kaydet** düğmesine basın ve sayfayı yenileyin. Plan geri gelir.

AKTS aşımını görmek için `ogrenci_c` öğrencisini seçip Plan 3'ü açın.

## Sorun giderme

| Mesaj | Çözüm |
|---|---|
| API'ye ulaşılamıyor | 1. pencerenin açık olduğunu ve adresin 5500 portu olduğunu kontrol edin |
| Veri tabanı bulunamadı | `python db/init_db.py` çalıştırın |
| Veri tabanı eski sürümde | `python db/guncelle.py` çalıştırın |
| AI servisi ayarlanmamış | `.env` dosyasını oluşturup API'yi yeniden başlatın |

## 2. haftada eklenen API uçları

Ayrıntılı denemek için: http://127.0.0.1:8000/docs

| Yol | Yöntem | Görevi |
|---|---|---|
| `/ogrenciler/{id}/kayitlar` | GET | Öğrencinin ders kayıtları |
| `/kayitlar` | POST | Ders kaydı ekler |
| `/kayitlar/{id}` | PUT, DELETE | Kaydı günceller, siler |
| `/ogrenciler/{id}/planlar` | GET | Öğrencinin planları |
| `/planlar` | POST | Plan ve derslerini kaydeder |
| `/planlar/{id}` | GET, PUT, DELETE | Planı okur, günceller, siler |
| `/planlar/{id}/denetim` | GET | Kayıtlı planı denetler |
| `/planlar/denetle` | POST | Planı kaydetmeden denetler |

**POST /planlar**, yanıt 201:

```json
{"ogrenci_id": 1, "donem_id": 6, "ders_idler": [9, 17], "durum": "taslak"}
```

**POST /kayitlar**, yanıt 201:

```json
{"ogrenci_id": 4, "ders_id": 17, "donem_id": 5, "durum": "tamamlandi", "sonuc": "AA"}
```

İhlali olan plan taslak olarak kaydedilir. `"durum": "onaylandi"` gönderilirse 409 döner.

## 3. haftada eklenen API uçları

| Yol | Yöntem | Görevi |
|---|---|---|
| `/oneriler` | POST | AI'den öneri ister, denetler ve kaydeder |
| `/oneriler/{id}/karar` | PUT | Kabul, ret veya düzenleme kararını kaydeder |
| `/ogrenciler/{id}/oneriler` | GET | Öneri geçmişi, en yeni önce |

**POST /oneriler**, yanıt 201. `plan_id` isteğe bağlıdır:

```json
{"ogrenci_id": 1, "donem_id": 6, "ders_idler": [17], "plan_id": null}
```

**PUT /oneriler/{id}/karar**, yanıt 200. `ders_id` yalnızca `duzenlendi` kararında gerekir:

```json
{"karar": "duzenlendi", "donem_id": 6, "ders_idler": [17], "ders_id": 10}
```

Ders o anki plana eklenemiyorsa 409 döner ve karar kaydedilmez. Bu uç planı değiştirmez: dersi ekrandaki plana arayüz ekler, plan her zamanki gibi kaydedilir.
