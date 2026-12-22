"""Ders uçları ve derslerin ön koşul uçları."""

import sqlite3

from fastapi import APIRouter, HTTPException

from api.modeller import Ders, DersGiris, OnkosulGiris
from api.veritabani import Baglanti

router = APIRouter(prefix="/dersler", tags=["Dersler"])

BULUNAMADI = "Ders bulunamadı."
TEKRAR = "Bu ders kodu zaten kullanılıyor."
KULLANIMDA = (
    "Bu ders bir ders kaydında, planda veya başka bir dersin ön koşulu olarak "
    "kullanıldığı için silinemez."
)


# ---------- Dersler ----------

@router.get("")
def dersleri_listele(db: Baglanti) -> list[Ders]:
    satirlar = db.execute("SELECT * FROM Ders ORDER BY kod").fetchall()
    return [dict(satir) for satir in satirlar]


@router.get("/{ders_id}")
def ders_getir(ders_id: int, db: Baglanti) -> Ders:
    satir = db.execute("SELECT * FROM Ders WHERE id = ?", (ders_id,)).fetchone()
    if satir is None:
        raise HTTPException(404, BULUNAMADI)
    return dict(satir)


@router.post("", status_code=201)
def ders_ekle(ders: DersGiris, db: Baglanti) -> Ders:
    try:
        with db:
            sonuc = db.execute(
                "INSERT INTO Ders (kod, ad, akts) VALUES (?, ?, ?)",
                (ders.kod, ders.ad, ders.akts),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return ders_getir(sonuc.lastrowid, db)


@router.put("/{ders_id}")
def ders_guncelle(ders_id: int, ders: DersGiris, db: Baglanti) -> Ders:
    try:
        with db:
            db.execute(
                "UPDATE Ders SET kod = ?, ad = ?, akts = ? WHERE id = ?",
                (ders.kod, ders.ad, ders.akts, ders_id),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, TEKRAR)
    return ders_getir(ders_id, db)  # kayıt yoksa 404 verir


@router.delete("/{ders_id}", status_code=204)
def ders_sil(ders_id: int, db: Baglanti) -> None:
    try:
        with db:
            sonuc = db.execute("DELETE FROM Ders WHERE id = ?", (ders_id,))
    except sqlite3.IntegrityError:
        raise HTTPException(409, KULLANIMDA)
    if sonuc.rowcount == 0:
        raise HTTPException(404, BULUNAMADI)


# ---------- Ön koşullar ----------

def dongu_olusur_mu(db: sqlite3.Connection, ders_id: int, onkosul_id: int) -> bool:
    """Yeni ön koşuldan geriye doğru gidince derse ulaşılıyorsa döngü oluşur.

    Örnek: B'nin ön koşulu A iken A'ya B eklenirse zincir B > A olur ve A'ya ulaşır.
    """
    satir = db.execute(
        """
        WITH RECURSIVE zincir(id) AS (
            SELECT ?
            UNION
            SELECT o.onkosul_ders_id
            FROM DersOnkosul o JOIN zincir z ON o.ders_id = z.id
        )
        SELECT 1 FROM zincir WHERE id = ?
        """,
        (onkosul_id, ders_id),
    ).fetchone()
    return satir is not None


@router.get("/{ders_id}/onkosullar")
def onkosullari_listele(ders_id: int, db: Baglanti) -> list[Ders]:
    ders_getir(ders_id, db)  # ders yoksa 404 verir
    satirlar = db.execute(
        """
        SELECT d.* FROM DersOnkosul o
        JOIN Ders d ON d.id = o.onkosul_ders_id
        WHERE o.ders_id = ? ORDER BY d.kod
        """,
        (ders_id,),
    ).fetchall()
    return [dict(satir) for satir in satirlar]


@router.post("/{ders_id}/onkosullar", status_code=201)
def onkosul_ekle(ders_id: int, giris: OnkosulGiris, db: Baglanti) -> Ders:
    """Ön koşulu ekler ve ön koşul olan dersi döndürür."""
    onkosul_id = giris.onkosul_ders_id
    try:
        with db:
            # Yazma kilidi baştan alınır. Böylece döngü denetimi ile ekleme arasında
            # başka bir istek araya girip döngü oluşturamaz.
            db.execute("BEGIN IMMEDIATE")
            ders_getir(ders_id, db)
            if ders_id == onkosul_id:
                raise HTTPException(422, "Bir ders kendisinin ön koşulu olamaz.")
            onkosul = db.execute("SELECT * FROM Ders WHERE id = ?", (onkosul_id,)).fetchone()
            if onkosul is None:
                raise HTTPException(404, "Ön koşul olarak seçilen ders bulunamadı.")
            if dongu_olusur_mu(db, ders_id, onkosul_id):
                raise HTTPException(409, "Bu ön koşul eklenemez: dersler arasında döngü oluşur.")
            db.execute(
                "INSERT INTO DersOnkosul (ders_id, onkosul_ders_id) VALUES (?, ?)",
                (ders_id, onkosul_id),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Bu ön koşul zaten ekli.")
    return dict(onkosul)


@router.delete("/{ders_id}/onkosullar/{onkosul_id}", status_code=204)
def onkosul_sil(ders_id: int, onkosul_id: int, db: Baglanti) -> None:
    """Yalnızca aradaki ilişkiyi siler, dersler silinmez."""
    with db:
        sonuc = db.execute(
            "DELETE FROM DersOnkosul WHERE ders_id = ? AND onkosul_ders_id = ?",
            (ders_id, onkosul_id),
        )
    if sonuc.rowcount == 0:
        raise HTTPException(404, "Bu derse ait böyle bir ön koşul bulunamadı.")
