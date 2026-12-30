# Kabul Testi Matrisi

> İlgili görev: P3-19. Gereksinimler: [gereksinimler.md](gereksinimler.md). Yalnızca gerçekten çalıştırılan testlerin sonucu yazılmıştır.

**Tarih:** 30 Aralık 2026  
**Ortam:** Windows 11, Python 3.11, Google Chrome. Temiz bir kopyada, yeni kurulan veri tabanıyla.  
**Çalıştıran:** Testleri AI kod ajanı (Claude) çalıştırdı. AC-05 ve AC-07 için örnek yanıt (`AI_SAHTE=1`), AC-04 için gerçek AI kullanıldı.

**Özet:** Otomatik testlerde 178/178, tarayıcı kontrollerinde 49/49 geçti.

## Kabul kriterleri

| AC | Gereksinim | Yapılan | Gerçekleşen | Otomatik test | Sonuç |
|---|---|---|---|---|---|
| AC-01 | FR-03, FR-04 | `ogrenci_a` için SEC101 ile plan kaydedildi, sayfa yenilendi | Plan aynı dersle açıldı | `test_planlar.py` | Geçti |
| AC-02 | FR-05 | `ogrenci_b` planına BIL201 eklendi | "BIL102 ön koşulu eksik", plan onaylanamadı | `test_kural_motoru.py` | Geçti |
| AC-03 | FR-05 | `ogrenci_c`, Plan 3 açıldı | 31/30 AKTS ihlali göründü | `test_kural_motoru.py` | Geçti |
| AC-04 | FR-06, NFR-06 | Gerçek AI ile 6 vaka, ikişer kez: Groq (28 Aralık) ve yerel model (30 Aralık). Ekranda da yerel modelle öneri istendi | Her çalıştırmada gerekçeli öneri geldi. Yerel modelin gerekçeleri zayıf | [ai-degerlendirme.md](ai-degerlendirme.md) | Geçti |
| AC-05 | FR-05, FR-07, NFR-04 | Ön koşulu eksik BIL202 önerildi | İhlal yazıldı, "Kabul et" kapalı kaldı | `test_oneriler.py` | Geçti |
| AC-06 | FR-09, NFR-05 | AI ayarı yokken öneri istendi, sonra elle plan kaydedildi | Anlaşılır mesaj çıktı, plan kaydedildi | `test_ai_servisi.py`, `test_oneriler.py` | Geçti |
| AC-07 | FR-08, FR-10 | Bir öneri kabul, biri reddedildi, sayfa yenilendi | İki karar da öğrenci ekranında geri geldi, ret danışman ekranında da görüldü | `test_oneriler.py`, `test_danisman.py` | Geçti |
| AC-08 | FR-01, FR-02, NFR-02, NFR-03 | Repo klonlandı, `db/init_db.py` çalıştırıldı, Git geçmişinde yaygın anahtar biçimleri arandı | 21/21 kontrol geçti, anahtar bulunmadı | `test_api.py` | Geçti |

## Rol seçimi

| Yapılan | Gerçekleşen | Sonuç |
|---|---|---|
| Üç sayfa da rol seçilmeden açıldı | Rol seçim ekranına yönlendirildi | Geçti |
| Danışman rolüyle yönetim sayfası açıldı | Rol seçim ekranına yönlendirildi | Geçti |
| Rol seçilip sayfa yenilendi | Rol korundu | Geçti |

## Profil (FR-01)

| Yapılan | Gerçekleşen | Sonuç |
|---|---|---|
| Kayıtlı profil açılıp hedefi değiştirildi | Yeni hedef özet satırında göründü | Geçti |
| Yeni profil oluşturuldu | Boş dönem planıyla açıldı | Geçti |

## Danışman ekranı (FR-10)

![Danışman görünümü](ekran-goruntuleri/danisman.png)

| Yapılan | Gerçekleşen | Sonuç |
|---|---|---|
| `ogrenci_c` seçildi | Geçmiş, plan, ihlal ve öneri kararı birlikte göründü | Geçti |
| Boş profil (`ogrenci_d`) ve olmayan öğrenci açıldı | Açıklayıcı mesajlar çıktı | Geçti |
| Ekranın gönderdiği istekler izlendi | Hepsi GET, hiçbir kayıt değişmedi | Geçti |
| API kapatılıp açıldı | Hata mesajı çıktı, "Yeniden dene" ile ekran açıldı | Geçti |
| 360 px ve 1200 px genişlik (NFR-01) | Öğrenci ve danışman ekranında yatay kaydırma yok | Geçti |

## Yönetim ekranı (FR-02)

![Yönetim ekranı](ekran-goruntuleri/yonetim.png)

| Yapılan | Gerçekleşen | Sonuç |
|---|---|---|
| Ders ve dönem eklendi, güncellendi, silindi | Liste her seferinde güncellendi | Geçti |
| Ön koşul eklendi, ardından döngü oluşturacak ön koşul denendi | İlki eklendi, döngü reddedildi | Geçti |
| Kayıtlarda kullanılan ders silinmek istendi | "Silinemez" mesajı çıktı | Geçti |
| Öğrenciye ders kaydı eklendi, silindi | Kayıt listede göründü, sonra kalktı | Geçti |

## Açık kusurlar

**Açık kritik kusur yok.** 2. haftada bulunan üç kusur giderildi:

| Kusur | Yapılan |
|---|---|
| Dönem sınırı sonradan düşürülürse onaylı plan ihlalli kalıyordu | Plan kendiliğinden değişmez, ama öğrenci planı açınca uyarılır ve danışman ekranı planı işaretler |
| Dönem yılı için sınır yoktu | 2000-2100 dışı reddedilir |
| Liste içindeki hatada alan adı yerine sıra numarası yazıyordu | Alan adı yazılır |

## Bilinen sınırlar

- Ders saati çakışması denetlenmez ([akademik-kurallar.md](akademik-kurallar.md), Kural 5).
- Giriş sistemi yoktur: rol seçimi ekranları ayırır, ama parola olmadığı için herkes her rolü seçebilir. Bütün veriler sentetiktir.
- Gerçek telefon, Firefox ve Safari denenmedi.
