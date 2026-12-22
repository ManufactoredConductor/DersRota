"""API testleri. Çalıştırma (proje kök klasöründe): python -m pytest

Her test, şema ve örnek veriyle kurulan kendi geçici veri tabanını kullanır.
Gerçek db/db.sqlite3 dosyasına dokunulmaz.
"""

import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import veritabani
from api.main import app

DB_KLASORU = Path(__file__).resolve().parent.parent / "db"

# Üç kaynağın ortak davranışı aynı testlerle denenir: (yol, yeni kayıt, güncel hâli)
KAYNAKLAR = [
    ("/ogrenciler",
     {"takma_ad": "test_ogrenci", "hedef": "Test hedefi", "seviye": 1},
     {"takma_ad": "test_ogrenci", "hedef": None, "seviye": 2}),
    ("/dersler",
     {"kod": "TST101", "ad": "Test Dersi", "akts": 4},
     {"kod": "TST102", "ad": "Güncel Ders", "akts": 5}),
    ("/donemler",
     {"yil": 2030, "ad": "Güz", "maks_akts": 30},
     {"yil": 2030, "ad": "Bahar", "maks_akts": 35}),
]


@pytest.fixture
def istemci(tmp_path, monkeypatch):
    """Geçici veri tabanını kurar ve API'yi ona yönlendirir."""
    gecici_db = tmp_path / "test.sqlite3"
    baglanti = sqlite3.connect(gecici_db)
    for dosya in ("schema.sql", "seed.sql"):
        baglanti.executescript((DB_KLASORU / dosya).read_text(encoding="utf-8"))
    baglanti.close()

    monkeypatch.setattr(veritabani, "DB_YOLU", gecici_db)
    return TestClient(app)


def ders_ekle(istemci, kod):
    yanit = istemci.post("/dersler", json={"kod": kod, "ad": f"{kod} dersi", "akts": 5})
    return yanit.json()["id"]


def onkosul_ekle(istemci, ders_id, onkosul_id):
    return istemci.post(f"/dersler/{ders_id}/onkosullar", json={"onkosul_ders_id": onkosul_id})


# ---------- Genel ----------

def test_saglik(istemci):
    yanit = istemci.get("/saglik")
    assert yanit.status_code == 200
    assert yanit.json() == {"durum": "ok"}


def test_veritabani_yoksa_ne_yapilacagi_soylenir(istemci, tmp_path, monkeypatch):
    olmayan = tmp_path / "yok.sqlite3"
    monkeypatch.setattr(veritabani, "DB_YOLU", olmayan)
    yanit = istemci.get("/dersler")
    assert yanit.status_code == 503
    assert "python db/init_db.py" in yanit.json()["detail"]
    assert not olmayan.exists()  # boş bir dosya oluşturulmamalı


def test_sql_hatasi_kullaniciya_gosterilmez(istemci, tmp_path, monkeypatch):
    bos_db = tmp_path / "bos.sqlite3"
    bos_db.touch()  # içinde tablo olmayan dosya
    monkeypatch.setattr(veritabani, "DB_YOLU", bos_db)
    yanit = istemci.get("/dersler")
    assert yanit.status_code == 500
    assert "no such table" not in yanit.text


@pytest.mark.parametrize("adres, izinli", [
    ("http://localhost:5500", True),
    ("http://127.0.0.1:5500", True),
    ("http://baska-site.example", False),
])
def test_cors(istemci, adres, izinli):
    yanit = istemci.get("/saglik", headers={"Origin": adres})
    assert (yanit.headers.get("access-control-allow-origin") == adres) is izinli


# ---------- Üç kaynağın ortak davranışı ----------

@pytest.mark.parametrize("yol, yeni, guncel", KAYNAKLAR)
def test_ekle_oku_guncelle_sil(istemci, yol, yeni, guncel):
    yanit = istemci.post(yol, json=yeni)
    assert yanit.status_code == 201
    kayit_id = yanit.json()["id"]
    assert yanit.json() == {"id": kayit_id, **yeni}

    kayit_yolu = f"{yol}/{kayit_id}"
    assert istemci.get(kayit_yolu).json() == {"id": kayit_id, **yeni}
    assert {"id": kayit_id, **yeni} in istemci.get(yol).json()

    yanit = istemci.put(kayit_yolu, json=guncel)
    assert yanit.status_code == 200
    assert istemci.get(kayit_yolu).json() == {"id": kayit_id, **guncel}

    yanit = istemci.delete(kayit_yolu)
    assert yanit.status_code == 204
    assert istemci.get(kayit_yolu).status_code == 404


@pytest.mark.parametrize("yol, yeni, guncel", KAYNAKLAR)
def test_olmayan_kayit_404(istemci, yol, yeni, guncel):
    assert istemci.get(f"{yol}/9999").status_code == 404
    assert istemci.put(f"{yol}/9999", json=yeni).status_code == 404
    assert istemci.delete(f"{yol}/9999").status_code == 404


@pytest.mark.parametrize("yol, yeni, guncel", KAYNAKLAR)
def test_tekrar_eden_kayit_409(istemci, yol, yeni, guncel):
    istemci.post(yol, json=yeni)
    yanit = istemci.post(yol, json=yeni)
    assert yanit.status_code == 409
    assert "UNIQUE" not in yanit.text  # ham SQL hatası görünmemeli

    # 1 numaralı kaydı, yeni eklenen kayıtla aynı yapmaya çalış
    assert istemci.put(f"{yol}/1", json=yeni).status_code == 409


# ---------- Silme kuralları ----------

@pytest.mark.parametrize("yol", ["/dersler/1", "/donemler/5"])
def test_kullanilan_kayit_silinemez(istemci, yol):
    assert istemci.delete(yol).status_code == 409
    assert istemci.get(yol).status_code == 200


def test_ogrenci_silinince_bagli_kayitlari_da_silinir(istemci):
    assert istemci.delete("/ogrenciler/1").status_code == 204
    baglanti = sqlite3.connect(veritabani.DB_YOLU)
    adet = baglanti.execute("SELECT COUNT(*) FROM DersKaydi WHERE ogrenci_id = 1").fetchone()[0]
    baglanti.close()
    assert adet == 0


# ---------- Geçersiz giriş ----------

@pytest.mark.parametrize("yol, veri, beklenen", [
    ("/ogrenciler", {"takma_ad": "x", "seviye": 5}, "seviye: en fazla 4 olabilir"),
    ("/ogrenciler", {"takma_ad": "x", "seviye": 0}, "seviye: en az 1 olmalıdır"),
    ("/ogrenciler", {"takma_ad": "   ", "seviye": 1}, "takma_ad: boş olamaz"),
    ("/ogrenciler", {"takma_ad": "x" * 51, "seviye": 1}, "takma_ad: en fazla 50 karakter olabilir"),
    ("/ogrenciler", {"takma_ad": "x"}, "seviye: zorunludur"),
    ("/dersler", {"kod": "T1", "ad": "Test", "akts": 0}, "akts: 0 değerinden büyük olmalıdır"),
    ("/dersler", {"kod": "T1", "ad": "Test", "akts": "beş"}, "akts: tam sayı olmalıdır"),
    ("/dersler", {"kod": "T" * 11, "ad": "Test", "akts": 5}, "kod: en fazla 10 karakter olabilir"),
    ("/dersler", {"kod": "T1", "ad": "x" * 101, "akts": 5}, "ad: en fazla 100 karakter olabilir"),
    ("/dersler", {"kod": "T1", "ad": "Test", "akts": 10**30}, "Girilen sayı çok büyük."),
    ("/donemler", {"yil": 2030, "ad": "Güz", "maks_akts": 0},
     "maks_akts: 0 değerinden büyük olmalıdır"),
])
def test_gecersiz_giris_422(istemci, yol, veri, beklenen):
    yanit = istemci.post(yol, json=veri)
    assert yanit.status_code == 422
    assert yanit.json()["detail"] == beklenen


def test_gecersiz_donem_adi_422(istemci):
    yanit = istemci.post("/donemler", json={"yil": 2030, "ad": "Yaz", "maks_akts": 30})
    assert yanit.status_code == 422
    assert yanit.json()["detail"] == "ad: Güz veya Bahar olmalıdır"


def test_bozuk_json_ve_sayi_olmayan_id_422(istemci):
    yanit = istemci.post("/dersler", content="{bozuk", headers={"Content-Type": "application/json"})
    assert yanit.status_code == 422
    assert yanit.json()["detail"] == "Gönderilen JSON okunamadı"
    assert istemci.get("/dersler/abc").status_code == 422


# ---------- Ön koşullar ----------

def test_onkosul_ekle_listele_sil(istemci):
    a, b = ders_ekle(istemci, "A"), ders_ekle(istemci, "B")
    assert istemci.get(f"/dersler/{b}/onkosullar").json() == []

    yanit = onkosul_ekle(istemci, b, a)
    assert yanit.status_code == 201
    assert yanit.json()["kod"] == "A"
    assert [ders["kod"] for ders in istemci.get(f"/dersler/{b}/onkosullar").json()] == ["A"]

    assert istemci.delete(f"/dersler/{b}/onkosullar/{a}").status_code == 204
    assert istemci.get(f"/dersler/{b}/onkosullar").json() == []
    assert istemci.get(f"/dersler/{a}").status_code == 200  # dersin kendisi silinmez


def test_onkosul_404(istemci):
    a = ders_ekle(istemci, "A")
    assert istemci.get("/dersler/9999/onkosullar").status_code == 404
    assert onkosul_ekle(istemci, 9999, a).status_code == 404
    assert onkosul_ekle(istemci, a, 9999).status_code == 404
    assert istemci.delete(f"/dersler/{a}/onkosullar/9999").status_code == 404


def test_ayni_onkosul_iki_kez_eklenemez(istemci):
    a, b = ders_ekle(istemci, "A"), ders_ekle(istemci, "B")
    onkosul_ekle(istemci, b, a)
    assert onkosul_ekle(istemci, b, a).status_code == 409


def test_ders_kendisinin_onkosulu_olamaz(istemci):
    a = ders_ekle(istemci, "A")
    assert onkosul_ekle(istemci, a, a).status_code == 422


def test_onkosul_dongusu_engellenir(istemci):
    a, b, c = (ders_ekle(istemci, kod) for kod in ("A", "B", "C"))
    assert onkosul_ekle(istemci, b, a).status_code == 201  # B için A gerekli
    assert onkosul_ekle(istemci, c, b).status_code == 201  # C için B gerekli

    assert onkosul_ekle(istemci, a, b).status_code == 409  # A > B > A
    assert onkosul_ekle(istemci, a, c).status_code == 409  # A > C > B > A
    assert istemci.get(f"/dersler/{a}/onkosullar").json() == []

    assert onkosul_ekle(istemci, c, a).status_code == 201  # döngü yok, eklenebilir


def test_onkosul_olan_ders_silinemez(istemci):
    a, b = ders_ekle(istemci, "A"), ders_ekle(istemci, "B")
    onkosul_ekle(istemci, b, a)
    assert istemci.delete(f"/dersler/{a}").status_code == 409
    assert istemci.delete(f"/dersler/{b}").status_code == 204  # B'ye bağlı ders yok
    assert istemci.delete(f"/dersler/{a}").status_code == 204  # artık A da silinebilir
