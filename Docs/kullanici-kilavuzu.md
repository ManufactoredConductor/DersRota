# Kullanıcı Kılavuzu

> İlgili görev: P3-21. Kurulum: [README](../README.md). Bütün öğrenciler, dersler ve kurallar örnektir.

Açılışta rolünüzü seçin: **Öğrenci**, **Danışman** veya **Yönetici**. Parola gerekmez. Başka bir ekrana geçmek için üstteki **Rol değiştir** bağlantısına basın.

![Rol seçimi](ekran-goruntuleri/giris.png)

## Öğrenci

![Karşılama ekranı](ekran-goruntuleri/karsilama.png)

1. Karşılama ekranından bir öğrenci seçin veya **Yeni profil** ile takma ad, hedef ve sınıf girin. Gerçek ad yazmayın.
2. **Akademik durum** bölümünde toplam AKTS'leri görün. Dersleri görmek için gruba, bilgileri değiştirmek için **Profili düzenle** satırına tıklayın.
3. **Dönem planı** bölümünde dönemi seçin, ders ekleyin. Toplam AKTS ve kural ihlalleri hemen görünür.
4. **Planı kaydet** düğmesine basın. İhlalli plan taslak olarak kaydedilir, ama "Onaylandı" yapılamaz.

![AKTS sınırını aşan plan](ekran-goruntuleri/plan-ihlal.png)

### AI önerisi

1. Profilde hedef yazılı ve kaydedilmiş olmalıdır.
2. **Öneri iste** düğmesine basın. Yanıt birkaç saniye, yerel modelde yarım dakika kadar sürebilir.
3. Her öneride gerekçeyi ve kural sonucunu okuyun, sonra **Kabul et**, **Düzenle** veya **Reddet** seçin.
4. Kabul edilen ders ekrandaki plana eklenir. Kalıcı olması için planı kaydedin.

**Sınırları:** AI yanılabilir. Dersin içeriğini, saatini ve kontenjanını bilmez, gerekçesi yanlış olabilir. Dersin alınıp alınamayacağına kural motoru karar verir. Öneriler resmî akademik danışmanlık kararının yerine geçmez. Ayrıntı: [ai-kullanimi.md](ai-kullanimi.md)

## Danışman

![Danışman görünümü](ekran-goruntuleri/danisman.png)

Üstten öğrenciyi seçin. Ders geçmişi, planlar, ihlaller ve AI önerilerine verilen kararlar birlikte görünür. İhlalli planlar solda "Görüşülmesi gereken plan" olarak yazılır. Bu görünüm hiçbir şeyi değiştirmez.

## Yönetici

![Yönetim görünümü](ekran-goruntuleri/yonetim.png)

Üstteki üç sekmeyle bölüm değiştirin:

- **Dersler:** ekleyin, düzenleyin veya silin. Bir dersi düzenlerken ön koşulları da görünür. Döngü oluşturan ön koşul kabul edilmez.
- **Dönemler:** yıl, dönem ve AKTS sınırını yönetin.
- **Ders kayıtları:** öğrenciyi seçip aldığı dersi, dönemi ve notu ekleyin.

Kullanılan bir ders veya dönem silinemez.

## Sorun giderme

| Mesaj | Çözüm |
|---|---|
| API'ye ulaşılamıyor | API penceresinin açık olduğunu kontrol edin, **Yeniden dene** düğmesine basın |
| Veri tabanı bulunamadı | `.venv\Scripts\python db/init_db.py` |
| AI servisi ayarlanmamış | `.env` dosyasını oluşturun |
| Öneri şu anda alınamıyor | İnterneti veya Ollama'yı kontrol edin. Plan elle yapılabilir |

Örnek veriye dönmek için API'yi durdurup `.venv\Scripts\python db/init_db.py --sifirla` çalıştırın. Bu komut yaptığınız bütün kayıtları siler.
