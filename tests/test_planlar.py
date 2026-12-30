"""Dönem planı uçlarının ve kural denetiminin veri tabanıyla birlikte testleri."""

import pytest

# ogrenci_a (1) için 2026 Bahar (6): BIL203 (9) ve SEC101 (17), toplam 9 AKTS, geçerli.
GECERLI = {"ogrenci_id": 1, "donem_id": 6, "ders_idler": [9, 17]}
# ogrenci_b (2) BIL102'yi tamamlamadığı için BIL201 (7) alamaz.
IHLALLI = {"ogrenci_id": 2, "donem_id": 6, "ders_idler": [7]}


def kodlar(plan):
    return [ders["kod"] for ders in plan["dersler"]]


# ---------- Örnek verideki planlar ----------

def test_ornek_plan_1_gecerli(istemci):
    assert istemci.get("/planlar/1/denetim").json() == {
        "gecerli": True, "toplam_akts": 14, "maks_akts": 30, "ihlaller": [], "uyarilar": []}


def test_ornek_plan_2_onkosul_eksik(istemci):
    denetim = istemci.get("/planlar/2/denetim").json()
    assert not denetim["gecerli"]
    assert denetim["ihlaller"] == [{
        "kural": "ONKOSUL_EKSIK",
        "ders": "BIL201",
        "mesaj": "BIL201 için BIL102 ön koşulu eksik: henüz alınmamış.",
    }]


def test_ornek_plan_3_akts_asimi(istemci):
    denetim = istemci.get("/planlar/3/denetim").json()
    assert (denetim["toplam_akts"], denetim["maks_akts"]) == (31, 30)
    assert [ihlal["kural"] for ihlal in denetim["ihlaller"]] == ["AKTS_ASIMI"]


# ---------- Kaydet, oku, güncelle, sil ----------

def test_kaydet_oku_guncelle_sil(istemci, say):
    yanit = istemci.post("/planlar", json=GECERLI)
    assert yanit.status_code == 201
    plan = yanit.json()
    assert plan["durum"] == "taslak"
    assert plan["donem"]["id"] == 6
    assert kodlar(plan) == ["BIL203", "SEC101"]
    assert plan["denetim"]["toplam_akts"] == 9

    yol = f"/planlar/{plan['id']}"
    assert istemci.get(yol).json() == plan
    assert plan in istemci.get("/ogrenciler/1/planlar").json()

    # PUT ders listesinin tamamını değiştirir.
    yanit = istemci.put(yol, json={**GECERLI, "donem_id": 5, "ders_idler": [10], "durum": "onaylandi"})
    assert yanit.status_code == 200
    guncel = istemci.get(yol).json()
    assert (kodlar(guncel), guncel["donem"]["id"], guncel["durum"]) == (["BIL204"], 5, "onaylandi")

    detay_sayisi = say("DonemPlaniDetay")
    assert istemci.delete(yol).status_code == 204
    assert istemci.get(yol).status_code == 404
    assert say("DonemPlaniDetay") == detay_sayisi - 1


def test_plan_silinince_ai_onerisi_kalir(istemci, say):
    onceki = say("AI_Oneri")
    assert istemci.delete("/planlar/1").status_code == 204
    assert say("AI_Oneri") == onceki


def test_kaydetmeden_denetle(istemci, say):
    onceki = say("DonemPlani")
    denetim = istemci.post("/planlar/denetle", json=IHLALLI).json()
    assert not denetim["gecerli"]
    assert say("DonemPlani") == onceki


def test_ders_kaydi_degisince_denetim_de_degisir(istemci):
    istemci.post("/kayitlar", json={
        "ogrenci_id": 2, "ders_id": 2, "donem_id": 5, "durum": "tamamlandi", "sonuc": "BB"})
    assert istemci.get("/planlar/2/denetim").json()["gecerli"]


# ---------- Kural ihlali olan plan ----------

def test_ihlalli_plan_taslak_kaydedilir_ama_onaylanamaz(istemci, say):
    yanit = istemci.post("/planlar", json=IHLALLI)
    assert yanit.status_code == 201
    assert yanit.json()["denetim"]["ihlaller"][0]["kural"] == "ONKOSUL_EKSIK"

    onceki = say("DonemPlani")
    yanit = istemci.post("/planlar", json={**IHLALLI, "durum": "onaylandi"})
    assert yanit.status_code == 409
    assert "BIL102" in yanit.json()["detail"]
    assert say("DonemPlani") == onceki


def test_onaylama_reddedilince_eski_plan_kalir(istemci):
    eski = istemci.get("/planlar/1").json()
    # BIL301 (12) için ogrenci_a'nın ön koşulları henüz tamamlanmadı.
    yanit = istemci.put("/planlar/1", json={
        "ogrenci_id": 1, "donem_id": 6, "ders_idler": [12], "durum": "onaylandi"})
    assert yanit.status_code == 409
    assert istemci.get("/planlar/1").json() == eski


# ---------- Hatalı istekler ----------

@pytest.mark.parametrize("degisen, kod", [
    ({"ogrenci_id": 9999}, 404),
    ({"donem_id": 9999}, 404),
    ({"ders_idler": [9, 9999]}, 404),
    ({"ders_idler": [9, 9]}, 422),
    ({"durum": "bitti"}, 422),
])
def test_hatali_istekte_yarim_kayit_kalmaz(istemci, say, degisen, kod):
    planlar, detaylar = say("DonemPlani"), say("DonemPlaniDetay")
    yanit = istemci.post("/planlar", json={**GECERLI, **degisen})
    assert yanit.status_code == kod
    assert "Güz" not in yanit.text  # dönem adı mesajı karışmamalı
    assert (say("DonemPlani"), say("DonemPlaniDetay")) == (planlar, detaylar)

    # Güncelleme de reddedilmeli ve planın eski hâli korunmalı.
    eski = istemci.get("/planlar/1").json()
    assert istemci.put("/planlar/1", json={**GECERLI, **degisen}).status_code in (kod, 422)
    assert istemci.get("/planlar/1").json() == eski


def test_dersler_yazilirken_hata_olursa_plan_da_geri_alinir(istemci, say, monkeypatch):
    """Plan satırı yazıldıktan sonra çıkan hata, plan satırını da geri almalıdır."""
    from api.rotalar import planlar

    def bozuk_yazma(plan_id, ders_idler, db):
        db.execute("INSERT INTO DonemPlaniDetay (plan_id, ders_id) VALUES (?, 9999)", (plan_id,))

    onceki = say("DonemPlani")
    monkeypatch.setattr(planlar, "dersleri_yaz", bozuk_yazma)
    assert istemci.post("/planlar", json=GECERLI).status_code == 500
    assert say("DonemPlani") == onceki


def test_planin_ogrencisi_degistirilemez(istemci):
    yanit = istemci.put("/planlar/1", json={**GECERLI, "ogrenci_id": 2})
    assert yanit.status_code == 422
    assert istemci.get("/planlar/1").json()["ogrenci_id"] == 1


def test_olmayan_plan_404(istemci):
    assert istemci.get("/planlar/9999").status_code == 404
    assert istemci.put("/planlar/9999", json=GECERLI).status_code == 404
    assert istemci.delete("/planlar/9999").status_code == 404
    assert istemci.get("/planlar/9999/denetim").status_code == 404
    assert istemci.get("/ogrenciler/9999/planlar").status_code == 404


def test_liste_icindeki_hata_alan_adini_soyler(istemci):
    yanit = istemci.post("/planlar/denetle", json={"ogrenci_id": 1, "donem_id": 6, "ders_idler": ["x"]})
    assert yanit.status_code == 422
    assert yanit.json()["detail"] == "ders_idler: tam sayı olmalıdır"


def test_donem_yili_sinirlidir(istemci):
    for yil in (-5, 1999, 2101):
        yanit = istemci.post("/donemler", json={"yil": yil, "ad": "Güz", "maks_akts": 30})
        assert yanit.status_code == 422
        assert "yil:" in yanit.json()["detail"]


def test_onayli_plan_sonradan_ihlalli_olunca_denetim_gosterir(istemci):
    istemci.put("/donemler/6", json={"yil": 2026, "ad": "Bahar", "maks_akts": 10})
    plan = istemci.get("/planlar/1").json()
    assert plan["durum"] == "onaylandi"
    assert [ihlal["kural"] for ihlal in plan["denetim"]["ihlaller"]] == ["AKTS_ASIMI"]
