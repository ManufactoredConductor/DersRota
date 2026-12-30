"""AI önerisi uçları: öneri isteme, karar verme ve öneri geçmişi (P3-13, P3-15, P3-16).

AI yalnızca önerir. Bir dersin alınıp alınamayacağına kural motoru karar verir.
Bu uçlar planı değiştirmez, dersi plana arayüz ekler.
"""

import logging
import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from api import ai_servisi
from api.oneri_modelleri import KararGiris, Oneri, OneriGiris
from api.rotalar.dersler import ders_getir, dersleri_listele, onkosullari_listele
from api.rotalar.ogrenciler import ogrenci_getir
from api.rotalar.planlar import denetim_yap, plan_getir
from api.veritabani import Baglanti

HEDEF_SINIRI = 300  # AI'ye hedefin en fazla bu kadar karakteri gider

ELLE_DEVAM = "Planınızı elle hazırlamaya devam edebilirsiniz."
ALINAMADI = f"Öneri şu anda alınamıyor. {ELLE_DEVAM}"

# AI hata türü -> (HTTP kodu, kullanıcının göreceği mesaj)
AI_HATALARI = {
    ai_servisi.AyarEksik: (503, f"AI servisi ayarlanmamış. {ELLE_DEVAM}"),
    ai_servisi.Ulasilamadi: (503, ALINAMADI),
    ai_servisi.BozukYanit: (503, ALINAMADI),
    ai_servisi.SinirAsildi: (
        429, "Öneri sınırına ulaşıldı. Planınızı elle hazırlayabilirsiniz."),
}


def surumu_denetle(db: Baglanti) -> None:
    """Güncellenmemiş veri tabanında anlaşılır bir mesaj verir."""
    if db.execute("PRAGMA user_version").fetchone()[0] < 2:
        raise HTTPException(503, "Veri tabanı eski sürümde. Proje klasöründe şu komutu "
                                 "çalıştırın: python db/guncelle.py")


router = APIRouter(tags=["AI önerileri"], dependencies=[Depends(surumu_denetle)])


# ---------- Yardımcılar ----------

def girdiyi_hazirla(ogrenci_id: int, donem_id: int, ders_idler: list[int],
                    db: sqlite3.Connection) -> dict:
    """AI'ye gidecek veriyi toplar. Takma ad, id ve harf notu burada yer almaz."""
    hedef = (ogrenci_getir(ogrenci_id, db)["hedef"] or "").strip()
    denetim = denetim_yap(ogrenci_id, donem_id, ders_idler, db)
    if not hedef:
        raise HTTPException(422, "Öneri alabilmek için önce profilinize akademik hedefinizi "
                                 "yazıp kaydedin.")

    kayitlar = db.execute(
        "SELECT ders_id, durum FROM DersKaydi WHERE ogrenci_id = ?", (ogrenci_id,)).fetchall()
    tamamlanan = {kayit["ders_id"] for kayit in kayitlar if kayit["durum"] == "tamamlandi"}
    devam_eden = {kayit["ders_id"] for kayit in kayitlar if kayit["durum"] == "devam_ediyor"}
    dersler = dersleri_listele(db)

    return {
        "hedef": hedef[:HEDEF_SINIRI],
        "tamamlanan_dersler": [ders["kod"] for ders in dersler if ders["id"] in tamamlanan],
        "ders_katalogu": [
            {
                "kod": ders["kod"],
                "ad": ders["ad"],
                "akts": ders["akts"],
                "onkosullar": [onkosul["kod"] for onkosul in onkosullari_listele(ders["id"], db)],
                # Kural motorunun sonucu. AI'ye yol gösterir, yanıt yine de yeniden denetlenir.
                "alinabilir": not engelleri_bul(ogrenci_id, donem_id, ders_idler, ders, db),
            }
            for ders in dersler
            if ders["id"] not in tamamlanan | devam_eden | set(ders_idler)
        ],
        "plan_kisitlari": {
            "maks_akts": denetim["maks_akts"],
            "plandaki_dersler": [ders["kod"] for ders in dersler if ders["id"] in ders_idler],
            "kalan_akts": max(0, denetim["maks_akts"] - denetim["toplam_akts"]),
        },
    }


def gecersizleri_at(oneriler: list[dict], girdi: dict) -> list[dict]:
    """Katalogda olmayan ve tekrar eden dersleri atar."""
    katalog = {ders["kod"] for ders in girdi["ders_katalogu"]}
    kalanlar = {}
    for oneri in oneriler:
        kod = oneri["ders_kodu"]
        if kod in katalog and kod not in kalanlar:
            kalanlar[kod] = oneri
    if len(kalanlar) < len(oneriler):
        logging.getLogger("uvicorn.error").warning(
            "AI önerisi atıldı: %d ders katalogda yok veya tekrar", len(oneriler) - len(kalanlar))
    return list(kalanlar.values())


def engelleri_bul(ogrenci_id: int, donem_id: int, ders_idler: list[int], ders: dict,
                  db: sqlite3.Connection) -> list[str]:
    """Dersi plana eklenmiş gibi denetler, eklenmesini engelleyen ihlal mesajlarını verir.

    Plandaki başka bir derse ait eski ihlaller bu dersi engellemez. "ders" alanı boş olan
    ihlal (AKTS aşımı) bütün planla ilgilidir ve engeller.
    """
    denetim = denetim_yap(ogrenci_id, donem_id, [*ders_idler, ders["id"]], db)
    return [ihlal["mesaj"] for ihlal in denetim["ihlaller"] if ihlal["ders"] in (None, ders["kod"])]


def tek_satir(metin: str) -> str:
    """AI metnindeki satır sonlarını siler. Yoksa AI sahte bir "Kural:" satırı yazabilirdi."""
    return " ".join(metin.split())


def oneriyi_kaydet(giris: OneriGiris, oneri: dict, model: str, db: sqlite3.Connection) -> int:
    """Öneriyi kural motorundan geçirip kaydeder. Açık bir transaction içinde çağrılır."""
    ders = db.execute("SELECT * FROM Ders WHERE kod = ?", (oneri["ders_kodu"],)).fetchone()
    if ders is None:
        raise HTTPException(409, "Ders listesi bu sırada değişti. Yeniden öneri isteyin.")
    engeller = engelleri_bul(giris.ogrenci_id, giris.donem_id, giris.ders_idler, ders, db)

    bilgiler = "; ".join(tek_satir(bilgi) for bilgi in oneri["kullanilan_bilgiler"])
    uyarilar = [f"AI: {tek_satir(oneri['uyari'])}"] if oneri["uyari"] else []
    uyarilar += [f"Kural: {mesaj}" for mesaj in engeller]

    sonuc = db.execute(
        "INSERT INTO AI_Oneri (ogrenci_id, plan_id, ozet, gerekce, uyari, model_surumu) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (giris.ogrenci_id, giris.plan_id, tek_satir(oneri["oneri"]),
         f"{tek_satir(oneri['gerekce'])}\nKullanılan bilgiler: {bilgiler}",
         "\n".join(uyarilar) or None, model),
    )
    db.execute("INSERT INTO AI_OneriDers (oneri_id, ders_id, kaynak) VALUES (?, ?, 'ai')",
               (sonuc.lastrowid, ders["id"]))
    return sonuc.lastrowid


def oneri_dersi(oneri_id: int, kaynak: str, db: sqlite3.Connection) -> dict | None:
    satir = db.execute(
        """
        SELECT d.* FROM AI_OneriDers o JOIN Ders d ON d.id = o.ders_id
        WHERE o.oneri_id = ? AND o.kaynak = ?
        """,
        (oneri_id, kaynak),
    ).fetchone()
    return dict(satir) if satir else None


def oneri_getir(oneri_id: int, db: sqlite3.Connection) -> dict:
    satir = db.execute("SELECT * FROM AI_Oneri WHERE id = ?", (oneri_id,)).fetchone()
    if satir is None:
        raise HTTPException(404, "Öneri bulunamadı.")
    return {
        **dict(satir),
        "karar": satir["durum"],
        "onerilen_ders": oneri_dersi(oneri_id, "ai", db),
        "secilen_ders": oneri_dersi(oneri_id, "kullanici", db),
    }


def eklenecek_dersi_bul(giris: KararGiris, oneri: dict, db: sqlite3.Connection) -> dict:
    """Kabulde AI'nin önerdiği, düzenlemede kullanıcının seçtiği dersi verir."""
    onerilen = oneri["onerilen_ders"]
    if giris.karar == "kabul":
        if onerilen is None:
            raise HTTPException(409, "Bu öneride ders bilgisi olmadığı için kabul edilemez.")
        return onerilen
    if giris.ders_id is None:
        raise HTTPException(422, "ders_id: düzenlemede bir ders seçilmelidir")
    if onerilen and giris.ders_id == onerilen["id"]:
        raise HTTPException(422, "ders_id: önerilenden farklı bir ders seçilmelidir")
    return ders_getir(giris.ders_id, db)


# ---------- Uçlar ----------

@router.post("/oneriler", status_code=201)
def oneri_al(giris: OneriGiris, db: Baglanti) -> list[Oneri]:
    """AI'den öneri ister, kural motoruyla denetler ve 'beklemede' olarak kaydeder."""
    girdi = girdiyi_hazirla(giris.ogrenci_id, giris.donem_id, giris.ders_idler, db)
    if giris.plan_id is not None:
        if plan_getir(giris.plan_id, db)["ogrenci_id"] != giris.ogrenci_id:
            raise HTTPException(422, "Seçilen plan bu öğrenciye ait değil.")
    if not girdi["ders_katalogu"]:
        raise HTTPException(409, "Önerilebilecek ders kalmadı. Bütün dersler tamamlanmış, "
                                 "sürüyor veya planda.")

    # Yanıt saniyeler sürebilir. Bu sırada açık bir yazma işlemi yoktur.
    try:
        oneriler, model = ai_servisi.oneri_iste(girdi, giris.ogrenci_id)
    except ai_servisi.AIHatasi as hata:
        raise HTTPException(*AI_HATALARI[type(hata)])
    oneriler = gecersizleri_at(oneriler, girdi)
    if not oneriler:
        raise HTTPException(503, f"Uygun bir öneri üretilemedi. {ELLE_DEVAM}")

    with db:  # önerilerin hepsi birlikte kaydedilir, hata olursa hepsi geri alınır
        db.execute("BEGIN IMMEDIATE")
        if giris.plan_id is not None:
            plan_getir(giris.plan_id, db)  # plan beklerken silindiyse 404 verir
        idler = [oneriyi_kaydet(giris, oneri, model, db) for oneri in oneriler]
    return [oneri_getir(oneri_id, db) for oneri_id in idler]


@router.put("/oneriler/{oneri_id}/karar")
def karar_ver(oneri_id: int, giris: KararGiris, db: Baglanti) -> Oneri:
    """Kararı kaydeder. Kabul ve düzenlemede ders, o anki planla yeniden denetlenir."""
    if giris.karar not in ("kabul", "ret", "duzenlendi"):
        raise HTTPException(422, "karar: kabul, ret veya duzenlendi olmalıdır")
    with db:
        db.execute("BEGIN IMMEDIATE")  # aynı öneriye iki karar aynı anda verilemesin
        oneri = oneri_getir(oneri_id, db)
        if oneri["karar"] != "beklemede":
            raise HTTPException(409, "Bu öneri için daha önce karar verilmiş.")

        if giris.karar != "ret":
            ders = eklenecek_dersi_bul(giris, oneri, db)
            if ders["id"] in giris.ders_idler:
                raise HTTPException(409, f"{ders['kod']} zaten planda.")
            engeller = engelleri_bul(
                oneri["ogrenci_id"], giris.donem_id, giris.ders_idler, ders, db)
            if engeller:
                raise HTTPException(409, f"Bu ders şu an alınamaz: {' '.join(engeller)}")
        if giris.karar == "duzenlendi":
            db.execute(
                "INSERT INTO AI_OneriDers (oneri_id, ders_id, kaynak) VALUES (?, ?, 'kullanici')",
                (oneri_id, ders["id"]))
        db.execute("UPDATE AI_Oneri SET durum = ? WHERE id = ?", (giris.karar, oneri_id))
    return oneri_getir(oneri_id, db)


@router.get("/ogrenciler/{ogrenci_id}/oneriler")
def onerileri_listele(ogrenci_id: int, db: Baglanti) -> list[Oneri]:
    ogrenci_getir(ogrenci_id, db)  # öğrenci yoksa 404 verir
    satirlar = db.execute(
        "SELECT id FROM AI_Oneri WHERE ogrenci_id = ? ORDER BY olusturma_tarihi DESC, id DESC",
        (ogrenci_id,),
    ).fetchall()
    return [oneri_getir(satir["id"], db) for satir in satirlar]
