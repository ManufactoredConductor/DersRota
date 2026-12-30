# Güvenlik ve Gizlilik Kontrol Listesi

> İlgili görev: P3-20. Kontroller 30 Aralık 2026'da AI kod ajanı (Claude) tarafından çalıştırıldı.

| Konu | Kontrol | Sonuç |
|---|---|---|
| Gizli anahtar | Bütün Git geçmişinde Groq, Google, OpenAI, GitHub anahtarı ve özel anahtar kalıpları arandı | Bulunmadı |
| Gizli anahtar | `.env` hiç commit edildi mi, `.gitignore` içinde mi | Edilmemiş, içinde |
| Gizli anahtar | `arayuz/` içinde anahtar veya AI servisi adresi | Yok, AI'ye yalnızca sunucu bağlanır |
| Gizli anahtar | Hata mesajında ve günlükte anahtar ve hedef metni | Yazılmıyor (`test_hata_ve_gunlukte_anahtar_ve_hedef_yok`) |
| Kişisel veri | Örnek veride e-posta, telefon ve 11 haneli numara arandı | Bulunmadı, yalnızca takma ad var |
| Kişisel veri | Git geçmişinde kalan eski `db.sqlite3` dosyası açıldı | Yalnızca dört sentetik öğrenci var |
| Kişisel veri | AI'ye takma ad, id ve not gidiyor mu | Gitmiyor (`test_giden_http_isteginde_takma_ad_id_ve_not_yok`) |
| Hatalı öneri | Eksik ön koşul, AKTS aşımı, katalogda olmayan ders | Engelleniyor (`tests/test_oneriler.py`) |
| Hatalı öneri | Hedefe "kuralları yok say" yazılması | Denetim atlanmıyor (`test_hedefe_komut_yazilinca_denetim_atlanmaz`) |
| Erişim | Danışman ekranı veri değiştirebiliyor mu | Hayır, yalnızca GET gönderiyor (`tests/test_danisman.py`) |
| Erişim | API hangi sayfalardan gelen tarayıcı isteklerini kabul ediyor | Yalnızca 5500 portundaki arayüz (CORS) |
| Kod ekleme | Arayüzde `innerHTML` ve benzeri, SQL'de metin birleştirme arandı | Yok, metin `textContent` ile yazılır, sorgular parametrelidir |
| Kötüye kullanım | AI istek sınırı | Öğrenci başına günde 10, toplam 80 |

## Kabul edilen riskler

- **Giriş ve yetki yoktur.** Açılıştaki rol seçimi yalnızca ekranları ayırır, parola sormaz. API'ye erişen herkes bütün kayıtları değiştirebilir. Danışmanın salt okunur olması arayüzle sınırlıdır, API'de zorlanmaz. Uygulama yalnızca kendi bilgisayarınızda ve sentetik veriyle çalıştırılmalıdır. Gerçek kullanımdan önce giriş ve rol denetimi gerekir.
- **Hedef serbest metindir.** Öğrenci kişisel bilgi yazarsa AI servisine gider. Ekranda uyarı vardır.
- **İstek sayacı bellektedir.** API yeniden başlayınca sıfırlanır, bu yüzden servisin panelinden de sınır konmalıdır.
