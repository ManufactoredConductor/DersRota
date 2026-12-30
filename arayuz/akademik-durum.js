// Öğrencinin geçmiş dersleri ve kayıtlı planlarındaki dersler.

function dersSatiri(ders, ayrinti) {
  const satir = oge("li");
  satir.append(oge("strong", ders.kod), oge("span", ders.ad), oge("small", ayrinti));
  return satir;
}

// Üstteki üç sayı. Aynı ders birden çok kayıtta veya planda olsa da bir kez sayılır.
function ozetSayilariCiz() {
  const topla = (dersler) => [...new Map(dersler.map((ders) => [ders.id, ders.akts])).values()]
    .reduce((toplam, akts) => toplam + akts, 0);
  const kayitli = (durum) => veri.kayitlar.filter((kayit) => kayit.durum === durum).map((kayit) => kayit.ders);
  const sayilar = [
    ["Tamamlanan", topla(kayitli("tamamlandi"))],
    ["Devam eden", topla(kayitli("devam_ediyor"))],
    ["Planlanan", topla(veri.planlar.flatMap((plan) => plan.dersler))],
  ];
  bul("ozet-sayilar").replaceChildren(...sayilar.map(([ad, akts]) => {
    const kutu = oge("div");
    kutu.append(oge("dt", ad), oge("dd", `${akts} AKTS`));
    return kutu;
  }));
}

// Grubu ders sayısıyla birlikte yazar, boş grubu gizler.
function grubuCiz(id, satirlar) {
  bul(id).replaceChildren(...satirlar);
  bul(`${id}-sayi`).textContent = `${satirlar.length} ders`;
  bul(id).closest("details").hidden = satirlar.length === 0;
}

function akademikDurumuCiz() {
  ozetSayilariCiz();
  const kayitSatirlari = (durum) => veri.kayitlar
    .filter((kayit) => kayit.durum === durum)
    .map((kayit) => dersSatiri(
      kayit.ders,
      [donemAdi(kayit.donem), `${kayit.ders.akts} AKTS`, kayit.sonuc].filter(Boolean).join(" · "),
    ));

  const planSatirlari = veri.planlar.flatMap((plan) => plan.dersler.map((ders) => dersSatiri(
    ders, `${donemAdi(plan.donem)} · ${ders.akts} AKTS · ${durumAdi(plan.durum)}`)));

  grubuCiz("tamamlanan", kayitSatirlari("tamamlandi"));
  grubuCiz("devam-eden", kayitSatirlari("devam_ediyor"));
  grubuCiz("basarisiz", kayitSatirlari("basarisiz"));
  grubuCiz("planlanan", planSatirlari);
}
