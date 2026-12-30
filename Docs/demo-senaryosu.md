# Demo Senaryosu

> İlgili görev: P3-22. Süre yaklaşık 6 dakika. Web, veri tabanı ve AI zincirini gösterir.

## Sunumdan önce

1. `.env` dosyasını kontrol edin. Groq önerilir, yedek Ollama'dır.
2. API'yi durdurun. Demo verisini sıfırlayın (bütün kayıtları siler): `.venv\Scripts\python db/init_db.py --sifirla`
3. API'yi ve arayüzü başlatın, `ogrenci_a` ile bir kez öneri isteyip AI'nin yanıt verdiğini görün. Ollama ilk istekte modeli yüklediği için yavaştır.

## Akış

| Süre | Yapılacak | Söylenecek | Kanıt |
|---|---|---|---|
| 0:00 | Rol seçim ekranını göster, **Öğrenci**'ye gir | Öğrenci dönemini planlıyor, kuralları sistem denetliyor | FR-01 |
| 0:30 | `ogrenci_b` seç, **Yeni plan**, BIL201 ekle | BIL102 eksik. Bunu AI değil, kural motoru söylüyor | AC-02 |
| 1:15 | Durumu "Onaylandı" yapıp kaydet | İhlalli plan onaylanamıyor | FR-05 |
| 1:45 | BIL201'i çıkar, SEC101 ekle, durumu "Taslak" yapıp kaydet, sayfayı yenile | Plan veri tabanından geri geldi | AC-01 |
| 2:30 | `ogrenci_c`, Plan 3 | 31/30 AKTS, sınır aşılmış | AC-03 |
| 3:00 | `ogrenci_a`, **Yeni plan**, **Öneri iste** | AI'ye takma ad ve notlar gitmiyor, her öneri kural motorundan geçiyor | AC-04, AC-05 |
| 4:00 | Uygun bir öneriyi kabul et, birini reddet, planı kaydet | Karar öğrencinin, AI yalnızca tavsiye veriyor | FR-07 |
| 4:45 | **Rol değiştir**, **Danışman** | Aynı öğrencinin planı ve az önceki kararları burada, salt okunur | FR-10, AC-07 |
| 5:15 | **Rol değiştir**, **Yönetici**, bir ders ve ön koşul ekle | Katalog ve kurallar kodda sabit değil | FR-02 |

## Bir şey ters giderse

- **AI yanıt vermezse:** ekrandaki mesajı gösterin ve elle ders ekleyip kaydedin. Bu, AC-06'nın kendisidir.
- **AI kurala aykırı ders önerirse:** kırmızı uyarıyı ve kapalı "Kabul et" düğmesini gösterin. Bu, AC-05'tir.

## Gelebilecek sorular

| Soru | Kısa yanıt |
|---|---|
| Neden kuralları AI denetlemiyor? | AI aynı soruya farklı yanıt verebilir ve yanılabilir. Kural motoru aynı girdiye hep aynı sonucu verir |
| AI yanlış önerirse? | Groq denemesinde 28 öneriden 1'i kurala aykırıydı, kural motoru yakaladı |
| Neden SQLite? | Kurulum gerektirmez, ilişkisel kısıtları destekler. Çok kullanıcılı kullanımda PostgreSQL'e geçilebilir |
| AI'ye hangi veri gidiyor? | Hedef, tamamlanan ders kodları, ders kataloğu ve AKTS sınırı |
| Ders saati çakışması? | Kural tanımlandı ama denetlenmiyor, veri modelinde ders saati yok |
| Giriş neden yok? | Roller ayrı ekranlarda, ama parola yok. Şartname istemiyor, veriler sentetik. Gerçek kullanım için gerekir |
| Yapay zekâyla mı kodladınız? | Dürüst yanıt verin: AI kod ajanı kullanıldı, test kayıtlarında da yazılı |
