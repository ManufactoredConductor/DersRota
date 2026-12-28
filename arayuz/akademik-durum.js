// Öğrencinin geçmiş dersleri ve kayıtlı planlarındaki dersler.

function dersSatiri(ders, ayrinti) {
  const satir = oge("li");
  satir.append(oge("strong", ders.kod), oge("span", ders.ad), oge("small", ayrinti));
  return satir;
}

function akademikDurumuCiz() {
  const kayitSatirlari = (durum) => veri.kayitlar
    .filter((kayit) => kayit.durum === durum)
    .map((kayit) => dersSatiri(
      kayit.ders,
      [donemAdi(kayit.donem), `${kayit.ders.akts} AKTS`, kayit.sonuc].filter(Boolean).join(" · "),
    ));

  const planSatirlari = veri.planlar.flatMap((plan) => plan.dersler.map((ders) => dersSatiri(
    ders, `${donemAdi(plan.donem)} · ${ders.akts} AKTS · ${durumAdi(plan.durum)}`)));

  listeyiDoldur("tamamlanan", kayitSatirlari("tamamlandi"), "Tamamlanan ders yok.");
  listeyiDoldur("devam-eden", kayitSatirlari("devam_ediyor"), "Devam eden ders yok.");
  listeyiDoldur("basarisiz", kayitSatirlari("basarisiz"), "Başarısız ders yok.");
  listeyiDoldur("planlanan", planSatirlari, "Planlanan ders yok.");
}
