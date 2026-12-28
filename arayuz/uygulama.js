// Sayfanın başlangıcı ve öğrenci değiştirme.

// Öğrenci seçiliyken üç bölüm, yeni profilde yalnızca form gösterilir.
function bolumleriGoster({ profil, ogrenciVar }) {
  bul("secim-yok").hidden = profil;
  bul("profil").hidden = !profil;
  bul("akademik-durum").hidden = !ogrenciVar;
  bul("plan").hidden = !ogrenciVar;
  bul("oneriler").hidden = !ogrenciVar;
}

function ogrenciyiKapat() {
  veri.ogrenci = null;
  veri.kayitlar = [];
  veri.planlar = [];
  taslak.degisti = false;
  onerileriTemizle();
  adresiGuncelle();
  ogrenciListesiniCiz();
}

// Öğrencinin kayıtlarını ve planlarını getirir. planId verilirse o planı açar.
async function ogrenciAc(id, planId = null) {
  ogrenciSeciminiKilitle(true);  // yükleme bitmeden başka öğrenci seçilmesin
  mesajGoster("genel-mesaj", "Öğrenci bilgileri yükleniyor…");
  try {
    const [kayitlar, planlar] = await Promise.all([
      istek(`/ogrenciler/${id}/kayitlar`),
      istek(`/ogrenciler/${id}/planlar`),
    ]);
    veri.ogrenci = veri.ogrenciler.find((ogrenci) => ogrenci.id === id);
    veri.kayitlar = kayitlar;
    veri.planlar = planlar;

    const plan = planlar.find((aday) => aday.id === planId);
    ogrenciListesiniCiz();
    profiliCiz();
    akademikDurumuCiz();
    onerileriTemizle();
    planiAc(plan);
    gecmisiYukle();  // beklenmez: geçmiş alınamasa da plan kullanılabilir
    if (planId && !plan) mesajGoster("plan-mesaj", "Adresteki plan bulunamadı, yeni plan açıldı.");
    bolumleriGoster({ profil: true, ogrenciVar: true });
    mesajGoster("genel-mesaj", "");
  } finally {
    ogrenciSeciminiKilitle(false);
  }
}

async function baslat() {
  bul("icerik").hidden = true;
  bul("yeniden-dene").hidden = true;
  mesajGoster("genel-mesaj", "Yükleniyor…");
  try {
    [veri.ogrenciler, veri.dersler, veri.donemler] = await Promise.all([
      istek("/ogrenciler"), istek("/dersler"), istek("/donemler"),
    ]);

    const adres = new URLSearchParams(location.search);
    const ogrenciId = Number(adres.get("ogrenci"));
    let mesaj = "";
    ogrenciListesiniCiz();
    if (veri.ogrenciler.some((ogrenci) => ogrenci.id === ogrenciId)) {
      await ogrenciAc(ogrenciId, Number(adres.get("plan")) || null);
    } else {
      if (ogrenciId) mesaj = "Adresteki öğrenci bulunamadı. Listeden başka bir öğrenci seçin.";
      ogrenciyiKapat();
      bolumleriGoster({ profil: false, ogrenciVar: false });
    }
    bul("icerik").hidden = false;
    mesajGoster("genel-mesaj", mesaj);
  } catch (hata) {
    mesajGoster("genel-mesaj", hata.message, "hata");
    bul("yeniden-dene").hidden = false;
  }
}

bul("ogrenci-secimi").addEventListener("change", async (olay) => {
  const id = Number(olay.target.value);
  if (!plandanCikilabilirMi()) {
    olay.target.value = veri.ogrenci ? veri.ogrenci.id : "";
    return;
  }
  if (!id) {
    ogrenciyiKapat();
    bolumleriGoster({ profil: false, ogrenciVar: false });
    return;
  }
  try {
    await ogrenciAc(id);
  } catch (hata) {
    olay.target.value = veri.ogrenci ? veri.ogrenci.id : "";
    mesajGoster("genel-mesaj", hata.message, "hata");
  }
});

bul("yeni-profil").addEventListener("click", () => {
  if (!plandanCikilabilirMi()) return;
  ogrenciyiKapat();
  profiliCiz();
  bolumleriGoster({ profil: true, ogrenciVar: false });
  bul("takma-ad").focus();
});

bul("yeniden-dene").addEventListener("click", baslat);

baslat();
