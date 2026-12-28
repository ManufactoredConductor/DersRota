// AI önerileri: öneri isteme, karar verme ve öneri geçmişi (P3-14).
// Burada kural yoktur: her kartın kural sonucunu API'deki kural motoru verir.

const SAHTE_MODEL = "sahte-yanit";
const KARAR_ADLARI = {
  beklemede: "Karar bekliyor",
  kabul: "Kabul edildi",
  ret: "Reddedildi",
  duzenlendi: "Düzenlendi",
};

let kartlar = [];  // ekranda karar bekleyen öneriler
let oneriNo = 0;   // geç gelen eski öneri yanıtlarını ayırt etmek için

// ---------- Çizim ----------

const modelAdi = (model) => (model === SAHTE_MODEL ? "Örnek yanıt, gerçek AI değil" : `Model: ${model}`);

// API tarihi UTC verir ("2026-12-28 09:30:00"), ekranda yerel saat gösterilir.
const tarihYaz = (tarih) => new Date(`${tarih.replace(" ", "T")}Z`)
  .toLocaleString("tr-TR", { dateStyle: "medium", timeStyle: "short" });

// Metnin her satırını ayrı paragraf yapar.
const paragraflar = (metin) => (metin ?? "").split("\n").filter(Boolean).map((satir) => oge("p", satir));

function dugme(metin, tiklaninca, sinif = "") {
  const yeni = oge("button", metin, sinif);
  yeni.type = "button";
  yeni.addEventListener("click", tiklaninca);
  return yeni;
}

function kartHazirla(oneri) {
  const ders = oneri.onerilen_ders;
  const kart = { oneri, denetimNo: 0, govde: oge("article", "", "oneri-karti") };

  const baslik = oge("h3");
  baslik.append(oge("span", "Tavsiye", "etiket"), ders ? ` ${ders.kod} ${ders.ad}` : " Ders bilgisi yok");

  // Uyarı alanındaki "Kural:" satırları öneri anına aittir. Kartta onların yerine
  // o anki planla yapılan denetimin sonucu gösterilir.
  const aiUyarilari = paragraflar(oneri.uyari).filter((satir) => !satir.textContent.startsWith("Kural:"));
  for (const satir of aiUyarilari) {
    satir.className = "uyari";
    satir.textContent = satir.textContent.replace(/^AI:/, "AI uyarısı:");
  }

  kart.kural = oge("p", "", "kural");
  kart.kural.setAttribute("role", "status");
  kart.kabul = dugme("Kabul et", () => karariGonder(kart, "kabul"), "ana");
  kart.duzenleme = oge("div", "", "duzenleme");
  kart.duzenleme.hidden = true;

  const dugmeler = oge("div", "", "dugmeler");
  dugmeler.append(
    kart.kabul,
    dugme("Düzenle", () => duzenlemeyiAc(kart)),
    dugme("Reddet", () => karariGonder(kart, "ret")),
  );
  const kartAdi = ders ? `${ders.kod} önerisi` : "Öneri";
  for (const yeni of dugmeler.children) yeni.setAttribute("aria-label", `${kartAdi}: ${yeni.textContent}`);

  const [gerekce, ...bilgiler] = paragraflar(oneri.gerekce);
  gerekce.prepend(oge("strong", "Gerekçe: "));
  kart.govde.append(
    baslik, oge("p", oneri.ozet), gerekce, ...bilgiler, ...aiUyarilari, kart.kural,
    dugmeler, kart.duzenleme, oge("small", modelAdi(oneri.model_surumu)),
  );
  return kart;
}

function kartlariCiz() {
  bul("oneri-kartlari").replaceChildren(...kartlar.map((kart) => kart.govde));
}

function gecmisSatiri(oneri) {
  const satir = oge("li");
  const ayrintilar = oge("details");
  const ders = oneri.onerilen_ders;
  let baslik = `${ders ? `${ders.kod} ${ders.ad}` : oneri.ozet} · ${KARAR_ADLARI[oneri.karar]}`;
  if (oneri.secilen_ders) baslik += `, seçilen ders: ${oneri.secilen_ders.kod} ${oneri.secilen_ders.ad}`;
  ayrintilar.append(
    oge("summary", baslik),
    oge("p", oneri.ozet), ...paragraflar(oneri.gerekce), ...paragraflar(oneri.uyari));
  satir.append(ayrintilar, oge("small", `${tarihYaz(oneri.olusturma_tarihi)} · ${modelAdi(oneri.model_surumu)}`));

  const kartiAcik = kartlar.some((kart) => kart.oneri.id === oneri.id);
  if (oneri.karar === "beklemede" && !kartiAcik) {
    const ac = dugme("Karar ver", () => {
      const kart = kartHazirla(oneri);
      kartlar.push(kart);
      kartlariCiz();
      kartiDenetle(kart);
      ac.remove();
      kart.govde.scrollIntoView({ block: "nearest" });
    });
    satir.append(ac);
  }
  return satir;
}

async function gecmisiYukle() {
  const ogrenciId = veri.ogrenci.id;
  try {
    const oneriler = await istek(`/ogrenciler/${ogrenciId}/oneriler`);
    if (veri.ogrenci?.id !== ogrenciId) return;  // bu sırada öğrenci değişmiş
    listeyiDoldur("oneri-gecmisi", oneriler.map(gecmisSatiri), "Henüz öneri yok.");
  } catch (hata) {
    if (veri.ogrenci?.id !== ogrenciId) return;
    listeyiDoldur("oneri-gecmisi", [], `Öneri geçmişi alınamadı. ${hata.message}`);
  }
}

// Başka öğrenci veya plan açılınca eski kartlar kalkar, yoldaki yanıt geçersiz olur.
function onerileriTemizle() {
  oneriNo += 1;
  kartlar = [];
  kartlariCiz();
  mesajGoster("oneri-mesaj", "");
  bul("oneri-iste").disabled = false;
}

// ---------- Kural denetimi ----------

function kuralYaz(kart, metin, uygun) {
  kart.kural.textContent = metin;
  kart.kural.className = `kural ${uygun ? "uygun" : "ihlal"}`;
  kart.kabul.disabled = !uygun;
}

// Dersi o anki plana eklenmiş gibi denetletir. Son karar yine sunucudadır.
async function kartiDenetle(kart) {
  const ders = kart.oneri.onerilen_ders;
  kart.denetimNo += 1;
  const buDenetim = kart.denetimNo;
  if (!ders) {
    kuralYaz(kart, "Bu öneride ders bilgisi yok, kabul edilemez.", false);
    return;
  }
  if (taslak.dersler.some((plandaki) => plandaki.id === ders.id)) {
    kuralYaz(kart, "Bu ders zaten planda.", false);
    return;
  }

  kart.kabul.disabled = true;
  kart.kural.className = "kural";
  kart.kural.textContent = "Kural denetimi yapılıyor…";
  try {
    const bilgiler = planBilgileri();
    const denetim = await istek("/planlar/denetle", "POST",
      { ...bilgiler, ders_idler: [...bilgiler.ders_idler, ders.id] });
    if (buDenetim !== kart.denetimNo) return;
    // Ders alanı boş olan ihlal bütün planla ilgilidir (AKTS aşımı).
    const engeller = denetim.ihlaller.filter((ihlal) => ihlal.ders === ders.kod || ihlal.ders === null);
    if (engeller.length === 0) kuralYaz(kart, "Kural denetimi: uygun", true);
    else kuralYaz(kart, `Bu ders şu an alınamaz: ${engeller.map((ihlal) => ihlal.mesaj).join(" ")}`, false);
  } catch (hata) {
    if (buDenetim === kart.denetimNo) kuralYaz(kart, `Kural denetimi yapılamadı. ${hata.message}`, false);
  }
}

// plan.js, plandaki her değişiklikten sonra çağırır.
function kartlariDenetle() {
  kartlar.forEach(kartiDenetle);
}

// ---------- Öneri isteme ----------

async function oneriIste() {
  onerileriTemizle();
  const buIstek = oneriNo;
  const ogrenciId = veri.ogrenci.id;
  bul("oneri-iste").disabled = true;
  mesajGoster("oneri-mesaj", "Öneri hazırlanıyor… Bu sırada planınızı düzenlemeye devam edebilirsiniz.");
  try {
    const oneriler = await istek("/oneriler", "POST", { ...planBilgileri(), plan_id: taslak.id });
    if (buIstek === oneriNo) {
      kartlar = oneriler.map(kartHazirla);
      kartlariCiz();
      kartlariDenetle();
      mesajGoster("oneri-mesaj", "");
    }
    // Ekran değiştiyse kartlar gösterilmez, ama öneriler kaydedildiği için geçmişte görünür.
    if (veri.ogrenci?.id === ogrenciId) gecmisiYukle();
  } catch (hata) {
    if (buIstek === oneriNo) mesajGoster("oneri-mesaj", hata.message, "hata");
  } finally {
    if (buIstek === oneriNo) bul("oneri-iste").disabled = false;
  }
}

// ---------- Karar ----------

function duzenlemeyiAc(kart) {
  const disarida = [kart.oneri.onerilen_ders?.id, ...taslak.dersler.map((ders) => ders.id)];
  const secim = oge("select");
  secim.id = `duzenleme-${kart.oneri.id}`;
  secim.append(
    secenek("", "Ders seçin"),
    ...veri.dersler
      .filter((ders) => !disarida.includes(ders.id))
      .map((ders) => secenek(ders.id, `${ders.kod} ${ders.ad} (${ders.akts} AKTS)`)),
  );
  const etiket = oge("label", "Bunun yerine eklenecek ders");
  etiket.htmlFor = secim.id;

  const dugmeler = oge("div", "", "dugmeler");
  dugmeler.append(
    dugme("Bu dersi ekle", () => {
      if (secim.value) karariGonder(kart, "duzenlendi", Number(secim.value));
      else mesajGoster("oneri-mesaj", "Önce listeden bir ders seçin.", "hata");
    }, "ana"),
    dugme("Vazgeç", () => { kart.duzenleme.hidden = true; }),
  );
  kart.duzenleme.replaceChildren(etiket, secim, dugmeler);
  kart.duzenleme.hidden = false;
  secim.focus();
}

async function karariGonder(kart, karar, dersId = null) {
  const { donem_id, ders_idler } = planBilgileri();
  planKilitle(true);  // karar kaydedilirken plan değişmesin
  mesajGoster("oneri-mesaj", "Karar kaydediliyor…");
  try {
    const oneri = await istek(`/oneriler/${kart.oneri.id}/karar`, "PUT",
      { karar, donem_id, ders_idler, ders_id: dersId });
    kartlar = kartlar.filter((diger) => diger !== kart);
    kartlariCiz();
    if (karar === "ret") {
      mesajGoster("oneri-mesaj", "Öneri reddedildi, plan değişmedi.", "basari");
    } else {
      const ders = oneri.secilen_ders ?? oneri.onerilen_ders;
      taslak.dersler.push(ders);
      planDegisti();
      plandakiDersleriCiz();
      taslagiDenetle();
      mesajGoster("oneri-mesaj", `${ders.kod} plana eklendi. Kalıcı olması için planı kaydedin.`, "basari");
    }
    gecmisiYukle();
  } catch (hata) {
    mesajGoster("oneri-mesaj", hata.message, "hata");
    kartiDenetle(kart);
  } finally {
    planKilitle(false);
    bul("oneri-mesaj").focus();  // kart kalkınca klavye odağı kaybolmasın
  }
}

bul("oneri-iste").addEventListener("click", oneriIste);
