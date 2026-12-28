"""Kural motoru testleri. API ve veri tabanı kullanılmaz, girdiler elle verilir."""

import pytest

from api.kural_motoru import donem_sirasi, plani_denetle

A = {"id": 1, "kod": "A", "akts": 6}
B = {"id": 2, "kod": "B", "akts": 6}
C = {"id": 3, "kod": "C", "akts": 5}

PLAN_DONEMI = {"yil": 2026, "ad": "Bahar", "maks_akts": 30}


def kayit(ders, durum, yil=2025, ad="Güz"):
    return {"ders_id": ders["id"], "durum": durum, "yil": yil, "ad": ad}


def kurallar(bulgular):
    return [bulgu["kural"] for bulgu in bulgular]


def test_donem_sirasi_yil_sonra_guz_bahar():
    donemler = [{"yil": 2026, "ad": "Bahar"}, {"yil": 2025, "ad": "Bahar"},
                {"yil": 2026, "ad": "Güz"}, {"yil": 2025, "ad": "Güz"}]
    sirali = sorted(donemler, key=donem_sirasi)
    assert [(d["yil"], d["ad"]) for d in sirali] == [
        (2025, "Güz"), (2025, "Bahar"), (2026, "Güz"), (2026, "Bahar")]


def test_bos_plan_gecerlidir():
    assert plani_denetle(PLAN_DONEMI, [], {}, []) == {
        "gecerli": True, "toplam_akts": 0, "maks_akts": 30, "ihlaller": [], "uyarilar": []}


# ---------- AKTS sınırı ----------

@pytest.mark.parametrize("sinir, gecerli", [(13, True), (12, True), (11, False)])
def test_akts_siniri(sinir, gecerli):
    sonuc = plani_denetle({**PLAN_DONEMI, "maks_akts": sinir}, [A, B], {}, [])  # 12 AKTS
    assert sonuc["gecerli"] is gecerli
    assert sonuc["toplam_akts"] == 12
    assert sonuc["maks_akts"] == sinir
    assert kurallar(sonuc["ihlaller"]) == ([] if gecerli else ["AKTS_ASIMI"])


# ---------- Ön koşul: B dersi A dersini gerektirir ----------

@pytest.mark.parametrize("kayitlar, gecerli", [
    ([kayit(A, "tamamlandi")], True),
    ([kayit(A, "tamamlandi", 2026, "Güz")], True),      # aynı yılın Güz'ü Bahar'dan öncedir
    ([kayit(A, "tamamlandi", 2026, "Bahar")], False),   # plan dönemiyle aynı dönem
    ([kayit(A, "tamamlandi", 2027, "Güz")], False),     # plan döneminden sonra
    ([kayit(A, "devam_ediyor")], False),
    ([kayit(A, "basarisiz")], False),
    ([kayit(A, "basarisiz"), kayit(A, "tamamlandi", 2025, "Bahar")], True),
    ([], False),
])
def test_onkosul_durumlari(kayitlar, gecerli):
    sonuc = plani_denetle(PLAN_DONEMI, [B], {2: [A]}, kayitlar)
    assert sonuc["gecerli"] is gecerli
    assert kurallar(sonuc["ihlaller"]) == ([] if gecerli else ["ONKOSUL_EKSIK"])


def test_ayni_plandaki_ders_onkosulu_karsilamaz():
    sonuc = plani_denetle(PLAN_DONEMI, [A, B], {2: [A]}, [])
    assert sonuc["ihlaller"] == [{
        "kural": "ONKOSUL_EKSIK",
        "ders": "B",
        "mesaj": "B için A ön koşulu eksik: aynı planda yer alıyor, "
                 "daha önceki bir dönemde tamamlanmalı.",
    }]


def test_birden_cok_onkosulun_hepsi_gerekir():
    onkosullar = {3: [A, B]}
    ikisi_de_eksik = plani_denetle(PLAN_DONEMI, [C], onkosullar, [])
    assert kurallar(ikisi_de_eksik["ihlaller"]) == ["ONKOSUL_EKSIK", "ONKOSUL_EKSIK"]

    biri_eksik = plani_denetle(PLAN_DONEMI, [C], onkosullar, [kayit(A, "tamamlandi")])
    assert len(biri_eksik["ihlaller"]) == 1
    assert "B ön koşulu eksik" in biri_eksik["ihlaller"][0]["mesaj"]

    tamam = plani_denetle(
        PLAN_DONEMI, [C], onkosullar, [kayit(A, "tamamlandi"), kayit(B, "tamamlandi")])
    assert tamam["gecerli"]


# ---------- Tamamlanmış ve devam eden ders ----------

def test_tamamlanmis_ders_ihlaldir():
    sonuc = plani_denetle(PLAN_DONEMI, [A], {}, [kayit(A, "tamamlandi")])
    assert not sonuc["gecerli"]
    assert kurallar(sonuc["ihlaller"]) == ["DERS_TAMAMLANMIS"]


def test_basarisiz_ders_yeniden_planlanabilir():
    assert plani_denetle(PLAN_DONEMI, [A], {}, [kayit(A, "basarisiz")])["gecerli"]


def test_devam_eden_ders_yalnizca_uyaridir():
    sonuc = plani_denetle(PLAN_DONEMI, [A], {}, [kayit(A, "devam_ediyor")])
    assert sonuc["gecerli"]
    assert sonuc["ihlaller"] == []
    assert kurallar(sonuc["uyarilar"]) == ["DERS_DEVAM_EDIYOR"]


# ---------- Deterministiklik ----------

def test_ders_sirasi_sonucu_degistirmez():
    onkosullar = {2: [A], 3: [B, A]}
    bir = plani_denetle(PLAN_DONEMI, [A, B, C], onkosullar, [])
    iki = plani_denetle(PLAN_DONEMI, [C, B, A], {3: [A, B], 2: [A]}, [])
    assert bir == iki
