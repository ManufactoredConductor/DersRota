"""db/guncelle.py testleri: sürüm 1'den 2'ye geçişte veri kaybolmamalıdır."""

import importlib.util
import sqlite3
from pathlib import Path

import pytest

DB_KLASORU = Path(__file__).resolve().parent.parent / "db"


def betik_yukle(ad):
    """db/ bir Python paketi olmadığı için betik dosya yolundan yüklenir."""
    tanim = importlib.util.spec_from_file_location(ad, DB_KLASORU / f"{ad}.py")
    betik = importlib.util.module_from_spec(tanim)
    tanim.loader.exec_module(betik)
    return betik


def icerik(yol):
    """Veri tabanının bütün tablolarını ve satırlarını döker."""
    baglanti = sqlite3.connect(yol)
    dokum = list(baglanti.iterdump())
    surum = baglanti.execute("PRAGMA user_version").fetchone()[0]
    baglanti.close()
    return surum, dokum


@pytest.fixture
def eski_db(tmp_path):
    yol = tmp_path / "eski.sqlite3"
    baglanti = sqlite3.connect(yol)
    for dosya in ("schema.sql", "seed.sql"):
        baglanti.executescript((DB_KLASORU / dosya).read_text(encoding="utf-8"))
    baglanti.execute("INSERT INTO Ogrenci (takma_ad, seviye) VALUES ('sonradan_eklenen', 2)")
    baglanti.commit()
    baglanti.close()
    return yol


def test_veri_kaybolmadan_guncellenir(eski_db):
    guncelle = betik_yukle("guncelle").guncelle
    surum, once = icerik(eski_db)
    assert surum == 1
    assert guncelle(eski_db)[0]

    surum, sonra = icerik(eski_db)
    assert surum == 2
    assert set(once) <= set(sonra)
    eklenen = [satir for satir in sonra if satir not in once]
    assert len(eklenen) == 2  # yalnızca yeni tablo ve indeksi
    assert all("AI_OneriDers" in satir for satir in eklenen)


def test_ikinci_calistirma_bir_sey_degistirmez(eski_db):
    guncelle = betik_yukle("guncelle").guncelle
    guncelle(eski_db)
    once = icerik(eski_db)
    basarili, mesaj = guncelle(eski_db)
    assert basarili and "zaten güncel" in mesaj
    assert icerik(eski_db) == once


def test_olmayan_veya_bos_veri_tabani(tmp_path):
    guncelle = betik_yukle("guncelle").guncelle
    yol = tmp_path / "yok.sqlite3"
    assert not guncelle(yol)[0]
    assert not yol.exists()  # yanlışlıkla boş dosya oluşturulmamalı
    sqlite3.connect(yol).close()
    yol.touch()
    assert not guncelle(yol)[0]


def test_yeni_kurulum_surum_2(tmp_path):
    yeni = tmp_path / "yeni.sqlite3"
    init_db = betik_yukle("init_db")
    baglanti = init_db.baglan(yeni)
    init_db.kur(baglanti)
    assert init_db.dogrula(baglanti)
    baglanti.close()
    assert icerik(yeni)[0] == 2
