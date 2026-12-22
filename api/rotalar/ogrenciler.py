"""Öğrenci uçları: listeleme, okuma, ekleme, güncelleme ve silme."""

import sqlite3

from fastapi import APIRouter, HTTPException

from api.modeller import Ogrenci, OgrenciGiris
from api.veritabani import Baglanti

router = APIRouter(prefix="/ogrenciler", tags=["Öğrenciler"])

BULUNAMADI = "Öğrenci bulunamadı."
TEKRAR = "Bu takma ad zaten kullanılıyor."


@router.get("")
def ogrencileri_listele(db: Baglanti) -> list[Ogrenci]:
    satirlar = db.execute("SELECT * FROM Ogrenci ORDER BY id").fetchall()
    return [dict(satir) for satir in satirlar]


@router.get("/{ogrenci_id}")
def ogrenci_getir(ogrenci_id: int, db: Baglanti) -> Ogrenci:
    satir = db.execute("SELECT * FROM Ogrenci WHERE id = ?", (ogrenci_id,)).fetchone()
    if satir is None:
        raise HTTPException(404, BULUNAMADI)
    return dict(satir)


@router.post("", status_code=201)
def ogrenci_ekle(ogrenci: OgrenciGiris, db: Baglanti) -> Ogrenci:
    try:
        with db:  # başarılıysa kaydeder (commit), hata olursa geri alır (rollback)
            sonuc = db.execute(
                "INSERT INTO Ogrenci (takma_ad, hedef, seviye) VALUES (?, ?, ?)",
                (ogrenci.takma_ad, ogrenci.hedef, ogrenci.seviye),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return ogrenci_getir(sonuc.lastrowid, db)


@router.put("/{ogrenci_id}")
def ogrenci_guncelle(ogrenci_id: int, ogrenci: OgrenciGiris, db: Baglanti) -> Ogrenci:
    try:
        with db:
            db.execute(
                "UPDATE Ogrenci SET takma_ad = ?, hedef = ?, seviye = ? WHERE id = ?",
                (ogrenci.takma_ad, ogrenci.hedef, ogrenci.seviye, ogrenci_id),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return ogrenci_getir(ogrenci_id, db)  # kayıt yoksa 404 verir


@router.delete("/{ogrenci_id}", status_code=204)
def ogrenci_sil(ogrenci_id: int, db: Baglanti) -> None:
    # Şema gereği öğrencinin ders kayıtları, planları ve önerileri de silinir.
    with db:
        sonuc = db.execute("DELETE FROM Ogrenci WHERE id = ?", (ogrenci_id,))
    if sonuc.rowcount == 0:
        raise HTTPException(404, BULUNAMADI)
