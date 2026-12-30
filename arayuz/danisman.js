// Danışman görünümü (FR-10): öğrencinin geçmişi, planları, ihlalleri ve öneri kararları.
// Yalnızca okur: API'ye GET dışında istek göndermez. Kural sonuçları kural motorundan gelir.

function planKarti(plan) {
  const { denetim } = plan;
  const kart = oge("article", "", "oneri-karti");
  const dersler = oge("ul", "", "ders-listesi");
  dersler.append(...(plan.dersler.length
    ? plan.dersler.map((ders) => dersSatiri(ders, `${ders.akts} AKTS`))
    : [oge("li", "Planda ders yok.", "bos")]));

  const bulgular = oge("ul", "", "bulgular");
  bulgular.append(
    ...denetim.ihlaller.map((ihlal) => oge("li", `İhlal: ${ihlal.mesaj}`, "ihlal")),
    ...denetim.uyarilar.map((uyari) => oge("li", `Uyarı: ${uyari.mesaj}`, "uyari")),
  );

  kart.append(
    oge("h3", `Plan ${plan.id} · ${donemAdi(plan.donem)} · ${durumAdi(plan.durum)}`),
    dersler,
    oge("p",
      `${denetim.toplam_akts} / ${denetim.maks_akts} AKTS · ${denetim.gecerli ? "Kurallara uygun" : "Kural ihlali var"}`,
      `kural ${denetim.gecerli ? "uygun" : "ihlal"}`),
    bulgular,
  );
  return kart;
}

function oneriSatiri(oneri) {
  const satir = oge("li");
  const ayrintilar = oge("details");
  const ders = oneri.onerilen_ders;
  let baslik = `${ders ? `${ders.kod} ${ders.ad}` : oneri.ozet} · ${KARAR_ADLARI[oneri.karar]}`;
  if (oneri.secilen_ders) baslik += `, seçilen ders: ${oneri.secilen_ders.kod} ${oneri.secilen_ders.ad}`;
  ayrintilar.append(
    oge("summary", baslik),
    oge("p", oneri.ozet), ...paragraflar(oneri.gerekce), ...paragraflar(oneri.uyari));
  satir.append(ayrintilar, oge("small", `${tarihYaz(oneri.olusturma_tarihi)} · ${modelAdi(oneri.model_surumu)}`));
  return satir;
}

function ozetiCiz() {
  const ihlalliler = veri.planlar.filter((plan) => !plan.denetim.gecerli);
  bul("ozet-baslik").textContent = `${veri.ogrenci.takma_ad} · ${veri.ogrenci.seviye}. sınıf`;
  bul("ozet-hedef").textContent = `Hedef: ${veri.ogrenci.hedef || "yazılmamış"}`;

  let metin = "Kayıtlı plan yok.";
  if (ihlalliler.length) {
    metin = `Görüşülmesi gereken plan: ${ihlalliler.map((plan) => `Plan ${plan.id}`).join(", ")}`;
  } else if (veri.planlar.length) {
    metin = "Bütün planlar kurallara uygun.";
  }
  bul("ozet-durum").textContent = metin;
  bul("ozet-durum").className = `kural ${ihlalliler.length ? "ihlal" : veri.planlar.length ? "uygun" : ""}`;
}

async function ogrenciyiGoster(id) {
  bul("icerik").hidden = true;  // yüklenirken önceki öğrencinin bilgisi görünmesin
  bul("yeniden-dene").hidden = true;
  bul("secim-yok").hidden = Boolean(id);
  veri.ogrenci = veri.ogrenciler.find((ogrenci) => ogrenci.id === id) ?? null;
  adresiGuncelle();
  mesajGoster("genel-mesaj", "");
  if (!id) return;

  bul("ogrenci-secimi").disabled = true;  // yükleme bitmeden başka öğrenci seçilmesin
  mesajGoster("genel-mesaj", "Öğrenci bilgileri yükleniyor…");
  try {
    const [kayitlar, planlar, oneriler] = await Promise.all([
      istek(`/ogrenciler/${id}/kayitlar`),
      istek(`/ogrenciler/${id}/planlar`),
      istek(`/ogrenciler/${id}/oneriler`),
    ]);
    veri.kayitlar = kayitlar;
    veri.planlar = planlar;
    ozetiCiz();
    akademikDurumuCiz();
    bul("plan-kartlari").replaceChildren(
      ...(planlar.length ? planlar.map(planKarti) : [oge("p", "Kayıtlı plan yok.", "bos")]));
    listeyiDoldur("oneri-gecmisi", oneriler.map(oneriSatiri), "Henüz öneri yok.");
    bul("icerik").hidden = false;
    mesajGoster("genel-mesaj", "");
  } catch (hata) {
    mesajGoster("genel-mesaj", hata.message, "hata");
    bul("yeniden-dene").hidden = false;
  } finally {
    bul("ogrenci-secimi").disabled = false;
  }
}

async function baslat() {
  const adrestekiId = Number(new URLSearchParams(location.search).get("ogrenci"));
  bul("yeniden-dene").hidden = true;
  mesajGoster("genel-mesaj", "Yükleniyor…");
  try {
    veri.ogrenciler = await istek("/ogrenciler");
  } catch (hata) {
    mesajGoster("genel-mesaj", hata.message, "hata");
    bul("yeniden-dene").hidden = false;
    return;
  }
  const bulundu = veri.ogrenciler.some((ogrenci) => ogrenci.id === adrestekiId);
  bul("ogrenci-secimi").replaceChildren(
    secenek("", "Öğrenci seçin"),
    ...veri.ogrenciler.map((ogrenci) => secenek(ogrenci.id, ogrenci.takma_ad)));
  bul("ogrenci-secimi").value = bulundu ? adrestekiId : "";
  await ogrenciyiGoster(bulundu ? adrestekiId : 0);
  if (adrestekiId && !bulundu) {
    mesajGoster("genel-mesaj", "Adresteki öğrenci bulunamadı. Listeden başka bir öğrenci seçin.");
  }
}

bul("ogrenci-secimi").addEventListener("change", (olay) => ogrenciyiGoster(Number(olay.target.value)));
bul("yeniden-dene").addEventListener("click", baslat);

baslat();
