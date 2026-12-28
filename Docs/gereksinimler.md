# Gereksinimler ve Kabul Kriterleri

> İlgili görev: P3-02 (#2). Kaynak: Proje 3 Teknik Şartname, bölüm 2, 3 ve 6.

Durum sütunu 2. haftanın sonunu gösterir.

## Fonksiyonel gereksinimler

### Profil, ders ve plan yönetimi

| No | Gereksinim | Ölçülebilir kabul kriteri | AC | Durum |
|---|---|---|---|---|
| FR-01 | Öğrenci akademik profili oluşturulur ve düzenlenir. | Takma ad, hedef ve seviye kaydedilir, sayfa yenilenince aynı değerler gelir. Aynı takma ad ikinci kez kaydedilemez. | AC-08 | Hazır |
| FR-02 | Ders, dönem, AKTS ve ön koşul bilgileri yönetilir. | Dört bilgi için ekleme, okuma ve silme, ders ve dönem için güncelleme çalışır. Ön koşul döngüsü reddedilir. | AC-08 | API hazır, ekranı yok |
| FR-03 | Tamamlanan ve planlanan dersler görüntülenir. | Örnek öğrencinin bütün ders kayıtları duruma göre ayrılmış gösterilir. Kayıtlı planlardaki dersler "Planlanan" altında yer alır. | AC-01 | Hazır |
| FR-04 | Dönem planı oluşturulur ve veri tabanına kaydedilir. | Kaydedilen plan sayfa yenilenince aynı dönem, durum ve derslerle açılır. Hatalı istekte yarım kayıt kalmaz. | AC-01 | Hazır |
| FR-10 | Plan ve geçmiş, danışman ve öğrenci bakış açısıyla gösterilebilir. | Danışman ekranında seçilen öğrencinin geçmişi, planları ve ihlalleri görünür, düzenleme düğmesi bulunmaz. | AC-07 | Tasarım |

### Kural denetimi (deterministik, AI kullanmaz)

| No | Gereksinim | Ölçülebilir kabul kriteri | AC | Durum |
|---|---|---|---|---|
| FR-05 | Deterministik kural motoru ön koşulu ve dönem yükünü denetler. | Örnek planlardan 1 numaralı geçerli, 2 numaralı eksik ön koşullu, 3 numaralı 31/30 AKTS ile ihlalli bulunur. Aynı girdi her zaman aynı sonucu verir. İhlalli plan onaylanamaz. | AC-02, AC-03, AC-05 | Hazır |

### AI önerisi (tavsiye, karar vermez)

| No | Gereksinim | Ölçülebilir kabul kriteri | AC | Durum |
|---|---|---|---|---|
| FR-06 | AI, öğrencinin hedefine ve kayıtlarına bağlı gerekçeli öneri üretir. | Hedefi dolu bir öğrenci için en az 1 öneri gelir. Her önerinin gerekçesi doludur ve hedefe veya tamamlanan bir derse dayanır. | AC-04 | Tasarım |
| FR-07 | AI önerisi tavsiye olarak sunulur; kullanıcı reddedebilir veya düzenleyebilir. | Her öneride "Tavsiye" etiketi ile kabul, düzenle ve reddet seçenekleri bulunur. Kullanıcı seçmeden plan değişmez. | AC-05 | Tasarım |
| FR-08 | AI önerileri, gerekçeleri ve kullanıcı kararları saklanır. | Sayfa yenilenince önerinin metni, gerekçesi, model sürümü ve kararı geri okunur. | AC-07 | Tablo hazır |
| FR-09 | Öneri üretilemezse kullanıcıyı bilgilendiren güvenli hata akışı vardır. | [ai-tasarimi.md](ai-tasarimi.md) içindeki her hata hâlinde Türkçe mesaj çıkar ve plan kaydetme çalışmaya devam eder. | AC-06 | Tasarım |

## Fonksiyonel olmayan gereksinimler

| No | Gereksinim | Ölçülebilir kabul kriteri | AC | Durum |
|---|---|---|---|---|
| NFR-01 | Mobil ve masaüstüne uyumlu tasarım, okunabilir formlar. | 360 px ve 1200 px genişlikte yatay kaydırma çıkmaz. Her form alanının etiketi vardır. | AC-01 | Hazır |
| NFR-02 | API anahtarları istemci kodunda veya GitHub'da bulunmaz. | `arayuz/` klasöründe ve Git geçmişinde anahtar yoktur. `.env` dosyası `.gitignore` içindedir. | AC-08 | Şu an anahtar yok |
| NFR-03 | Gerçek öğrencilerin hassas bilgileri kullanılmaz. | Örnek veride yalnızca takma ad vardır. Profil formu gerçek ad yazılmaması için uyarır. | AC-08 | Hazır |
| NFR-04 | AI çıktısı kural denetiminden geçmeden kabul edilmez. | Ön koşulu eksik veya AKTS'yi aşan öneri, FR-05'teki motorla işaretlenir ve uyarısız gösterilmez. | AC-05 | Kural motoru hazır |
| NFR-05 | AI kesintisinde manuel planlama çalışır. | AI kapalıyken plan oluşturma, denetleme ve kaydetme tamamlanır. | AC-06 | Planlama AI'siz çalışıyor, kesinti 3. haftada sınanacak |
| NFR-06 | Öneride hangi hedef ve bilgilerin kullanıldığı belirtilir. | Her öneride kullanılan bilgiler listesi en az 1 öge içerir ve ekranda görünür. | AC-04 | Tasarım |

## Kabul kriterleri

| No | Beklenen sonuç | İlgili gereksinim |
|---|---|---|
| AC-01 | Plan, sayfa yenilendikten sonra kayıtlı kalır. | FR-03, FR-04, NFR-01 |
| AC-02 | Eksik ön koşul uyarı üretir. | FR-05 |
| AC-03 | AKTS sınırını aşan plan işaretlenir. | FR-05 |
| AC-04 | AI, profille ilgili ve gerekçeli en az bir öneri üretir. | FR-06, NFR-06 |
| AC-05 | Yanlış AI önerisini kural denetimi yakalar. | FR-05, FR-07, NFR-04 |
| AC-06 | AI kapalıyken manuel planlama sürer. | FR-09, NFR-05 |
| AC-07 | Öneri geçmişi ve kullanıcı kararı geri okunur. | FR-08, FR-10 |
| AC-08 | Repo temiz kurulumda örnek veriyle çalışır ve gizli anahtar içermez. | FR-01, FR-02, NFR-02, NFR-03 |
