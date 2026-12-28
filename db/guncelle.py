"""Var olan veritabanını, içindeki veriyi silmeden yeni şema sürümüne geçirir (P3-15).

Kullanım (ek paket gerekmez):
    python db/guncelle.py

İkinci kez çalıştırılırsa hiçbir şeyi değiştirmez.
"""

import sqlite3
import sys
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
DB_YOLU = KLASOR / "db.sqlite3"


def guncelle(yol):
    """Güncellemeyi yapar. (başarılı mı, mesaj) döndürür."""
    if not yol.exists():
        return False, "Veritabanı bulunamadı. Kurmak için: python db/init_db.py"

    baglanti = sqlite3.connect(yol)
    try:
        surum = baglanti.execute("PRAGMA user_version").fetchone()[0]
        if surum == 2:
            return True, "Veritabanı zaten güncel (sürüm 2)."
        if surum != 1:
            return False, f"Beklenmeyen şema sürümü: {surum}. Hiçbir şey değiştirilmedi."
        # Dosya tek bir transaction'dır: yarıda hata olursa hiçbir şey kaydedilmez.
        baglanti.executescript((KLASOR / "migration_002.sql").read_text(encoding="utf-8"))
        return True, "Veritabanı sürüm 1'den 2'ye güncellendi. Var olan veriler korundu."
    except sqlite3.Error as hata:
        return False, f"Güncelleme yapılamadı, veriler değişmedi: {hata}"
    finally:
        baglanti.close()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows'ta Türkçe karakterler için
    basarili, mesaj = guncelle(DB_YOLU)
    print(mesaj)
    return 0 if basarili else 1


if __name__ == "__main__":
    sys.exit(main())
