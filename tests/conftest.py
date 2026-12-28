"""Yeni test dosyalarının ortak hazırlığı. Gerçek db/db.sqlite3 dosyasına dokunulmaz."""

import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import veritabani
from api.main import app

DB_KLASORU = Path(__file__).resolve().parent.parent / "db"


@pytest.fixture
def istemci(tmp_path, monkeypatch):
    """Şema ve örnek veriyle geçici veri tabanı kurar, API'yi ona yönlendirir."""
    gecici_db = tmp_path / "test.sqlite3"
    baglanti = sqlite3.connect(gecici_db)
    for dosya in ("schema.sql", "seed.sql"):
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
