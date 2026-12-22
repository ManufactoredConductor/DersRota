"""Dönem uçları: listeleme, okuma, ekleme, güncelleme ve silme."""

import sqlite3

from fastapi import APIRouter, HTTPException

from api.modeller import Donem, DonemGiris
from api.veritabani import Baglanti

router = APIRouter(prefix="/donemler", tags=["Dönemler"])

BULUNAMADI = "Dönem bulunamadı."
TEKRAR = "Bu yıl ve dönem adı zaten kayıtlı."
KULLANIMDA = "Bu dönem bir ders kaydında veya planda kullanıldığı için silinemez."


@router.get("")
def donemleri_listele(db: Baglanti) -> list[Donem]:
    # "ad DESC" aynı yıl içinde Güz'ü Bahar'dan önce getirir.
    satirlar = db.execute("SELECT * FROM Donem ORDER BY yil, ad DESC").fetchall()
    return [dict(satir) for satir in satirlar]


@router.get("/{donem_id}")
def donem_getir(donem_id: int, db: Baglanti) -> Donem:
    satir = db.execute("SELECT * FROM Donem WHERE id = ?", (donem_id,)).fetchone()
    if satir is None:
        raise HTTPException(404, BULUNAMADI)
    return dict(satir)


@router.post("", status_code=201)
def donem_ekle(donem: DonemGiris, db: Baglanti) -> Donem:
    try:
        with db:
            sonuc = db.execute(
                "INSERT INTO Donem (yil, ad, maks_akts) VALUES (?, ?, ?)",
                (donem.yil, donem.ad, donem.maks_akts),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return donem_getir(sonuc.lastrowid, db)


@router.put("/{donem_id}")
def donem_guncelle(donem_id: int, donem: DonemGiris, db: Baglanti) -> Donem:
    try:
        with db:
            db.execute(
                "UPDATE Donem SET yil = ?, ad = ?, maks_akts = ? WHERE id = ?",
                (donem.yil, donem.ad, donem.maks_akts, donem_id),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return donem_getir(donem_id, db)  # kayıt yoksa 404 verir


@router.delete("/{donem_id}", status_code=204)
def donem_sil(donem_id: int, db: Baglanti) -> None:
    try:
        with db:
            sonuc = db.execute("DELETE FROM Donem WHERE id = ?", (donem_id,))
    except sqlite3.IntegrityError:
        raise HTTPException(409, KULLANIMDA)
    if sonuc.rowcount == 0:
        raise HTTPException(404, BULUNAMADI)
