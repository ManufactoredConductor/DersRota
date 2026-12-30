"""Danışman görünümünün (FR-10) okuduğu veriler ve salt okunur olması."""

import re
from pathlib import Path

ARAYUZ = Path(__file__).resolve().parent.parent / "arayuz"


def test_danisman_gecmisi_plani_ve_ihlali_gorur(istemci):
    kayitlar = istemci.get("/ogrenciler/3/kayitlar").json()
    planlar = istemci.get("/ogrenciler/3/planlar").json()

    assert {"BIL201", "BIL203"} <= {k["ders"]["kod"] for k in kayitlar if k["durum"] == "tamamlandi"}
    assert [plan["id"] for plan in planlar] == [3]
    assert planlar[0]["denetim"]["toplam_akts"] == 31
    assert [i["kural"] for i in planlar[0]["denetim"]["ihlaller"]] == ["AKTS_ASIMI"]


def test_danisman_ogrencinin_kararini_gorur(istemci):
    istemci.put("/oneriler/3/karar", json={"karar": "ret", "donem_id": 6, "ders_idler": []})
    oneriler = istemci.get("/ogrenciler/3/oneriler").json()
    assert [(oneri["id"], oneri["karar"]) for oneri in oneriler] == [(3, "ret")]


def test_danisman_ekrani_yalnizca_okur():
    betik = (ARAYUZ / "danisman.js").read_text(encoding="utf-8")
    sayfa = (ARAYUZ / "danisman.html").read_text(encoding="utf-8")

    assert not re.search(r"POST|PUT|DELETE|fetch\(", betik)
    assert "<form" not in sayfa
    # Tek düğme, bağlantı hatasında çıkan "Yeniden dene" düğmesidir.
    assert re.findall(r'<button[^>]*id="([^"]+)"', sayfa) == ["yeniden-dene"]
