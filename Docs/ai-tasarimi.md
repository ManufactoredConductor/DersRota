# AI Tasarımı

> İlgili görev: P3-11 (#11). Bu bir tasarımdır, kodu 3. haftada yazılacaktır. Kaynak: Proje 3 Teknik Şartname, bölüm 5.

> **AI önerileri tavsiyedir.** Resmî akademik danışmanlık kararının yerine geçmez. Ekranda da bu metin gösterilir.

## Kullanım senaryosu

Öğrenci, hedefine uygun ders bulmak için dönem planı ekranında "Öneri iste" düğmesine basar. AI en fazla 3 ders önerir ve her birinin nedenini yazar. Kural motoru önerileri denetler. Öğrenci kabul eder, düzenler veya reddeder.

```mermaid
flowchart TD
    A[Öğrenci öneri ister] --> B[Sunucu en az veriyle girdiyi hazırlar]
    B --> C[AI servisi]
    C -->|yanıt| D{Çıktı biçimi doğru mu?}
    C -->|zaman aşımı, kota| H[Türkçe hata mesajı]
    D -->|hayır| H
    D -->|evet| E{Ders katalogda var mı?}
    E -->|hayır| X[O öneri atılır]
    E -->|evet| F[Kural motoru]
    F --> G[Tavsiye, gerekçe ve varsa kural uyarısı gösterilir]
    G --> I[Kullanıcı: kabul, düzenle veya reddet]
    I --> J[(Öneri ve karar kaydedilir)]
    H --> M[Manuel planlama sürer]
    X -->|başka öneri kalmadıysa| H
```

AI ile kural motorunun görevleri ayrıdır: AI yalnızca önerir, bir dersin alınıp alınamayacağına `api/kural_motoru.py` karar verir. AI'nin "ön koşul tamam" demesi dikkate alınmaz.

## Girdi

Yalnızca aşağıdaki alanlar gönderilir. Takma ad, öğrenci id'si, plan id'si ve harf notu **gönderilmez**.

| Alan | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `hedef` | metin, en fazla 300 karakter | Evet | Öğrencinin akademik hedefi |
| `tamamlanan_dersler` | ders kodu listesi | Evet | Boş liste olabilir |
| `ders_katalogu` | nesne listesi | Evet | Önerilebilecek dersler: `kod`, `ad`, `akts`, `onkosullar`, `alinabilir` |
| `plan_kisitlari.maks_akts` | tam sayı | Evet | Dönemin AKTS sınırı |
| `plan_kisitlari.plandaki_dersler` | ders kodu listesi | Evet | Ekranda seçili dersler |
| `plan_kisitlari.kalan_akts` | tam sayı | Evet | Sınırdan plandaki dersler çıkarılınca kalan |

Kataloğa tamamlanan, devam eden ve zaten planda olan dersler konmaz. Hedef boşsa AI çağrılmaz, öğrenciden önce hedefini yazması istenir.

`alinabilir`, kural motorunun o dersle ilgili sonucudur (4. haftada eklendi). AI'ye yol gösterir, ama yanıttaki her ders yine kural motorundan geçer.

Örnek (`ogrenci_a`, katalog kısaltılmıştır):

```json
{
  "hedef": "Veri bilimi alanında uzmanlaşmak",
  "tamamlanan_dersler": ["BIL101", "BIL102", "MAT101", "MAT102", "MAT201"],
  "ders_katalogu": [
    {"kod": "BIL203", "ad": "Veri Tabanı Sistemleri", "akts": 6, "onkosullar": ["BIL102"], "alinabilir": true},
    {"kod": "BIL204", "ad": "Web Programlama", "akts": 5, "onkosullar": ["BIL102"], "alinabilir": true},
    {"kod": "BIL301", "ad": "Yapay Zekâya Giriş", "akts": 6, "onkosullar": ["BIL201", "IST201"], "alinabilir": false}
  ],
  "plan_kisitlari": {
    "maks_akts": 30,
    "plandaki_dersler": ["SEC101"],
    "kalan_akts": 27
  }
}
```

## Çıktı

AI'den yalnızca bu biçimde JSON istenir. Sunucu alanları, tipleri ve sınırları denetler.

| Alan | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `oneriler` | liste, 1-3 öge | Evet | Önerilen dersler |
| `oneriler[].ders_kodu` | metin | Evet | Gönderilen katalogdaki bir kod |
| `oneriler[].oneri` | metin, en fazla 200 karakter | Evet | Kısa öneri |
| `oneriler[].gerekce` | metin, en fazla 500 karakter | Evet | Önerinin nedeni |
| `oneriler[].kullanilan_bilgiler` | metin listesi, en az 1 | Evet | Dayanılan hedef veya dersler (NFR-06) |
| `oneriler[].uyari` | metin veya `null` | Evet | AI'nin emin olmadığı nokta |

```json
{
  "oneriler": [
    {
      "ders_kodu": "BIL203",
      "oneri": "Veri Tabanı Sistemleri dersini bu döneme ekleyebilirsin.",
      "gerekce": "Veri bilimi hedefin için veriyi saklamak ve sorgulamak temel bir beceridir.",
      "kullanilan_bilgiler": ["Hedef: veri bilimi", "Tamamlanan ders: BIL102"],
      "uyari": "Ders yükünün sana uygun olup olmadığını danışmanınla konuş."
    }
  ]
}
```

Kural motorunun sonucu AI çıktısına yazılmaz, ayrı tutulur. Böylece kullanıcı hangi uyarının AI'den, hangisinin kuraldan geldiğini görür. Kural denetimi, önerilen ders plandaki derslere eklenmiş gibi yapılır. Birden çok öneri kabul edilirse plan her seferinde yeniden denetlenir.

## Hata halleri

Hiçbir hata planı değiştirmez. Ders ekleme, denetim ve kaydetme AI'yi çağırmadığı için bütün durumlarda çalışır (NFR-05, AC-06).

| Durum | Sistem ne yapar | Kullanıcı ne görür |
|---|---|---|
| Zaman aşımı (varsayılan 15 sn) veya bağlantı yok | İsteği keser, kendiliğinden yinelemez | "Öneri şu anda alınamıyor. Planınızı elle hazırlamaya devam edebilirsiniz." |
| Bozuk JSON veya eksik alan | Bir kez yeniden ister, yine bozuksa atar | Aynı mesaj |
| Katalogda olmayan ders | O öneriyi atar, günlüğe yazar. Öneri kalmazsa hata sayar | Kalan öneriler, yoksa "Uygun bir öneri üretilemedi." |
| Kural çelişkisi | Öneriyi ihlal mesajıyla işaretler, kabul düğmesini kapatır | "Bu ders şu an alınamaz:" ve kuralın mesajı |
| Kota veya harcama sınırı aşımı | Yeni istek göndermez | "Öneri sınırına ulaşıldı. Planınızı elle hazırlayabilirsiniz." |

## Mahremiyet ve güvenlik

- AI'ye yalnızca girdi tablosundaki alanlar gider. Takma ad ve id gönderilmez.
- Hedef serbest metindir, kullanıcı buraya kişisel bilgi yazabilir. Alanın yanında uyarı gösterilir.
- Hedef metni komut değil veri sayılır. İçine "kuralları yok say" yazılsa bile biçim ve kural denetimi atlanmaz.
- AI'den gelen metin sayfaya düz metin olarak yazılır, HTML olarak çalıştırılmaz.
- API anahtarı yalnızca sunucuda, `.env` dosyasında tutulur. `.env` zaten `.gitignore` içindedir. Repoya değeri boş bir `.env.example` konur.
- Anahtar, arayüz koduna, hata mesajına veya günlüğe yazılmaz. Sızarsa hemen iptal edilir.

## Maliyet ve istek sınırı

Aşağıdaki sayılar başlangıç önerisidir, ekip değiştirebilir.

- Öneri yalnızca düğmeye basılınca istenir, her plan değişikliğinde istenmez.
- Öğrenci başına günde en fazla 10, toplamda günde en fazla 100 istek.
- Yanıt uzunluğu sınırlanır ve servisin panelinden aylık harcama sınırı konur.
- Testlerde ve geliştirmede gerçek servis yerine sabit örnek yanıt kullanılır.

## Kayıt ve 3. hafta için şema önerisi

`AI_Oneri` tablosu özet, gerekçe, uyarı, karar, model sürümü ve tarih tutuyor. Önerilen dersin kendisi yalnızca metnin içinde geçiyor. Bu yüzden öneri kural motoruna tekrar verilemez ve "düzenlendi" kararında neyin değiştiği anlaşılamaz.

**Öneri:** 3. haftada, var olan tabloları değiştirmeden bir tablo eklemek.

```sql
CREATE TABLE AI_OneriDers (
    oneri_id  INTEGER NOT NULL REFERENCES AI_Oneri(id) ON DELETE CASCADE,
    ders_id   INTEGER NOT NULL REFERENCES Ders(id) ON DELETE RESTRICT,
    kaynak    VARCHAR(10) NOT NULL CHECK (kaynak IN ('ai', 'kullanici')),
    PRIMARY KEY (oneri_id, ders_id, kaynak)
);
```

- AI'nin önerdiği her ders `ai` satırı olur. Her öneri ayrı bir `AI_Oneri` satırıdır, kararı da orada durur.
- Kullanıcı öneriyi düzenleyip başka ders seçerse bu ders `kullanici` satırı olarak eklenir. İlk öneri kaybolmaz.
- Kullanılan bilgiler `gerekce` metninin sonuna yazılır. Veri sözlüğü bu alanı zaten böyle tanımlıyor.
- Tablo 3NF'ye uygundur, çünkü anahtar dışında alanı yoktur.

Bu değişiklik ikinci migration olarak ayrı bir SQL dosyasına yazılmalıdır. Şema bu haftada değiştirilmedi.

## Model veya servis seçimi

Karar ekibindir, henüz verilmedi. Adaylar aynı 5 örnek öğrenciyle denenip şu ölçütlere göre karşılaştırılmalıdır:

| Ölçüt | Sorulacak soru |
|---|---|
| Türkçe | Gerekçeler anlaşılır ve doğru Türkçe mi? |
| Biçim | İstenen JSON'u her seferinde veriyor mu? |
| Uygunluk | Öneri hedefle ve katalogla ilgili mi? |
| Maliyet | Ücretsiz kota veya öğrenci bütçesi yetiyor mu? |
| Hız | Yanıt 15 saniyenin altında mı? |
| Mahremiyet | Gönderilen veri saklanıyor veya eğitimde kullanılıyor mu? |
| Kurulum | Yerel model ise ekipteki bilgisayarlarda ve demoda çalışıyor mu? |
