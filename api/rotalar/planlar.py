"""Dönem planı uçları: kaydetme, okuma, güncelleme, silme ve kural denetimi.

Kurallar burada yazılmaz. Bu dosya gereken veriyi toplar ve api/kural_motoru.py'ye verir.
"""

import sqlite3

from fastapi import APIRouter, HTTPException

from api.kural_motoru import plani_denetle
from api.plan_modelleri import Denetim, DenetimGiris, Plan, PlanGiris
from api.rotalar.dersler import ders_getir, onkosullari_listele
from api.rotalar.donemler import donem_getir
from api.rotalar.ogrenciler import ogrenci_getir
from api.veritabani import Baglanti

router = APIRouter(tags=["Dönem planları"])

BULUNAMADI = "Dönem planı bulunamadı."


# ---------- Yardımcılar ----------

def denetim_yap(ogrenci_id: int, donem_id: int, ders_idler: list[int], db: sqlite3.Connection) -> dict:
    """Veriyi toplayıp kural motorunu çalıştırır. Öğrenci, dönem veya ders yoksa 404 verir."""
    ogrenci_getir(ogrenci_id, db)
    donem = donem_getir(donem_id, db)
    if len(ders_idler) != len(set(ders_idler)):
        raise HTTPException(422, "Bir ders plana yalnızca bir kez eklenebilir.")
    dersler = [ders_getir(ders_id, db) for ders_id in ders_idler]
    onkosullar = {ders_id: onkosullari_listele(ders_id, db) for ders_id in ders_idler}
    kayitlar = db.execute(
        """
        SELECT k.ders_id, k.durum, n.yil, n.ad
        FROM DersKaydi k JOIN Donem n ON n.id = k.donem_id
        WHERE k.ogrenci_id = ?
        """,
        (ogrenci_id,),
    ).fetchall()
    return plani_denetle(donem, dersler, onkosullar, kayitlar)


def kaydi_denetle(plan: PlanGiris, db: sqlite3.Connection) -> None:
    """İhlalli plan taslak olarak kaydedilebilir, ama onaylanamaz."""
    if plan.durum not in ("taslak", "onaylandi"):
        raise HTTPException(422, "durum: taslak veya onaylandi olmalıdır")
    denetim = denetim_yap(plan.ogrenci_id, plan.donem_id, plan.ders_idler, db)
    if plan.durum == "onaylandi" and not denetim["gecerli"]:
        mesajlar = " ".join(ihlal["mesaj"] for ihlal in denetim["ihlaller"])
        raise HTTPException(409, f"Kural ihlali olan plan onaylanamaz. {mesajlar}")


def dersleri_yaz(plan_id: int, ders_idler: list[int], db: sqlite3.Connection) -> None:
    db.executemany(
        "INSERT INTO DonemPlaniDetay (plan_id, ders_id) VALUES (?, ?)",
        [(plan_id, ders_id) for ders_id in ders_idler],
    )


# ---------- Uçlar ----------

@router.get("/planlar/{plan_id}")
def plan_getir(plan_id: int, db: Baglanti) -> Plan:
    plan = db.execute("SELECT * FROM DonemPlani WHERE id = ?", (plan_id,)).fetchone()
    if plan is None:
        raise HTTPException(404, BULUNAMADI)
    dersler = db.execute(
        """
        SELECT d.* FROM DonemPlaniDetay p JOIN Ders d ON d.id = p.ders_id
        WHERE p.plan_id = ? ORDER BY d.kod
        """,
        (plan_id,),
    ).fetchall()
    return {
        "id": plan["id"],
        "ogrenci_id": plan["ogrenci_id"],
        "donem": donem_getir(plan["donem_id"], db),
        "durum": plan["durum"],
        "dersler": [dict(ders) for ders in dersler],
        "denetim": denetim_yap(
            plan["ogrenci_id"], plan["donem_id"], [ders["id"] for ders in dersler], db),
    }


@router.get("/ogrenciler/{ogrenci_id}/planlar")
def planlari_listele(ogrenci_id: int, db: Baglanti) -> list[Plan]:
    ogrenci_getir(ogrenci_id, db)  # öğrenci yoksa 404 verir
    satirlar = db.execute(
        """
        SELECT p.id FROM DonemPlani p JOIN Donem n ON n.id = p.donem_id
        WHERE p.ogrenci_id = ? ORDER BY n.yil, n.ad DESC, p.id
        """,
        (ogrenci_id,),
    ).fetchall()
    return [plan_getir(satir["id"], db) for satir in satirlar]


@router.post("/planlar", status_code=201)
def plan_ekle(plan: PlanGiris, db: Baglanti) -> Plan:
    with db:  # plan ve dersleri birlikte kaydedilir, hata olursa ikisi de geri alınır
        # Yazma kilidi baştan alınır, böylece denetim ile kayıt arasında veri değişemez.
        db.execute("BEGIN IMMEDIATE")
        kaydi_denetle(plan, db)
        sonuc = db.execute(
            "INSERT INTO DonemPlani (ogrenci_id, donem_id, durum) VALUES (?, ?, ?)",
            (plan.ogrenci_id, plan.donem_id, plan.durum),
        )
        plan_id = sonuc.lastrowid
        dersleri_yaz(plan_id, plan.ders_idler, db)
    return plan_getir(plan_id, db)


@router.put("/planlar/{plan_id}")
def plan_guncelle(plan_id: int, plan: PlanGiris, db: Baglanti) -> Plan:
    """Dönemi, durumu ve ders listesinin tamamını değiştirir."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        eski = plan_getir(plan_id, db)  # plan yoksa 404 verir
        if plan.ogrenci_id != eski["ogrenci_id"]:
            raise HTTPException(422, "Planın öğrencisi değiştirilemez.")
        kaydi_denetle(plan, db)
        db.execute(
            "UPDATE DonemPlani SET donem_id = ?, durum = ? WHERE id = ?",
            (plan.donem_id, plan.durum, plan_id),
        )
        db.execute("DELETE FROM DonemPlaniDetay WHERE plan_id = ?", (plan_id,))
        dersleri_yaz(plan_id, plan.ders_idler, db)
    return plan_getir(plan_id, db)


@router.delete("/planlar/{plan_id}", status_code=204)
def plan_sil(plan_id: int, db: Baglanti) -> None:
    # Şema gereği planın ders satırları da silinir, AI öneri geçmişi kalır.
    with db:
        sonuc = db.execute("DELETE FROM DonemPlani WHERE id = ?", (plan_id,))
    if sonuc.rowcount == 0:
        raise HTTPException(404, BULUNAMADI)


@router.get("/planlar/{plan_id}/denetim")
def kayitli_plani_denetle(plan_id: int, db: Baglanti) -> Denetim:
    return plan_getir(plan_id, db)["denetim"]


@router.post("/planlar/denetle")
def kaydetmeden_denetle(giris: DenetimGiris, db: Baglanti) -> Denetim:
    return denetim_yap(giris.ogrenci_id, giris.donem_id, giris.ders_idler, db)
