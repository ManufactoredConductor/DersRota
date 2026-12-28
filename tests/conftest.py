"""Yeni test dosyalarının ortak hazırlığı. Gerçek db/db.sqlite3 dosyasına dokunulmaz."""

import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import ai_servisi, veritabani
from api.main import app

DB_KLASORU = Path(__file__).resolve().parent.parent / "db"


@pytest.fixture(autouse=True)
def ai_yalitimi(tmp_path, monkeypatch):
    """Testler gerçek .env dosyasını okumaz ve gerçek AI servisine istek göndermez."""
    def yasak(*_, **__):
        raise AssertionError("Test gerçek servise istek göndermeye çalıştı")

    for ad in ("AI_ADRES", "AI_MODEL", "AI_ANAHTAR", "AI_SAHTE"):
        monkeypatch.delenv(ad, raising=False)
    monkeypatch.setattr(ai_servisi, "ENV_YOLU", tmp_path / "olmayan.env")
    monkeypatch.setattr(ai_servisi.urllib.request, "urlopen", yasak)
    ai_servisi.sayac.update(gun=None, toplam=0, ogrenciler={})


@pytest.fixture
def istemci(tmp_path, monkeypatch):
    """Şema ve örnek veriyle geçici veri tabanı kurar, API'yi ona yönlendirir."""
    gecici_db = tmp_path / "test.sqlite3"
    baglanti = sqlite3.connect(gecici_db)
    for dosya in ("schema.sql", "seed.sql", "migration_002.sql"):
        baglanti.executescript((DB_KLASORU / dosya).read_text(encoding="utf-8"))
    baglanti.close()

    monkeypatch.setattr(veritabani, "DB_YOLU", gecici_db)
    return TestClient(app)


@pytest.fixture
def say(istemci):
    """Geçici veri tabanındaki bir tablonun satırlarını sayar: say("DonemPlani")"""
    def _say(tablo):
        baglanti = sqlite3.connect(veritabani.DB_YOLU)
        adet = baglanti.execute(f"SELECT COUNT(*) FROM {tablo}").fetchone()[0]
        baglanti.close()
        return adet
    return _say
