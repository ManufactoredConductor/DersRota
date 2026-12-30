# AI Kullanımı

> İlgili görev: P3-18 (#22). Tasarım: [ai-tasarimi.md](ai-tasarimi.md). Kalite ölçümü: [ai-degerlendirme.md](ai-degerlendirme.md)

> **AI önerileri tavsiyedir.** Resmî akademik danışmanlık kararının yerine geçmez. Dersler, kurallar ve öğrenciler örnektir.

## Kullanım

1. Öğrenciyi seçin. Profilde akademik hedef yazılı ve kaydedilmiş olmalıdır.
2. Dönem planında dönemi seçin, varsa istediğiniz dersleri ekleyin.
3. **AI önerileri** bölümünde **Öneri iste** düğmesine basın. Beklerken planı düzenleyebilirsiniz.
4. Her kart için karar verin:
   - **Kabul et:** ders ekrandaki plana eklenir.
   - **Düzenle:** önerilen ders yerine başka bir ders seçersiniz, o ders plana eklenir.
   - **Reddet:** plan değişmez.
5. **Planı kaydet** düğmesine basın. Kabul edilen ders, plan kaydedilene kadar yalnızca ekrandadır.

Verilen karar değiştirilemez. Karar verilmeyen öneriler geçmişte "Karar bekliyor" diye durur ve **Karar ver** düğmesiyle yeniden açılır.

## Ekranlar

Görüntüler 3. haftadandır. Renkler ve menü 4. haftada yenilendi, işleyiş aynıdır.

![Kurala uygun öneri](ekran-goruntuleri/oneri.png)

*Kurala uygun öneri. Sahte yanıtla alınmıştır, gerçek AI çıktısı değildir.*

![Kural ihlalli öneri](ekran-goruntuleri/kural-ihlalli-oneri.png)

*Ön koşulu eksik öneri, "Kabul et" kapalıdır. Sahte yanıtla alınmıştır, gerçek AI çıktısı değildir.*

![Öneri geçmişi](ekran-goruntuleri/oneri-gecmisi.png)

*Öneri geçmişi. İlk üç öneri sahte yanıttır, en alttaki elle yazılmış örnek veridir.*

![AI kapalı](ekran-goruntuleri/ai-kapali.png)

*AI ayarlanmamışken öneri alınamaz, ama plan kaydedilir.*

## Teknik akış

| Adım | Ne olur | Dosya |
|---|---|---|
| 1. Girdi | Hedef, ders kodları ve katalog toplanır | `api/rotalar/oneriler.py` |
| 2. AI | İstek OpenAI uyumlu `chat/completions` ile gönderilir, en çok `AI_ZAMAN_ASIMI` saniye (varsayılan 15) beklenir | `api/ai_servisi.py` |
| 3. Biçim denetimi | JSON, zorunlu alanlar ve uzunluklar denetlenir. Bozuksa bir kez yeniden istenir | `api/ai_servisi.py` |
| 4. Katalog denetimi | Katalogda olmayan veya tekrar eden ders atılır | `api/rotalar/oneriler.py` |
| 5. Kural motoru | Ders, plana eklenmiş gibi denetlenir | `api/kural_motoru.py` |
| 6. Kayıt | Her öneri `beklemede` olarak kaydedilir | `AI_Oneri`, `AI_OneriDers` |
| 7. Karar | Kabul ve düzenlemede ders, o anki planla yeniden denetlenir, sonra karar kaydedilir | `api/rotalar/oneriler.py` |

AI yalnızca önerir. Bir dersin alınıp alınamayacağına kural motoru karar verir. AI "ön koşul tamam" yazsa bile bu dikkate alınmaz.

## Hangi veri nereye gider

| AI servisine gider | AI servisine gitmez |
|---|---|
| Akademik hedefin ilk 300 karakteri | Takma ad |
| Tamamlanan derslerin kodları | Öğrenci, plan ve ders id'leri |
| Önerilebilecek derslerin kodu, adı, AKTS'si, ön koşulları ve şu an alınabilir olup olmadığı | Harf notları |
| Plandaki derslerin kodları | Devam eden ve başarısız derslerin durumu |
| Dönemin AKTS sınırı ve kalan AKTS | Sınıf düzeyi, dönemin yılı ve adı |

Devam eden dersler katalogdan çıkarılır, AI'ye ayrıca bildirilmez.

**Hedef serbest metindir.** Öğrenci oraya adını yazarsa ad da AI'ye gider. Bu yüzden alanın altında kişisel bilgi yazılmaması gerektiği belirtilir.

**Veri tabanında saklananlar:** önerilen ders, düzenlemede seçilen ders, özet, gerekçe, kullanılan bilgiler, uyarılar, karar, model adı ve tarih. AI'ye gönderilen isteğin ve gelen yanıtın tamamı saklanmaz. Öğrenci silinince önerileri de silinir.

**Sunucu günlüğü:** yalnızca hata türü yazılır. Hedef metni, API anahtarı ve istek yazılmaz.

## Servis ayarı (Windows)

Proje kök klasöründe:

```
copy .env.example .env
notepad .env
```

`.env` dosyasını doldurup kaydedin. Üç örnek:

| Ayar | Groq | Gemini | Ollama (kendi bilgisayarınızda) |
|---|---|---|---|
| `AI_ADRES` | `https://api.groq.com/openai/v1` | `https://generativelanguage.googleapis.com/v1beta/openai` | `http://127.0.0.1:11434/v1` |
| `AI_MODEL` | Groq belgelerindeki model adı | Gemini belgelerindeki model adı | İndirdiğiniz modelin adı |
| `AI_ANAHTAR` | Groq konsolundan alınan anahtar | Google AI Studio'dan alınan anahtar | `ollama` |

Model, `response_format` ile JSON şeması desteklemelidir. Resmî belgeler: [Groq](https://console.groq.com/docs/structured-outputs), [Gemini](https://ai.google.dev/gemini-api/docs/openai), [Ollama](https://docs.ollama.com/api/openai-compatibility).

Ayar değişince API'yi `Ctrl + C` ile durdurup yeniden başlatın. Aynı adla tanımlı bir ortam değişkeni varsa `.env` yerine o kullanılır.

`.env` dosyası `.gitignore` içindedir. Anahtarı başka bir dosyaya, issue'ya veya ekran görüntüsüne koymayın. Sızarsa servisin sayfasından hemen iptal edin.

**Kullanılan modeller:** asıl servis Groq üzerinde `openai/gpt-oss-120b`, yedek olarak bilgisayarda Ollama ile `qwen2.5:3b-instruct`. Ölçümler: [ai-degerlendirme.md](ai-degerlendirme.md)

**Maliyet sınırı:** günde en fazla 80 dış istek (aşağıda). Ollama kendi bilgisayarınızda çalışır, istek başına ücret yoktur.

Ollama yanıtı yavaş olabilir, `.env` içine `AI_ZAMAN_ASIMI=60` yazın.

### Anahtar olmadan deneme

`.env` içine `AI_SAHTE=1` yazılırsa dış istek yapılmaz, katalogdaki ilk üç dersle örnek yanıt üretilir. Ekranda "Örnek yanıt, gerçek AI değil" yazar. Yalnızca geliştirme içindir: AI özelliğinin çalıştığını göstermez ve gerçek servis hata verince kendiliğinden devreye girmez.

## Hata mesajları

| Mesaj | Neden | Kod |
|---|---|---|
| "AI servisi ayarlanmamış…" | `.env` yok, eksik veya hatalı | 503 |
| "Öneri şu anda alınamıyor…" | Zaman aşımı, bağlantı hatası, geçersiz anahtar veya bozuk yanıt | 503 |
| "Uygun bir öneri üretilemedi…" | AI yalnızca katalog dışı ders önerdi | 503 |
| "Öneri sınırına ulaşıldı…" | Bizim veya servisin istek sınırı doldu | 429 |
| "Öneri alabilmek için önce…" | Profilde hedef yok | 422 |
| "Önerilebilecek ders kalmadı…" | Bütün dersler tamamlanmış, sürüyor veya planda | 409 |
| "Bu ders şu an alınamaz…" | Ders, o anki planla kurala uymuyor | 409 |

Hiçbiri planı değiştirmez, elle planlama her durumda sürer.

## İstek sınırı

Öğrenci başına günde 10, toplam günde 80 dış istek. Bozuk yanıttan sonraki yeniden deneme de sayılır. Tasarımdaki toplam sınır 100'dü, 80'e indirildi.

Sayaç yalnızca bellekte tutulur: API yeniden başlayınca sıfırlanır. Bu yüzden kesin bir harcama güvencesi değildir, servisin panelinden de sınır konmalıdır.

## Sınırlamalar

- AI yalnızca ders adını, AKTS'yi ve ön koşulu bilir. Dersin içeriğini, saatini ve kontenjanını bilmez.
- Aynı soruya farklı zamanlarda farklı öneri verebilir.
- Gerekçe inandırıcı görünse de yanlış olabilir. Kural motoru dersi denetler, gerekçe metnini denetlemez.
- AI, `alinabilir` bilgisine rağmen alınamayacak bir ders önerebilir. Kural motoru bunu engeller.
- Bekleme sınırı, sunucunun sessiz kaldığı süreye uygulanır. Yeniden deneme olursa toplam bekleme sınırın yaklaşık iki katını bulabilir.
- Giriş sistemi yoktur. API'ye erişen herkes, seçtiği öğrenci adına öneri isteyebilir.
