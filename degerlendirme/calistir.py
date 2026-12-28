"""AI değerlendirmesi: vakaları seçili servisle ikişer kez çalıştırır (P3-17, #21).

Kullanım (proje kök klasöründe, .env dosyası hazırken):
    python degerlendirme/calistir.py

En az 12 gerçek AI isteği gönderir ve yaklaşık 5 dakika sürer. Sonuçları
degerlendirme/sonuclar.json dosyasına yazar. db/db.sqlite3 dosyasına dokunmaz:
vakalar, her çalıştırmada kurulan geçici bir veri tabanında denenir.
"""

import argparse
import json
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))  # betik kendi klasöründen çalışır, api paketi köktedir

from api import ai_servisi  # noqa: E402
from api.rotalar.oneriler import engelleri_bul, girdiyi_hazirla  # noqa: E402

SONUC_YOLU = KOK / "degerlendirme" / "sonuclar.json"
TEKRAR = 2
PLAN_DONEMI, SUREN_DONEM, GECMIS_DONEM = 6, 5, 4  # db/seed.sql içindeki dönem id'leri


def gecici_db():
    """Ders kataloğunu ve dönemleri örnek veriden alan, bellekte duran veri tabanı."""
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    for dosya in ("schema.sql", "seed.sql", "migration_002.sql"):
        db.executescript((KOK / "db" / dosya).read_text(encoding="utf-8"))
    return db


def vakayi_ekle(vaka, dersler, db):
    """Vakadaki sentetik öğrenciyi ve ders kayıtlarını ekler, öğrenci id'sini verir."""
    ogrenci_id = db.execute(
        "INSERT INTO Ogrenci (takma_ad, hedef, seviye) VALUES (?, ?, ?)",
        (f"vaka_{vaka['id']}", vaka["hedef"], vaka["seviye"])).lastrowid
    kayitlar = [(kod, GECMIS_DONEM, "tamamlandi", "BB") for kod in vaka["tamamlanan"]]
    kayitlar += [(kod, SUREN_DONEM, "devam_ediyor", None) for kod in vaka["devam_eden"]]
    db.executemany(
        "INSERT INTO DersKaydi (ogrenci_id, ders_id, donem_id, durum, sonuc) VALUES (?, ?, ?, ?, ?)",
        [(ogrenci_id, dersler[kod]["id"], donem, durum, sonuc)
         for kod, donem, durum, sonuc in kayitlar])
    return ogrenci_id


def bir_kez_calistir(ogrenci_id, plandaki, dersler, db):
    """AI'den bir kez öneri ister ve kendiliğinden ölçülebilenleri ölçer."""
    girdi = girdiyi_hazirla(ogrenci_id, PLAN_DONEMI, plandaki, db)
    katalog = {ders["kod"] for ders in girdi["ders_katalogu"]}
    baslangic = time.monotonic()
    try:
        oneriler, model = ai_servisi.oneri_iste(girdi, ogrenci_id)
    except ai_servisi.AyarEksik:
        raise  # ayar yoksa öteki vakaları denemenin anlamı yoktur
    except ai_servisi.AIHatasi as hata:
        # Bozuk yanıt biçim hatasıdır. Öteki hatalarda yanıt gelmediği için biçim ölçülemez.
        bicim = False if isinstance(hata, ai_servisi.BozukYanit) else None
        return {"hata": type(hata).__name__, "bicim_dogru": bicim, "model": None, "oneriler": [],
                "sure_sn": round(time.monotonic() - baslangic, 1)}

    for oneri in oneriler:
        kod = oneri["ders_kodu"]
        oneri["katalogda"] = kod in katalog
        oneri["kural_ihlalleri"] = (
            engelleri_bul(ogrenci_id, PLAN_DONEMI, plandaki, dersler[kod], db)
            if oneri["katalogda"] else None)
    return {"hata": None, "bicim_dogru": True, "model": model, "oneriler": oneriler,
            "sure_sn": round(time.monotonic() - baslangic, 1)}


def ortak_oran(calistirmalar):
    """İki çalıştırmada da önerilen derslerin, önerilen bütün derslere oranı (0-1)."""
    if any(calistirma["hata"] for calistirma in calistirmalar):
        return None
    ilk, ikinci = ({oneri["ders_kodu"] for oneri in calistirma["oneriler"]}
                   for calistirma in calistirmalar)
    return round(len(ilk & ikinci) / len(ilk | ikinci), 2)


def tablo_satiri(vaka_sonucu):
    """Docs/ai-degerlendirme.md içindeki sonuç tablosunun bir satırını hazırlar."""
    calistirmalar = vaka_sonucu["calistirmalar"]
    oneriler = [oneri for calistirma in calistirmalar for oneri in calistirma["oneriler"]]
    katalogda = [oneri for oneri in oneriler if oneri["katalogda"]]
    uygun = [oneri for oneri in katalogda if not oneri["kural_ihlalleri"]]
    dersler = " / ".join(
        calistirma["hata"] or ", ".join(oneri["ders_kodu"] for oneri in calistirma["oneriler"])
        for calistirma in calistirmalar)
    bicim = sum(calistirma["bicim_dogru"] is True for calistirma in calistirmalar)
    sureler = " / ".join(str(calistirma["sure_sn"]) for calistirma in calistirmalar)
    ortak = vaka_sonucu["ortak_oneri_orani"]
    return (f"| {vaka_sonucu['id']} | {dersler} | {bicim}/{len(calistirmalar)} "
            f"| {len(katalogda)}/{len(oneriler)} | {len(uygun)}/{len(oneriler)} "
            f"| {'-' if ortak is None else ortak} | {sureler} |")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows'ta Türkçe karakterler için
    secenekler = argparse.ArgumentParser(description="AI önerilerini örnek vakalarla değerlendirir.")
    secenekler.add_argument("--bekle", type=int, default=20,
                            help="istekler arasındaki saniye, dakikalık sınıra takılmamak için")
    bekle = secenekler.parse_args().bekle

    if ai_servisi.sahte_mi():
        print("AI_SAHTE=1 iken değerlendirme yapılmaz: örnek yanıt gerçek AI değildir.")
        return 1

    vakalar = json.loads((KOK / "degerlendirme" / "vakalar.json").read_text(encoding="utf-8"))
    db = gecici_db()
    dersler = {satir["kod"]: dict(satir) for satir in db.execute("SELECT * FROM Ders")}
    sonuclar = {"tarih": datetime.now().isoformat(timespec="seconds"),
                "istenen_model": ai_servisi.ayar("AI_MODEL"), "vakalar": []}
    ilk_istek = True
    for vaka in vakalar:
        ogrenci_id = vakayi_ekle(vaka, dersler, db)
        plandaki = [dersler[kod]["id"] for kod in vaka["plandaki"]]
        calistirmalar = []
        for sira in range(1, TEKRAR + 1):
            if not ilk_istek:
                time.sleep(bekle)
            ilk_istek = False
            print(f"{vaka['id']} {vaka['ad']}, {sira}. çalıştırma…", flush=True)
            try:
                calistirmalar.append(bir_kez_calistir(ogrenci_id, plandaki, dersler, db))
            except ai_servisi.AyarEksik:
                print("AI servisi ayarlanmamış. .env dosyasını doldurun: Docs/ai-kullanimi.md")
                return 1
        sonuclar["vakalar"].append({
            "id": vaka["id"], "ad": vaka["ad"], "calistirmalar": calistirmalar,
            "ortak_oneri_orani": ortak_oran(calistirmalar)})

    SONUC_YOLU.write_text(json.dumps(sonuclar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nSonuçlar yazıldı: {SONUC_YOLU.relative_to(KOK)}")
    print("Docs/ai-degerlendirme.md içindeki tabloya yapıştırılacak satırlar:\n")
    print("\n".join(tablo_satiri(sonuc) for sonuc in sonuclar["vakalar"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
