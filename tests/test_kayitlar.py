"""Ders kaydı uçlarının testleri."""

import pytest

# ogrenci_d'nin (4) hiç kaydı yoktur, SEC101 (17) dersini 2026 Güz'de (5) alır.
YENI = {"ogrenci_id": 4, "ders_id": 17, "donem_id": 5, "durum": "devam_ediyor", "sonuc": None}


def test_kayitlar_donem_sirasiyla_listelenir(istemci):
    kayitlar = istemci.get("/ogrenciler/3/kayitlar").json()
    assert len(kayitlar) == 10
    assert kayitlar[0] == {
        "id": 10,
        "ogrenci_id": 3,
        "ders": {"id": 1, "kod": "BIL101", "ad": "Programlamaya Giriş", "akts": 6},
        "donem": {"id": 1, "yil": 2024, "ad": "Güz", "maks_akts": 30},
        "durum": "tamamlandi",
        "sonuc": "BB",
    }
    donemler = [kayit["donem"]["id"] for kayit in kayitlar]
    assert donemler == sorted(donemler)  # örnek veride id sırası zaman sırasıyla aynıdır

    # Başarısız olunan ve sonra geçilen ders iki ayrı kayıttır.
    bil102 = [kayit["durum"] for kayit in kayitlar if kayit["ders"]["kod"] == "BIL102"]
    assert bil102 == ["basarisiz", "tamamlandi"]


def test_ekle_guncelle_sil(istemci):
    yanit = istemci.post("/kayitlar", json=YENI)
    assert yanit.status_code == 201
    kayit = yanit.json()
    assert (kayit["ders"]["kod"], kayit["durum"], kayit["sonuc"]) == ("SEC101", "devam_ediyor", None)
    assert istemci.get("/ogrenciler/4/kayitlar").json() == [kayit]

    yol = f"/kayitlar/{kayit['id']}"
    yanit = istemci.put(yol, json={**YENI, "durum": "tamamlandi", "sonuc": "AA"})
    assert yanit.status_code == 200
    guncel = istemci.get("/ogrenciler/4/kayitlar").json()[0]
    assert (guncel["durum"], guncel["sonuc"]) == ("tamamlandi", "AA")

    assert istemci.delete(yol).status_code == 204
    assert istemci.get("/ogrenciler/4/kayitlar").json() == []


@pytest.mark.parametrize("degisen, mesaj", [
    ({"ogrenci_id": 9999}, "Öğrenci bulunamadı."),
    ({"ders_id": 9999}, "Ders bulunamadı."),
    ({"donem_id": 9999}, "Dönem bulunamadı."),
])
def test_olmayan_bilgiyle_kayit_404(istemci, degisen, mesaj):
    yanit = istemci.post("/kayitlar", json={**YENI, **degisen})
    assert yanit.status_code == 404
    assert yanit.json()["detail"] == mesaj


def test_olmayan_kayit_404(istemci):
    assert istemci.get("/ogrenciler/9999/kayitlar").status_code == 404
    assert istemci.put("/kayitlar/9999", json=YENI).status_code == 404
    assert istemci.delete("/kayitlar/9999").status_code == 404


def test_tekrar_eden_kayit_409(istemci):
    istemci.post("/kayitlar", json=YENI)
    yanit = istemci.post("/kayitlar", json=YENI)
    assert yanit.status_code == 409
    assert "UNIQUE" not in yanit.text

    # Güncelleme de tekrar oluşturamaz.
    diger = istemci.post("/kayitlar", json={**YENI, "donem_id": 6}).json()
    assert istemci.put(f"/kayitlar/{diger['id']}", json=YENI).status_code == 409


@pytest.mark.parametrize("durum, sonuc, alan", [
    ("devam_ediyor", "AA", "sonuc"),
    ("tamamlandi", None, "sonuc"),
    ("tamamlandi", "FF", "sonuc"),
    ("basarisiz", "AA", "sonuc"),
    ("basarisiz", None, "sonuc"),
    ("tamamlandi", "ZZ", "sonuc"),
    ("bitti", None, "durum"),
])
def test_durum_ve_sonuc_uyumsuzlugu_422(istemci, durum, sonuc, alan):
    yanit = istemci.post("/kayitlar", json={**YENI, "durum": durum, "sonuc": sonuc})
    assert yanit.status_code == 422
    assert yanit.json()["detail"].startswith(f"{alan}: ")
    assert "Güz" not in yanit.text  # dönem adı mesajı karışmamalı


def test_kaydin_ogrencisi_degistirilemez(istemci):
    kayit = istemci.post("/kayitlar", json=YENI).json()
    yanit = istemci.put(f"/kayitlar/{kayit['id']}", json={**YENI, "ogrenci_id": 1})
    assert yanit.status_code == 422
    assert istemci.get("/ogrenciler/4/kayitlar").json() == [kayit]
