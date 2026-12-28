# Wireframe'ler ve Ekran Akışı

> İlgili görev: P3-06 (#6). Çizimler yerleşimi gösterir, renkler ve son görünüm değişebilir. Bütün veriler sentetiktir.

## Ekran akışı

![Ekran akışı](wireframe/ekran-akisi.svg)

## Öğrenci panosu

Profil ve akademik durum birlikte görülür. Mobilde bölümler alt alta sıralanır. (FR-01, FR-03)

![Öğrenci panosu, masaüstü ve mobil](wireframe/ogrenci-panosu.svg)

## Dönem planı

Ders seçilir, toplam AKTS ve sınır gösterilir. Çubuktaki dikey çizgi dönem sınırıdır. İhlaller kaydetmeden önce görünür. (FR-04, FR-05)

![Dönem planı, masaüstü ve mobil](wireframe/donem-plani.svg)

## AI önerisi

- Her kartta "Tavsiye" etiketi, gerekçe, kullanılan bilgiler ve kural denetiminin sonucu bulunur.
- Kurala aykırı öneride "Kabul" kapalıdır. Kullanıcı düzenleyebilir veya reddedebilir.
- AI çalışmıyorsa kartların yerine uyarı çıkar ve manuel planlama sürer.

Bu ekran 3. haftada yapılacaktır. (FR-06, FR-07, FR-08, FR-09)

![AI önerisi, masaüstü ve mobil](wireframe/ai-oneri.svg)

## Danışman

Danışman öğrencinin geçmişini, planını, ihlallerini ve AI önerilerine verdiği kararları okur, hiçbir şeyi değiştirmez. MVP'den sonra yapılacaktır. (FR-10)

![Danışman, masaüstü ve mobil](wireframe/danisman.svg)

## 2. haftadaki arayüzle farklar

Uygulanan arayüzde pano ve dönem planı ayrı sayfalar değil, aynı sayfanın bölümleridir. Bu yüzden "Dönem planına git" düğmesi yoktur. "Öneri iste" düğmesi AI bağlanınca eklenecektir.
