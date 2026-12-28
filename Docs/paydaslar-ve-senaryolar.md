# Paydaşlar ve Kullanım Senaryoları

> İlgili görev: P3-01 (#1). Kaynak: Proje 3 Teknik Şartname, bölüm 1.

## Paydaşlar

| Paydaş | Rol | İhtiyaç | Amaç |
|---|---|---|---|
| Öğrenci | Ana kullanıcı. Profilini girer, planını hazırlar, öneriye karar verir. | Hangi dersleri alabileceğini ve planının neden uygun olmadığını tek ekranda görmek | Hedefine uygun ve kurallara uyan bir dönem planı yapmak |
| Akademik danışman | İnceleyen kullanıcı. Planı ve geçmişi okur, değiştirmez. | Öğrencinin geçmişini, planını ve kural ihlallerini hızlıca görmek | Görüşmeden önce sorunlu noktaları belirlemek |

MVP'nin hedef kullanıcısı öğrencidir. Danışman ekranı (FR-10) MVP'den sonra, teslimden önce eklenecektir.

## Kullanıcı hikâyeleri

| No | Hikâye | Gereksinim |
|---|---|---|
| H1 | Öğrenci olarak geçmiş derslerimi görmek istiyorum, çünkü planımı bunlara göre yapacağım. | FR-01, FR-03 |
| H2 | Öğrenci olarak dönem planımı kaydetmek istiyorum, çünkü daha sonra kaldığım yerden devam edeceğim. | FR-04 |
| H3 | Öğrenci olarak eksik ön koşulu ve AKTS aşımını hemen görmek istiyorum, çünkü alamayacağım dersi planlamak istemiyorum. | FR-05 |
| H4 | Öğrenci olarak hedefime uygun, gerekçeli bir ders önerisi almak ve buna kendim karar vermek istiyorum. | FR-06, FR-07, FR-08 |
| H5 | Danışman olarak öğrencinin planını ve geçmişini birlikte görmek istiyorum, çünkü görüşmeye hazırlanacağım. | FR-10 |

## Kullanım senaryoları

### S1: Kurallara uygun plan hazırlama (H1, H2)

1. Öğrenci `ogrenci_a` profilini seçer. Tamamlanan ve devam eden derslerini görür.
2. 2026-2027 Bahar dönemini seçer, BIL203 ve SEC101 derslerini ekler.
3. Sistem 9/30 AKTS ve "Kurallara uygun" sonucunu gösterir.
4. Öğrenci planı kaydeder ve sayfayı yeniler.

**Sonuç:** Plan aynı derslerle geri gelir (AC-01).

### S2: Hatalı planı düzeltme (H3)

1. Öğrenci `ogrenci_b` profilini seçer ve plana BIL201 ekler.
2. Sistem BIL102 ön koşulunun eksik olduğunu yazar (AC-02).
3. Öğrenci planı bu hâliyle taslak olarak kaydedebilir, ama onaylayamaz.
4. BIL201'i çıkarır. İhlal kaybolur ve plan onaylanabilir.

**Sonuç:** Kural dışı plan onaylı duruma geçemez.

### S3: AI önerisini değerlendirme (H4), 3. hafta

1. Öğrenci `ogrenci_a` hedefini kontrol eder ve öneri ister.
2. Sistem öneriyi kural motorundan geçirir. "Tavsiye" etiketi, gerekçe ve kullanılan bilgilerle gösterir.
3. Öğrenci öneriyi kabul eder, düzenler veya reddeder. Karar saklanır.
4. AI yanıt vermezse öğrenci bilgilendirilir ve planını elle yapmaya devam eder (AC-06).

**Sonuç:** Öneri, öğrencinin kararı olmadan plana girmez.

### S4: Danışmanın planı incelemesi (H5), MVP sonrası

1. Danışman listeden `ogrenci_c` profilini seçer.
2. Ders geçmişini, planını ve 31/30 AKTS ihlalini birlikte görür.
3. Öğrencinin AI önerilerine verdiği kararları okur.

**Sonuç:** Danışman hiçbir kaydı değiştirmeden görüşmeye hazırlanır.

## Varsayımlar

- **Varsayım 1:** Kullanıcı girişi (parola, oturum) yoktur. Öğrenci listeden seçilir, çünkü bütün veriler sentetiktir.
- **Varsayım 2:** "Onaylandı" durumunu öğrenci kendisi verir. "Planım hazır" anlamındadır, danışman onayı değildir.
- **Varsayım 3:** Bir öğrenci aynı dönem için birden çok plan hazırlayıp karşılaştırabilir.
- **Varsayım 4:** Danışman yalnızca okur, plan veya not değiştirmez.
- **Varsayım 5:** Ders kataloğu, AKTS değerleri ve kurallar örnektir ([akademik-kurallar.md](akademik-kurallar.md)).
