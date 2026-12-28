"""DersRota veritabanını kurar, örnek veriyi yükler ve ilişkileri doğrular.

Kullanım (ek paket gerekmez):
    python db/init_db.py              # db/db.sqlite3 dosyasını oluşturur
    python db/init_db.py --sifirla    # var olan veritabanını silip yeniden kurar
"""

import argparse
import sqlite3
import sys
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
DB_YOLU = KLASOR / "db.sqlite3"

# (açıklama, SQL, beklenen hata türü): hepsi veritabanı tarafından reddedilmelidir.
HATALI_ISLEMLER = [
    ("Aynı öğrenci, ders ve dönem için ikinci kayıt",
     "INSERT INTO DersKaydi (ogrenci_id, ders_id, donem_id, durum) VALUES (1, 7, 5, 'devam_ediyor')",
     "UNIQUE"),
    ("Aynı takma ad",
     "INSERT INTO Ogrenci (takma_ad, seviye) VALUES ('ogrenci_a', 1)", "UNIQUE"),
    ("Aynı ders kodu",
     "INSERT INTO Ders (kod, ad, akts) VALUES ('BIL101', 'Kopya', 5)", "UNIQUE"),
    ("Aynı yıl ve dönem adı",
     "INSERT INTO Donem (yil, ad, maks_akts) VALUES (2026, 'Güz', 30)", "UNIQUE"),
    ("Aynı dersi plana iki kez ekleme",
     "INSERT INTO DonemPlaniDetay (plan_id, ders_id) VALUES (1, 9)", "UNIQUE"),
    ("Olmayan derse kayıt",
     "INSERT INTO DersKaydi (ogrenci_id, ders_id, donem_id, durum) VALUES (1, 999, 5, 'devam_ediyor')",
     "FOREIGN KEY"),
    ("Kaydı olan dersi silme", "DELETE FROM Ders WHERE id = 1", "FOREIGN KEY"),
    ("Kaydı olan dönemi silme", "DELETE FROM Donem WHERE id = 5", "FOREIGN KEY"),
    ("Dönemsiz ders kaydı",
     "INSERT INTO DersKaydi (ogrenci_id, ders_id, durum) VALUES (1, 17, 'devam_ediyor')",
     "NOT NULL"),
    ("Sıfır AKTS",
     "INSERT INTO Ders (kod, ad, akts) VALUES ('TST101', 'Test', 0)", "CHECK"),
    ("Geçersiz seviye",
     "INSERT INTO Ogrenci (takma_ad, seviye) VALUES ('ogrenci_x', 5)", "CHECK"),
    ("Kendisinin ön koşulu olan ders",
     "INSERT INTO DersOnkosul VALUES (1, 1)", "CHECK"),
    ("Notu olmayan tamamlanmış ders",
     "INSERT INTO DersKaydi (ogrenci_id, ders_id, donem_id, durum) VALUES (4, 1, 5, 'tamamlandi')",
     "CHECK"),
    ("Tanımsız öneri durumu",
     "UPDATE AI_Oneri SET durum = 'belki' WHERE id = 1", "CHECK"),
]


def baglan(yol):
    baglanti = sqlite3.connect(yol)
    baglanti.execute("PRAGMA foreign_keys = ON")  # her bağlantıda gereklidir
    return baglanti


def kur(baglanti):
    for dosya in ("schema.sql", "seed.sql", "migration_002.sql"):
        baglanti.executescript((KLASOR / dosya).read_text(encoding="utf-8"))


def dogrula(baglanti):
    """Kontrolleri yazdırır; hepsi geçerse True döner. Veriyi değiştirmez."""
    sonuclar = []

    def kontrol(ad, basarili):
        sonuclar.append(basarili)
        print(f"  [{'OK' if basarili else 'HATA'}] {ad}")

    def say(sql):
        return baglanti.execute(sql).fetchone()[0]

    print("\nİlişkiler")
    kontrol("Kopuk yabancı anahtar yok",
            baglanti.execute("PRAGMA foreign_key_check").fetchall() == [])
    kontrol("Öğrenci, ders ve dönem birleştirilince hiçbir kayıt kaybolmuyor",
            say("""SELECT COUNT(*) FROM DersKaydi k
                   JOIN Ogrenci o ON o.id = k.ogrenci_id
                   JOIN Ders d ON d.id = k.ders_id
                   JOIN Donem n ON n.id = k.donem_id""")
            == say("SELECT COUNT(*) FROM DersKaydi") > 0)
    kontrol("Başarısız ders sonraki dönemde tekrar alınabiliyor",
            say("SELECT COUNT(*) FROM DersKaydi WHERE ogrenci_id = 3 AND ders_id = 2") == 2)
    kontrol("Ön koşullarda döngü yok",
            say("""WITH RECURSIVE zincir(ders, onkosul) AS (
                       SELECT ders_id, onkosul_ders_id FROM DersOnkosul
                       UNION
                       SELECT z.ders, o.onkosul_ders_id
                       FROM zincir z JOIN DersOnkosul o ON o.ders_id = z.onkosul)
                   SELECT COUNT(*) FROM zincir WHERE ders = onkosul""") == 0)
    kontrol("Önerilerin planı aynı öğrenciye ait",
            say("""SELECT COUNT(*) FROM AI_Oneri a JOIN DonemPlani p ON p.id = a.plan_id
                   WHERE a.ogrenci_id <> p.ogrenci_id""") == 0)

    print("\nReddedilmesi gereken işlemler")
    for ad, sql, beklenen in HATALI_ISLEMLER:
        try:
            baglanti.execute(sql)
            basarili = False
        except sqlite3.IntegrityError as hata:
            basarili = beklenen in str(hata)
        finally:
            baglanti.rollback()
        kontrol(f"{ad} ({beklenen})", basarili)

    print("\nSilme davranışı (deneme sonrası geri alınır)")
    baglanti.execute("DELETE FROM DonemPlani WHERE id = 1")
    kontrol("Plan silinince detayları silinir, öneri geçmişi kalır",
            say("SELECT COUNT(*) FROM DonemPlaniDetay WHERE plan_id = 1") == 0
            and say("SELECT COUNT(*) FROM AI_Oneri WHERE id = 1 AND plan_id IS NULL") == 1)
    baglanti.rollback()
    baglanti.execute("DELETE FROM Ogrenci WHERE id = 1")
    kontrol("Öğrenci silinince kayıtları, planları ve önerileri silinir",
            all(say(f"SELECT COUNT(*) FROM {tablo} WHERE ogrenci_id = 1") == 0
                for tablo in ("DersKaydi", "DonemPlani", "AI_Oneri")))
    baglanti.rollback()

    print(f"\nSonuç: {sum(sonuclar)}/{len(sonuclar)} kontrol başarılı")
    return all(sonuclar)


def ozet_yazdir(baglanti):
    print("Tablolar")
    for (tablo,) in baglanti.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY rowid").fetchall():
        adet = baglanti.execute(f"SELECT COUNT(*) FROM {tablo}").fetchone()[0]
        print(f"  {tablo:<16} {adet} satır")

    print("\nÖrnek planlar")
    for ad, yil, donem, toplam, sinir, eksik in baglanti.execute("""
            SELECT o.takma_ad, n.yil, n.ad, SUM(d.akts), n.maks_akts,
                   (SELECT GROUP_CONCAT(DISTINCT gerekli.kod)
                    FROM DonemPlaniDetay pd
                    JOIN DersOnkosul k ON k.ders_id = pd.ders_id
                    JOIN Ders gerekli ON gerekli.id = k.onkosul_ders_id
                    WHERE pd.plan_id = p.id AND NOT EXISTS (
                        SELECT 1 FROM DersKaydi t
                        WHERE t.ogrenci_id = p.ogrenci_id
                          AND t.ders_id = k.onkosul_ders_id
                          AND t.durum = 'tamamlandi'))
            FROM DonemPlani p
            JOIN Ogrenci o ON o.id = p.ogrenci_id
            JOIN Donem n ON n.id = p.donem_id
            JOIN DonemPlaniDetay x ON x.plan_id = p.id
            JOIN Ders d ON d.id = x.ders_id
            GROUP BY p.id ORDER BY p.id"""):
        notlar = []
        if eksik:
            notlar.append(f"eksik ön koşul: {eksik}")
        if toplam > sinir:
            notlar.append("AKTS sınırı aşıldı")
        print(f"  {ad}, {yil} {donem}: {toplam}/{sinir} AKTS, {'; '.join(notlar) or 'uygun'}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows'ta Türkçe karakterler için

    secenekler = argparse.ArgumentParser(description="DersRota veritabanını kurar ve doğrular.")
    secenekler.add_argument("--sifirla", action="store_true",
                            help="var olan veritabanını silip yeniden kurar")
    sifirla = secenekler.parse_args().sifirla

    if DB_YOLU.exists():
        if not sifirla:
            print(f"{DB_YOLU.name} zaten var. Yeniden kurmak için: python db/init_db.py --sifirla")
            return 1
        DB_YOLU.unlink()

    baglanti = baglan(DB_YOLU)
    try:
        kur(baglanti)
        ozet_yazdir(baglanti)
        return 0 if dogrula(baglanti) else 1
    finally:
        baglanti.close()


if __name__ == "__main__":
    sys.exit(main())
