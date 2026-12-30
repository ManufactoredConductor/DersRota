// Dönem planı ekranı. Kurallar burada yoktur: her değişiklikte plan API'ye
// gönderilir ve kural motorunun sonucu gösterilir.

// Ekranda düzenlenen plan. id boşsa plan henüz kaydedilmemiştir.
const taslak = { id: null, dersler: [], degisti: false };

let denetimNo = 0;  // geç gelen eski denetim yanıtlarını ayırt etmek için

// ---------- Çizim ----------

function planListesiniCiz() {
  const bosMetni = veri.planlar.length ? "Plan seçin" : "Kayıtlı plan yok";
  bul("plan-secimi").replaceChildren(
    secenek("", bosMetni),
    ...veri.planlar.map((plan) => secenek(
      plan.id, `Plan ${plan.id} · ${donemAdi(plan.donem)} · ${durumAdi(plan.durum)}`)),
  );
  bul("plan-secimi").value = taslak.id ?? "";
}

function plandakiDersleriCiz() {
  const satirlar = taslak.dersler.map((ders) => {
    const satir = dersSatiri(ders, `${ders.akts} AKTS`);
    const cikar = oge("button", "Çıkar");
    cikar.type = "button";
    cikar.setAttribute("aria-label", `${ders.kod} dersini plandan çıkar`);
    cikar.addEventListener("click", () => dersCikar(ders.id));
    satir.append(cikar);
    return satir;
  });
  listeyiDoldur("plan-dersleri", satirlar, "Planda ders yok. Yukarıdan ders ekleyin.");

  // Plandaki dersler seçim listesinde yeniden gösterilmez.
  const secilenler = taslak.dersler.map((ders) => ders.id);
  bul("ders-secimi").replaceChildren(
    secenek("", "Ders seçin"),
    ...veri.dersler
      .filter((ders) => !secilenler.includes(ders.id))
      .map((ders) => secenek(ders.id, `${ders.kod} ${ders.ad} (${ders.akts} AKTS)`)),
  );
}

function denetimiCiz(denetim) {
  bul("akts-yazi").textContent = `${denetim.toplam_akts} / ${denetim.maks_akts} AKTS`;
  bul("akts-sonuc").textContent = denetim.gecerli ? "Kurallara uygun" : "Kural ihlali var";
  bul("akts").className = `akts ${denetim.gecerli ? "uygun" : "ihlalli"}`;

  // Çubukta her ders AKTS'si kadar yer kaplar, dikey çizgi dönem sınırını gösterir.
  const tamGenislik = Math.max(denetim.toplam_akts, denetim.maks_akts);
  const parcalar = taslak.dersler.map((ders) => {
    const parca = oge("span");
    parca.style.width = `${(ders.akts / tamGenislik) * 100}%`;
    return parca;
  });
  const sinir = oge("i");
  sinir.style.left = `${(denetim.maks_akts / tamGenislik) * 100}%`;
  bul("akts-cubugu").replaceChildren(...parcalar, sinir);

  bul("bulgular").replaceChildren(
    ...denetim.ihlaller.map((ihlal) => oge("li", `İhlal: ${ihlal.mesaj}`, "ihlal")),
    ...denetim.uyarilar.map((uyari) => oge("li", `Uyarı: ${uyari.mesaj}`, "uyari")),
  );
}

// Denetim sonucu yokken (yüklenirken veya hata olunca) eski sonuç ekranda kalmaz.
function denetimiTemizle(metin) {
  bul("akts-yazi").textContent = metin;
  bul("akts-sonuc").textContent = "";
  bul("akts").className = "akts";
  bul("akts-cubugu").replaceChildren();
  bul("bulgular").replaceChildren();
}

// ---------- Planı açma ve değiştirme ----------

function planBilgileri() {
  return {
    ogrenci_id: veri.ogrenci.id,
    donem_id: Number(bul("donem-secimi").value),
    ders_idler: taslak.dersler.map((ders) => ders.id),
  };
}

// Kayıtlı planı forma yerleştirir. plan boşsa yeni bir plan başlatır.
function planiAc(plan = null) {
  const sonDonem = veri.donemler.at(-1);  // API dönemleri tarih sırasıyla verir
  denetimNo += 1;  // önceki plan için yolda olan denetim yanıtı artık geçersizdir
  taslak.id = plan ? plan.id : null;
  taslak.dersler = plan ? [...plan.dersler] : [];
  taslak.degisti = false;

  bul("plan-adi").textContent = plan ? `Plan ${plan.id}` : "Yeni plan";
  bul("donem-secimi").replaceChildren(
    ...veri.donemler.map((donem) => secenek(donem.id, donemAdi(donem))));
  bul("donem-secimi").value = (plan ? plan.donem : sonDonem)?.id ?? "";
  bul("plan-durumu").value = plan ? plan.durum : "taslak";
  bul("plan-sil").hidden = !plan;
  bul("plan-alanlari").disabled = veri.donemler.length === 0;
  mesajGoster("plan-mesaj", veri.donemler.length ? "" : "Plan yapmak için önce dönem eklenmelidir.");

  planListesiniCiz();
  plandakiDersleriCiz();
  adresiGuncelle(taslak.id);
  // Onaydan sonra dönem sınırı, ön koşul veya ders kaydı değişmiş olabilir.
  if (plan?.durum === "onaylandi" && !plan.denetim.gecerli) {
    mesajGoster("plan-mesaj", "Bu plan onaylandıktan sonra kurallara aykırı hâle geldi. Yeniden düzenleyin.", "hata");
  }
  if (plan) denetimiCiz(plan.denetim);
  else if (sonDonem) taslagiDenetle();
  else denetimiTemizle("");
}

function planDegisti() {
  taslak.degisti = true;
  mesajGoster("plan-mesaj", "Kaydedilmemiş değişiklik var.");
}

function dersEkle() {
  const id = Number(bul("ders-secimi").value);
  if (!id) {
    mesajGoster("plan-mesaj", "Önce listeden bir ders seçin.", "hata");
    return;
  }
  taslak.dersler.push(veri.dersler.find((ders) => ders.id === id));
  planDegisti();
  plandakiDersleriCiz();
  taslagiDenetle();
}

function dersCikar(id) {
  taslak.dersler = taslak.dersler.filter((ders) => ders.id !== id);
  planDegisti();
  plandakiDersleriCiz();
  taslagiDenetle();
}

async function taslagiDenetle() {
  denetimNo += 1;
  const buDenetim = denetimNo;
  denetimiTemizle("Denetleniyor…");
  kartlariDenetle();  // öneri kartlarının kural sonucu da plana göre değişir
  try {
    const denetim = await istek("/planlar/denetle", "POST", planBilgileri());
    if (buDenetim === denetimNo) denetimiCiz(denetim);
  } catch (hata) {
    if (buDenetim !== denetimNo) return;
    denetimiTemizle("Plan denetlenemedi");
    mesajGoster("plan-mesaj", hata.message, "hata");
  }
}

// Kaydedilmemiş değişiklik varsa kullanıcıya sorar.
function plandanCikilabilirMi() {
  return !taslak.degisti || confirm("Plandaki kaydedilmemiş değişiklikler silinsin mi?");
}

// ---------- Kaydetme ve silme ----------

// Kayıt veya silme sürerken planla ilgili bütün denetimler kapatılır.
function planKilitle(kilitli) {
  for (const id of ["plan-alanlari", "plan-secimi", "yeni-plan", "oneri-alanlari"]) bul(id).disabled = kilitli;
  ogrenciSeciminiKilitle(kilitli);
}

async function planiKaydet(olay) {
  olay.preventDefault();
  const govde = { ...planBilgileri(), durum: bul("plan-durumu").value };

  planKilitle(true);
  mesajGoster("plan-mesaj", "Kaydediliyor…");
  try {
    const plan = taslak.id === null
      ? await istek("/planlar", "POST", govde)
      : await istek(`/planlar/${taslak.id}`, "PUT", govde);
    if (taslak.id === null) veri.planlar.push(plan);
    else veri.planlar = veri.planlar.map((eski) => (eski.id === plan.id ? plan : eski));
    planiAc(plan);
    akademikDurumuCiz();
    mesajGoster("plan-mesaj", plan.denetim.gecerli
      ? "Plan kaydedildi."
      : "Plan taslak olarak kaydedildi. Kural ihlalleri giderilmeden onaylanamaz.", "basari");
  } catch (hata) {
    mesajGoster("plan-mesaj", hata.message, "hata");
  } finally {
    planKilitle(false);
  }
}

async function planiSil() {
  if (!confirm(`Plan ${taslak.id} silinsin mi? Bu işlem geri alınamaz.`)) return;
  planKilitle(true);
  try {
    await istek(`/planlar/${taslak.id}`, "DELETE");
    veri.planlar = veri.planlar.filter((plan) => plan.id !== taslak.id);
    onerileriTemizle();
    planiAc();
    akademikDurumuCiz();
    mesajGoster("plan-mesaj", "Plan silindi.", "basari");
  } catch (hata) {
    mesajGoster("plan-mesaj", hata.message, "hata");
  } finally {
    planKilitle(false);
  }
}

// ---------- Olaylar ----------

bul("plan-secimi").addEventListener("change", (olay) => {
  if (!plandanCikilabilirMi()) {
    olay.target.value = taslak.id ?? "";
    return;
  }
  const id = Number(olay.target.value);
  onerileriTemizle();
  planiAc(veri.planlar.find((plan) => plan.id === id));
});
bul("yeni-plan").addEventListener("click", () => {
  if (!plandanCikilabilirMi()) return;
  onerileriTemizle();
  planiAc();
});
bul("ders-ekle").addEventListener("click", dersEkle);
bul("donem-secimi").addEventListener("change", () => {
  planDegisti();
  taslagiDenetle();
});
bul("plan-durumu").addEventListener("change", planDegisti);
bul("plan-formu").addEventListener("submit", planiKaydet);
bul("plan-sil").addEventListener("click", planiSil);

// Kaydedilmemiş değişiklik varken sekme kapatılırsa tarayıcı uyarır.
window.addEventListener("beforeunload", (olay) => {
  if (taslak.degisti) olay.preventDefault();
});
