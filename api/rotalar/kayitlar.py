"""Ders kaydı uçları: öğrencinin tamamladığı, sürdürdüğü ve başarısız olduğu dersler."""

import sqlite3

from fastapi import APIRouter, HTTPException

from api.plan_modelleri import Kayit, KayitGiris
from api.rotalar.dersler import ders_getir
from api.rotalar.donemler import donem_getir
from api.rotalar.ogrenciler import ogrenci_getir
from api.veritabani import Baglanti

router = APIRouter(tags=["Ders kayıtları"])

BULUNAMADI = "Ders kaydı bulunamadı."
TEKRAR = "Öğrencinin bu dönemde bu derse ait bir kaydı zaten var."

# Her durumda girilebilecek sonuçlar (db/schema.sql ile aynı).
SONUCLAR = {
    "devam_ediyor": [None],
    "tamamlandi": ["AA", "BA", "BB", "CB", "CC", "DC", "DD"],
    "basarisiz": ["FD", "FF"],
}


def girisi_denetle(kayit: KayitGiris, db: sqlite3.Connection) -> None:
    """Durum ile sonuç uyumsuzsa 422, bağlı kayıtlardan biri yoksa 404 verir."""
    if kayit.durum not in SONUCLAR:
        raise HTTPException(422, "durum: devam_ediyor, tamamlandi veya basarisiz olmalıdır")
    if kayit.sonuc not in SONUCLAR[kayit.durum]:
        if kayit.durum == "devam_ediyor":
            raise HTTPException(422, "sonuc: devam eden derste boş olmalıdır")
        secenekler = ", ".join(SONUCLAR[kayit.durum])
        raise HTTPException(422, f"sonuc: {kayit.durum} için şunlardan biri olmalıdır: {secenekler}")
    ogrenci_getir(kayit.ogrenci_id, db)
    ders_getir(kayit.ders_id, db)
    donem_getir(kayit.donem_id, db)


def kaydi_hazirla(satir: sqlite3.Row, db: sqlite3.Connection) -> dict:
    """Tablo satırındaki ders ve dönem id'lerinin yerine bilgilerini koyar."""
    return {
        "id": satir["id"],
        "ogrenci_id": satir["ogrenci_id"],
        "ders": ders_getir(satir["ders_id"], db),
        "donem": donem_getir(satir["donem_id"], db),
        "durum": satir["durum"],
        "sonuc": satir["sonuc"],
    }


def kayit_getir(kayit_id: int, db: sqlite3.Connection) -> dict:
    satir = db.execute("SELECT * FROM DersKaydi WHERE id = ?", (kayit_id,)).fetchone()
    if satir is None:
        raise HTTPException(404, BULUNAMADI)
    return kaydi_hazirla(satir, db)


@router.get("/ogrenciler/{ogrenci_id}/kayitlar")
def kayitlari_listele(ogrenci_id: int, db: Baglanti) -> list[Kayit]:
    ogrenci_getir(ogrenci_id, db)  # öğrenci yoksa 404 verir
    satirlar = db.execute(
        """
        SELECT k.* FROM DersKaydi k
        JOIN Donem n ON n.id = k.donem_id
        JOIN Ders d ON d.id = k.ders_id
        WHERE k.ogrenci_id = ?
        ORDER BY n.yil, n.ad DESC, d.kod
        """,
        (ogrenci_id,),
    ).fetchall()
    return [kaydi_hazirla(satir, db) for satir in satirlar]


@router.post("/kayitlar", status_code=201)
def kayit_ekle(kayit: KayitGiris, db: Baglanti) -> Kayit:
    girisi_denetle(kayit, db)
    try:
        with db:
            sonuc = db.execute(
                "INSERT INTO DersKaydi (ogrenci_id, ders_id, donem_id, durum, sonuc) "
                "VALUES (?, ?, ?, ?, ?)",
                (kayit.ogrenci_id, kayit.ders_id, kayit.donem_id, kayit.durum, kayit.sonuc),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return kayit_getir(sonuc.lastrowid, db)


@router.put("/kayitlar/{kayit_id}")
def kayit_guncelle(kayit_id: int, kayit: KayitGiris, db: Baglanti) -> Kayit:
    eski = kayit_getir(kayit_id, db)  # kayıt yoksa 404 verir
    if kayit.ogrenci_id != eski["ogrenci_id"]:
        raise HTTPException(422, "Ders kaydının öğrencisi değiştirilemez.")
    girisi_denetle(kayit, db)
    try:
        with db:
            db.execute(
                "UPDATE DersKaydi SET ders_id = ?, donem_id = ?, durum = ?, sonuc = ? WHERE id = ?",
                (kayit.ders_id, kayit.donem_id, kayit.durum, kayit.sonuc, kayit_id),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return kayit_getir(kayit_id, db)


@router.delete("/kayitlar/{kayit_id}", status_code=204)
def kayit_sil(kayit_id: int, db: Baglanti) -> None:
    with db:
        sonuc = db.execute("DELETE FROM DersKaydi WHERE id = ?", (kayit_id,))
    if sonuc.rowcount == 0:
        raise HTTPException(404, BULUNAMADI)
