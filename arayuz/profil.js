// Öğrenci seçme listesi ve profil formu.

function ogrenciListesiniCiz() {
  bul("ogrenci-secimi").replaceChildren(
    secenek("", "Öğrenci seçin"),
    ...veri.ogrenciler.map((ogrenci) => secenek(ogrenci.id, ogrenci.takma_ad)),
  );
  bul("ogrenci-secimi").value = veri.ogrenci ? veri.ogrenci.id : "";
  bul("ogrenci-kartlari").replaceChildren(...veri.ogrenciler.map(ogrenciKarti));
}

// Karşılama ekranındaki kart, üstteki listeden seçim yapmakla aynı işi görür.
function ogrenciKarti(ogrenci) {
  const kart = dugme("", () => {
    bul("ogrenci-secimi").value = ogrenci.id;
    bul("ogrenci-secimi").dispatchEvent(new Event("change"));
  }, "ogrenci-karti");
  // "ogrenci_a" -> "A". Harf yalnızca süstür, ekran okuyucu adı zaten okur.
  const harf = oge("b", ogrenci.takma_ad.split("_").pop().charAt(0).toLocaleUpperCase("tr-TR"), "harf");
  harf.setAttribute("aria-hidden", "true");
  kart.append(
    harf, oge("strong", ogrenci.takma_ad), oge("small", `${ogrenci.seviye}. sınıf`),
    oge("span", ogrenci.hedef || "Hedef yazılmamış"));
  return kart;
}

// Bir istek sürerken öğrenci değiştirilirse yanıt yanlış öğrenciye yazılabilir.
function ogrenciSeciminiKilitle(kilitli) {
  bul("ogrenci-secimi").disabled = kilitli;
  bul("yeni-profil").disabled = kilitli;
}

// Seçili öğrencinin bilgilerini, öğrenci yoksa boş formu gösterir.
function profiliCiz() {
  const ogrenci = veri.ogrenci;
  bul("profil-baslik").textContent = ogrenci ? ogrenci.takma_ad : "Yeni profil";
  bul("profil-ozet").textContent = ogrenci
    ? `${ogrenci.seviye}. sınıf · Hedef: ${ogrenci.hedef || "yazılmamış"}`
    : "Bilgileri doldurup kaydedin.";
  bul("profil-detay").open = !ogrenci;  // kayıtlı profilde form kapalı başlar
  bul("takma-ad").value = ogrenci ? ogrenci.takma_ad : "";
  bul("hedef").value = ogrenci?.hedef ?? "";
  bul("seviye").value = ogrenci ? ogrenci.seviye : "1";
  mesajGoster("profil-mesaj", "");
}

async function profiliKaydet(olay) {
  olay.preventDefault();  // tarayıcı sayfayı yenilemesin
  const dugme = bul("profil-kaydet");
  const yeniMi = veri.ogrenci === null;
  const bilgiler = {
    takma_ad: bul("takma-ad").value,
    hedef: bul("hedef").value.trim() || null,
    seviye: Number(bul("seviye").value),
  };

  dugme.disabled = true;
  ogrenciSeciminiKilitle(true);
  mesajGoster("profil-mesaj", "Kaydediliyor…");
  try {
    if (yeniMi) {
      const ogrenci = await istek("/ogrenciler", "POST", bilgiler);
      veri.ogrenciler.push(ogrenci);
      await ogrenciAc(ogrenci.id);
    } else {
      const ogrenci = await istek(`/ogrenciler/${veri.ogrenci.id}`, "PUT", bilgiler);
      veri.ogrenciler = veri.ogrenciler.map((eski) => (eski.id === ogrenci.id ? ogrenci : eski));
      veri.ogrenci = ogrenci;
      ogrenciListesiniCiz();
      profiliCiz();
    }
    mesajGoster("profil-mesaj", "Profil kaydedildi.", "basari");
  } catch (hata) {
    mesajGoster("profil-mesaj", hata.message, "hata");
  } finally {
    dugme.disabled = false;
    ogrenciSeciminiKilitle(false);
  }
}

bul("profil-formu").addEventListener("submit", profiliKaydet);
