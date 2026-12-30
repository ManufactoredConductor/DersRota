// Bütün ekranların kullandığı veri ve yardımcı fonksiyonlar.

// Sayfadaki veriler. Hepsi API'den gelir, tarayıcıda saklanmaz.
const veri = {
  ogrenciler: [],
  dersler: [],
  donemler: [],
  ogrenci: null,  // seçili öğrenci
  kayitlar: [],   // seçili öğrencinin ders kayıtları
  planlar: [],    // seçili öğrencinin planları
};

const bul = (id) => document.getElementById(id);

// API'ye istek gönderir. Hata olursa Türkçe mesaj taşıyan bir Error fırlatır.
async function istek(yol, yontem = "GET", govde = null) {
  const secenekler = { method: yontem };
  if (govde !== null) {
    secenekler.headers = { "Content-Type": "application/json" };
    secenekler.body = JSON.stringify(govde);
  }

  let yanit;
  try {
    yanit = await fetch(API_ADRESI + yol, secenekler);
  } catch {
    throw new Error("API'ye ulaşılamıyor. API penceresinin açık olduğunu kontrol edip yeniden deneyin.");
  }

  if (yanit.status === 204) return null;  // silme yanıtının gövdesi yoktur
  const sonuc = await yanit.json().catch(() => ({}));
  if (!yanit.ok) throw new Error(sonuc.detail || "Beklenmeyen bir hata oluştu.");
  return sonuc;
}

// Yeni bir HTML ögesi hazırlar. Metin textContent ile yazıldığı için kod olarak çalışmaz.
function oge(etiket, metin = "", sinif = "") {
  const yeni = document.createElement(etiket);
  yeni.textContent = metin;
  yeni.className = sinif;
  return yeni;
}

function dugme(metin, tiklaninca, sinif = "") {
  const yeni = oge("button", metin, sinif);
  yeni.type = "button";
  yeni.addEventListener("click", tiklaninca);
  return yeni;
}

function secenek(deger, metin) {
  const yeni = oge("option", metin);
  yeni.value = deger;
  return yeni;
}

// tur: "bilgi", "basari" veya "hata". Metin boşsa mesaj gizlenir.
function mesajGoster(id, metin, tur = "bilgi") {
  const kutu = bul(id);
  kutu.textContent = metin;
  kutu.className = `mesaj ${tur}`;
  kutu.hidden = !metin;
}

// Listeyi doldurur, liste boşsa açıklama yazar.
function listeyiDoldur(id, satirlar, bosMetni) {
  bul(id).replaceChildren(...(satirlar.length ? satirlar : [oge("li", bosMetni, "bos")]));
}

// { yil: 2026, ad: "Bahar" } -> "2026-2027 Bahar"
const donemAdi = (donem) => `${donem.yil}-${donem.yil + 1} ${donem.ad}`;

const durumAdi = (durum) => (durum === "onaylandi" ? "Onaylandı" : "Taslak");

// ---------- AI önerisi gösterimi: öğrenci ve danışman ekranı birlikte kullanır ----------

const SAHTE_MODEL = "sahte-yanit";
const KARAR_ADLARI = {
  beklemede: "Karar bekliyor",
  kabul: "Kabul edildi",
  ret: "Reddedildi",
  duzenlendi: "Düzenlendi",
};

const modelAdi = (model) => (model === SAHTE_MODEL ? "Örnek yanıt, gerçek AI değil" : `Model: ${model}`);

// API tarihi UTC verir ("2026-12-28 09:30:00"), ekranda yerel saat gösterilir.
const tarihYaz = (tarih) => new Date(`${tarih.replace(" ", "T")}Z`)
  .toLocaleString("tr-TR", { dateStyle: "medium", timeStyle: "short" });

// Metnin her satırını ayrı paragraf yapar.
const paragraflar = (metin) => (metin ?? "").split("\n").filter(Boolean).map((satir) => oge("p", satir));

// Adres çubuğunda yalnızca seçili id'ler tutulur: ?ogrenci=1&plan=2
// Sayfa yenilenince uygulama.js bu id'lerle veriyi yeniden API'den ister.
function adresiGuncelle(planId = null) {
  const secili = new URLSearchParams();
  if (veri.ogrenci) secili.set("ogrenci", veri.ogrenci.id);
  if (planId) secili.set("plan", planId);
  history.replaceState(null, "", `${location.pathname}?${secili}`);

  // Öğrenci ve danışman görünümleri arasında geçince aynı öğrenci açık kalır.
  for (const baglanti of document.querySelectorAll("nav a[data-ogrenci]")) {
    baglanti.search = veri.ogrenci ? `?ogrenci=${veri.ogrenci.id}` : "";
  }
}
