# DersRota: AI Destekli Akademik Planlama Sistemi

DersRota, öğrencinin aldığı dersleri, akademik hedefini ve dönem planını yönetebildiği bir web uygulamasıdır. Yapay zekâ gerekçeli ders önerileri sunar; ön koşul ve AKTS kurallarını ise yapay zekâdan bağımsız bir kural motoru denetler.

> AI önerileri tavsiye niteliğindedir, resmî akademik danışmanlık kararının yerine geçmez. Projedeki akademik kurallar örnektir ve yalnızca sentetik veri kullanılır.

**Durum:** Analiz ve tasarım aşaması. Kurulum adımları kod eklendikçe yazılacaktır.

## Ekip (Proje 3, Grup 2)

| Üye | Rol |
|---|---|
| Yusuf | Lider |
| Yunus Emre | Analist |
| Nilay | Dokümantasyon |
| Çağrı | Test |

Görevler [GitHub issue panosunda](https://github.com/ManufactoredConductor/DersRota/issues) izlenir.

## MVP tanımı

**Hedef kullanıcı:** Dönem planını hazırlayan öğrenci.

**MVP hedefi:** Öğrenci profilini girer, bir dönem planı oluşturur, planın kurallara uygunluğunu görür ve AI'den gerekçeli bir öneri alıp kabul eder, düzenler veya reddeder.

### MVP kapsamı

| Özellik | Gereksinim | Tamamlandı sayılma ölçütü |
|---|---|---|
| Öğrenci profili oluşturma ve düzenleme | FR-01 | Hedef ve seviye kaydedilip geri okunur |
| Ders, dönem, AKTS ve ön koşul yönetimi | FR-02 | Ekleme, okuma, güncelleme ve silme çalışır |
| Tamamlanan ve planlanan dersleri görme | FR-03 | Örnek öğrencinin dersleri listelenir |
| Dönem planı oluşturma ve kaydetme | FR-04 | Sayfa yenilenince plan kayıtlı kalır (AC-01) |
| Ön koşul ve AKTS denetimi | FR-05 | Eksik ön koşul ve AKTS aşımı işaretlenir (AC-02, AC-03) |
| Gerekçeli AI önerisi | FR-06 | Profille ilgili en az bir gerekçeli öneri üretilir (AC-04) |
| Öneriyi kabul, ret veya düzenleme | FR-07 | Öneri tavsiye olarak etiketlenir ve kural denetiminden geçer (AC-05) |
| Öneri geçmişini saklama | FR-08 | Öneri ve kullanıcı kararı geri okunur (AC-07) |
| AI hatasında güvenli akış | FR-09 | AI kapalıyken manuel planlama çalışır (AC-06) |

### MVP sonrası

- Danışman bakış açısıyla plan ve geçmiş görüntüleme (FR-10). Şartnamede yer aldığı için MVP biter bitmez, teslimden önce eklenecektir.
- PWA özellikleri: ana ekrana ekleme, çevrimdışı plan görüntüleme, bildirim (isteğe bağlı bonus).

### Kapsam dışı

- Gerçek öğrenci verisi ve üniversite bilgi sistemi bağlantısı
- Resmî ders kaydı veya danışman onayı

## Veri modeli

![DersRota ER diyagramı](Docs/er-diyagrami.png)

Tablo açıklamaları, düzenlenebilir diyagram ve 3NF kontrolü: [Docs/er-diyagrami.md](Docs/er-diyagrami.md)

## Risk listesi

Olasılık ve etki değerleri ekibin ilk tahminidir, her hafta gözden geçirilir.

| No | Risk | Olasılık | Etki | Önlem |
|---|---|---|---|---|
| R1 | İlk iki haftanın işi tek haftaya sıkıştığı için görevler yetişmez | Yüksek | Yüksek | Önce MVP yapılır, bonuslar sona bırakılır, engeller aynı gün issue'ya yazılır |
| R2 | AI ön koşula veya AKTS sınırına aykırı ders önerir | Yüksek | Yüksek | Her öneri kural motorundan geçer, çelişen öneri reddedilir veya uyarıyla gösterilir |
| R3 | AI servisi yanıt vermez | Orta | Yüksek | Zaman aşımı ve hata mesajı eklenir, manuel planlama AI'den bağımsız çalışır |
| R4 | API anahtarı GitHub'a yüklenir | Orta | Yüksek | Anahtar `.env` dosyasında tutulur, `.gitignore` kontrol edilir, sızan anahtar hemen iptal edilir |
| R5 | AI kullanım maliyeti veya kotası aşılır | Orta | Orta | Harcama sınırı konur, istek sayısı kısıtlanır, geliştirmede sahte yanıt kullanılır |
| R6 | Gerçek öğrenci bilgisi projeye veya AI'ye girer | Düşük | Yüksek | Yalnızca sentetik veri ve takma ad kullanılır, AI'ye en az veri gönderilir |
| R7 | Üyelerin katkısı GitHub'da görünmez | Orta | Yüksek | Herkes kendi hesabıyla çalışır, commit ve PR'lara issue numarası yazılır |
| R8 | Parçalar birleştirilince uyumsuzluk çıkar | Orta | Orta | Küçük PR'lar açılır, 2. hafta sonunda erken entegrasyon testi yapılır |
| R9 | Örnek kurallar gerçek mevzuat sanılır | Düşük | Orta | Arayüzde ve belgelerde kuralların varsayımsal olduğu belirtilir |
