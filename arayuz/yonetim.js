// Yönetim ekranı (FR-02): ders, ön koşul, dönem ve ders kaydı ekleme, düzenleme, silme.
// Geçerlilik denetimi API'dedir, burada yalnızca API'nin mesajı gösterilir.

// Düzenlenen kaydın id'si. Boşsa form yeni kayıt ekler.
const duzenlenen = { ders: null, donem: null };

// Seçenek değeri "durum:not" biçimindedir. Notlar api/rotalar/kayitlar.py ile aynıdır.
const KAYIT_DURUMLARI = [
  ["devam_ediyor:", "Devam ediyor"],
  ...["AA", "BA", "BB", "CB", "CC", "DC", "DD"].map((not) => [`tamamlandi:${not}`, `Tamamlandı, ${not}`]),
  ...["FD", "FF"].map((not) => [`basarisiz:${not}`, `Başarısız, ${not}`]),
];

const dersSecenekleri = (dersler) => [
  secenek("", "Ders seçin"), ...dersler.map((ders) => secenek(ders.id, `${ders.kod} ${ders.ad}`))];

// İşlemi yapar ve sonucunu ilgili bölümde gösterir. İşlem sürerken sayfa kilitlenir.
async function uygula(mesajId, islem, basariMetni) {
  bul("icerik").inert = true;
  try {
    await islem();
    mesajGoster(mesajId, basariMetni, "basari");
  } catch (hata) {
    mesajGoster(mesajId, hata.message, "hata");
  } finally {
    bul("icerik").inert = false;
    bul(mesajId).scrollIntoView({ block: "nearest" });  // uzun listede sonuç gözden kaçmasın
  }
}

// Satırın sağına işlem düğmelerini koyar: [["Düzenle", işlev], ["Sil", işlev]]
function islemliSatir(ders, ayrinti, islemler) {
  const satir = dersSatiri(ders, ayrinti);
  const dugmeler = oge("div", "", "satir-dugmeleri");
  for (const [metin, islev] of islemler) {
    const yeni = dugme(metin, islev, metin === "Sil" ? "tehlike" : "");
    yeni.setAttribute("aria-label", `${ders.kod}: ${metin}`);
    dugmeler.append(yeni);
  }
  satir.append(dugmeler);
  return satir;
}

// ---------- Dersler ----------

function dersleriCiz() {
  listeyiDoldur("dersler", veri.dersler.map((ders) => islemliSatir(ders, `${ders.akts} AKTS`, [
    ["Düzenle", () => dersFormunuAc(ders)],
    ["Sil", () => dersSil(ders)],
  ])), "Kayıtlı ders yok.");
  bul("kayit-ders").replaceChildren(...dersSecenekleri(veri.dersler));
}

async function dersleriYukle() {
  veri.dersler = await istek("/dersler");
  dersleriCiz();
}

// ders verilmezse form yeni ders için boşaltılır.
function dersFormunuAc(ders = null) {
  duzenlenen.ders = ders ? ders.id : null;
  bul("ders-form-adi").textContent = ders ? `${ders.kod} dersini düzenle` : "Yeni ders";
  bul("ders-kod").value = ders ? ders.kod : "";
  bul("ders-ad").value = ders ? ders.ad : "";
  bul("ders-akts").value = ders ? ders.akts : "";
  bul("ders-vazgec").hidden = !ders;
  bul("onkosul-alani").hidden = true;
  mesajGoster("ders-mesaj", "");
  if (!ders) return;
  bul("ders-formu").scrollIntoView({ block: "nearest" });
  bul("ders-kod").focus();
  onkosullariYukle(ders.id).catch((hata) => mesajGoster("ders-mesaj", hata.message, "hata"));
}

async function onkosullariYukle(dersId) {
  const onkosullar = await istek(`/dersler/${dersId}/onkosullar`);
  if (duzenlenen.ders !== dersId) return;  // bu sırada başka ders açılmış
  const disarida = [dersId, ...onkosullar.map((ders) => ders.id)];
  listeyiDoldur("onkosullar", onkosullar.map((onkosul) => islemliSatir(onkosul, `${onkosul.akts} AKTS`, [
    ["Sil", () => uygula("ders-mesaj", async () => {
      await istek(`/dersler/${dersId}/onkosullar/${onkosul.id}`, "DELETE");
      await onkosullariYukle(dersId);
    }, "Ön koşul kaldırıldı.")],
  ])), "Ön koşulu yok.");
  bul("onkosul-secimi").replaceChildren(
    ...dersSecenekleri(veri.dersler.filter((ders) => !disarida.includes(ders.id))));
  bul("onkosul-alani").hidden = false;
}

function dersKaydet(olay) {
  olay.preventDefault();
  const id = duzenlenen.ders;
  const govde = {
    kod: bul("ders-kod").value, ad: bul("ders-ad").value, akts: Number(bul("ders-akts").value),
  };
  uygula("ders-mesaj", async () => {
    const ders = await istek(id ? `/dersler/${id}` : "/dersler", id ? "PUT" : "POST", govde);
    await dersleriYukle();
    dersFormunuAc(ders);  // yeni eklenen derse hemen ön koşul eklenebilir
    await kayitlariYukle();
  }, "Ders kaydedildi. Ön koşullarını aşağıdan düzenleyebilirsiniz.");
}

function dersSil(ders) {
  if (!confirm(`${ders.kod} dersi silinsin mi?`)) return;
  uygula("ders-mesaj", async () => {
    await istek(`/dersler/${ders.id}`, "DELETE");
    if (duzenlenen.ders === ders.id) dersFormunuAc();
    await dersleriYukle();
  }, `${ders.kod} silindi.`);
}

function onkosulEkle() {
  const dersId = duzenlenen.ders;
  const onkosulId = Number(bul("onkosul-secimi").value);
  if (!onkosulId) {
    mesajGoster("ders-mesaj", "Önce listeden bir ders seçin.", "hata");
    return;
  }
  uygula("ders-mesaj", async () => {
    await istek(`/dersler/${dersId}/onkosullar`, "POST", { onkosul_ders_id: onkosulId });
    await onkosullariYukle(dersId);
  }, "Ön koşul eklendi.");
}

// ---------- Dönemler ----------

async function donemleriYukle() {
  veri.donemler = await istek("/donemler");
  listeyiDoldur("donemler", veri.donemler.map((donem) => islemliSatir(
    { kod: donem.ad, ad: `${donem.yil}-${donem.yil + 1}` }, `En fazla ${donem.maks_akts} AKTS`, [
      ["Düzenle", () => donemFormunuAc(donem)],
      ["Sil", () => donemSil(donem)],
    ])), "Kayıtlı dönem yok.");
  bul("kayit-donem").replaceChildren(
    secenek("", "Dönem seçin"), ...veri.donemler.map((donem) => secenek(donem.id, donemAdi(donem))));
}

function donemFormunuAc(donem = null) {
  duzenlenen.donem = donem ? donem.id : null;
  bul("donem-form-adi").textContent = donem ? `${donemAdi(donem)} dönemini düzenle` : "Yeni dönem";
  bul("donem-yil").value = donem ? donem.yil : "";
  bul("donem-ad").value = donem ? donem.ad : "Güz";
  bul("donem-akts").value = donem ? donem.maks_akts : 30;
  bul("donem-vazgec").hidden = !donem;
  mesajGoster("donem-mesaj", "");
  if (donem) bul("donem-yil").focus();
}

function donemKaydet(olay) {
  olay.preventDefault();
  const id = duzenlenen.donem;
  const govde = {
    yil: Number(bul("donem-yil").value), ad: bul("donem-ad").value, maks_akts: Number(bul("donem-akts").value),
  };
  uygula("donem-mesaj", async () => {
    await istek(id ? `/donemler/${id}` : "/donemler", id ? "PUT" : "POST", govde);
    donemFormunuAc();
    await donemleriYukle();
    await kayitlariYukle();
  }, "Dönem kaydedildi.");
}

function donemSil(donem) {
  if (!confirm(`${donemAdi(donem)} dönemi silinsin mi?`)) return;
  uygula("donem-mesaj", async () => {
    await istek(`/donemler/${donem.id}`, "DELETE");
    if (duzenlenen.donem === donem.id) donemFormunuAc();
    await donemleriYukle();
  }, "Dönem silindi.");
}

// ---------- Ders kayıtları ----------

async function kayitlariYukle() {
  const ogrenciId = Number(bul("kayit-ogrenci").value);
  bul("kayit-formu").hidden = !ogrenciId;
  if (!ogrenciId) {
    listeyiDoldur("kayitlar", [], "Önce bir öğrenci seçin.");
    return;
  }
  const kayitlar = await istek(`/ogrenciler/${ogrenciId}/kayitlar`);
  if (Number(bul("kayit-ogrenci").value) !== ogrenciId) return;  // bu sırada öğrenci değişmiş
  const durumMetni = (kayit) => KAYIT_DURUMLARI.find(
    ([deger]) => deger === `${kayit.durum}:${kayit.sonuc ?? ""}`)[1];
  listeyiDoldur("kayitlar", kayitlar.map((kayit) => islemliSatir(
    kayit.ders, `${donemAdi(kayit.donem)} · ${durumMetni(kayit)}`, [
      ["Sil", () => {
        if (!confirm(`${kayit.ders.kod} kaydı silinsin mi?`)) return;
        uygula("kayit-mesaj", async () => {
          await istek(`/kayitlar/${kayit.id}`, "DELETE");
          await kayitlariYukle();
        }, "Ders kaydı silindi.");
      }],
    ])), "Bu öğrencinin ders kaydı yok.");
}

function kayitEkle(olay) {
  olay.preventDefault();
  const [durum, sonuc] = bul("kayit-durum").value.split(":");
  const govde = {
    ogrenci_id: Number(bul("kayit-ogrenci").value),
    ders_id: Number(bul("kayit-ders").value),
    donem_id: Number(bul("kayit-donem").value),
    durum,
    sonuc: sonuc || null,
  };
  uygula("kayit-mesaj", async () => {
    await istek("/kayitlar", "POST", govde);
    bul("kayit-ders").value = "";
    await kayitlariYukle();
  }, "Ders kaydı eklendi.");
}

// ---------- Başlangıç ----------

async function baslat() {
  bul("yeniden-dene").hidden = true;
  mesajGoster("genel-mesaj", "Yükleniyor…");
  try {
    veri.ogrenciler = await istek("/ogrenciler");
    await dersleriYukle();
    await donemleriYukle();
    bul("kayit-ogrenci").replaceChildren(
      secenek("", "Öğrenci seçin"),
      ...veri.ogrenciler.map((ogrenci) => secenek(ogrenci.id, ogrenci.takma_ad)));
    bul("kayit-durum").replaceChildren(...KAYIT_DURUMLARI.map(([deger, metin]) => secenek(deger, metin)));
    await kayitlariYukle();
    bul("icerik").hidden = false;
    mesajGoster("genel-mesaj", "");
  } catch (hata) {
    mesajGoster("genel-mesaj", hata.message, "hata");
    bul("yeniden-dene").hidden = false;
  }
}

// Aynı anda tek bölüm görünür.
const sekmeler = document.querySelectorAll("[data-bolum]");
for (const sekme of sekmeler) {
  sekme.addEventListener("click", () => {
    for (const diger of sekmeler) {
      diger.setAttribute("aria-pressed", diger === sekme);
      bul(diger.dataset.bolum).hidden = diger !== sekme;
    }
  });
}

bul("ders-formu").addEventListener("submit", dersKaydet);
bul("ders-vazgec").addEventListener("click", () => dersFormunuAc());
bul("onkosul-ekle").addEventListener("click", onkosulEkle);
bul("donem-formu").addEventListener("submit", donemKaydet);
bul("donem-vazgec").addEventListener("click", () => donemFormunuAc());
bul("kayit-formu").addEventListener("submit", kayitEkle);
bul("kayit-ogrenci").addEventListener("change", () => {
  mesajGoster("kayit-mesaj", "");
  kayitlariYukle().catch((hata) => mesajGoster("kayit-mesaj", hata.message, "hata"));
});
bul("yeniden-dene").addEventListener("click", baslat);

baslat();
