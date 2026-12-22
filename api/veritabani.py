"""Veri tabanı bağlantısı. Her istek kendi bağlantısını açar ve kapatır."""

import sqlite3
from pathlib import Path
from typing import Annotated

from fastapi import Depends, HTTPException

DB_YOLU = Path(__file__).resolve().parent.parent / "db" / "db.sqlite3"


def baglanti_ac():
    """İsteğe bir bağlantı verir, istek bitince (hata olsa bile) kapatır."""
    # sqlite3.connect olmayan dosyayı boş olarak oluşturur, bu yüzden önce bakılır.
    if not DB_YOLU.exists():
        raise HTTPException(
            status_code=503,
            detail="Veri tabanı bulunamadı. Proje klasöründe şu komutu çalıştırın: "
                   "python db/init_db.py",
        )

    # FastAPI aynı isteğin adımlarını farklı thread'lerde çalıştırabilir.
    # Bağlantı istekler arasında paylaşılmadığı için bu denetimi kapatmak güvenlidir.
    baglanti = sqlite3.connect(DB_YOLU, check_same_thread=False)
    try:
        baglanti.row_factory = sqlite3.Row  # sütunlara adıyla erişmek için
        baglanti.execute("PRAGMA foreign_keys = ON")
        yield baglanti
    finally:
        baglanti.close()


# Uçlarda "db: Baglanti" yazınca FastAPI yukarıdaki fonksiyonu kendisi çağırır.
Baglanti = Annotated[sqlite3.Connection, Depends(baglanti_ac)]
