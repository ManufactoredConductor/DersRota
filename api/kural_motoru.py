"""Kural motoru: bir dönem planını örnek akademik kurallara göre denetler (P3-10).

Yapay zekâ, HTTP veya veri tabanı kullanmaz. Gereken her bilgi parametre olarak gelir,
bu yüzden aynı girdi her zaman aynı sonucu verir.
Kuralların açıklaması: Docs/akademik-kurallar.md
"""

# Aynı yıl içinde Güz, Bahar'dan önce gelir.
DONEM_SIRASI = {"Güz": 0, "Bahar": 1}


def donem_sirasi(donem):
    """Dönemleri karşılaştırmak için (yıl, sıra) verir. Örnek: 2026 Bahar -> (2026, 1)"""
    return (donem["yil"], DONEM_SIRASI[donem["ad"]])


def bulgu(kural, mesaj, ders=None):
    """Bir ihlali veya uyarıyı ortak biçimde hazırlar. Tüm planla ilgiliyse ders boştur."""
    return {"kural": kural, "ders": ders["kod"] if ders else None, "mesaj": mesaj}


def eksik_nedeni(onkosul, dersler, kayitlar):
    """Karşılanmayan ön koşul için öğrenciye gösterilecek nedeni seçer."""
    onkosul_kayitlari = [kayit for kayit in kayitlar if kayit["ders_id"] == onkosul["id"]]
    durumlar = {kayit["durum"] for kayit in onkosul_kayitlari}

    if any(ders["id"] == onkosul["id"] for ders in dersler):
        return "aynı planda yer alıyor, daha önceki bir dönemde tamamlanmalı"
    if "tamamlandi" in durumlar:
        return "plan döneminden önce tamamlanmamış"
    if "devam_ediyor" in durumlar:
        return "hâlâ devam ediyor"
    if "basarisiz" in durumlar:
        return "başarısız olunmuş"
    return "henüz alınmamış"


def plani_denetle(donem, dersler, onkosullar, kayitlar):
    """Planı denetler ve sonucu sözlük olarak döndürür.

    donem:      planın dönemi -> yil, ad, maks_akts
    dersler:    plandaki dersler -> id, kod, akts
    onkosullar: ders id -> o dersin ön koşulu olan dersler (id, kod)
    kayitlar:   öğrencinin ders kayıtları -> ders_id, durum, yil, ad (kaydın dönemi)
    """
    ihlaller = []
    uyarilar = []
    plan_sirasi = donem_sirasi(donem)

    # Yalnızca plan döneminden ÖNCE tamamlanan dersler sayılır.
    tamamlananlar = {
        kayit["ders_id"] for kayit in kayitlar
        if kayit["durum"] == "tamamlandi" and donem_sirasi(kayit) < plan_sirasi
    }
    devam_edenler = {
        kayit["ders_id"] for kayit in kayitlar if kayit["durum"] == "devam_ediyor"
    }

    # Kural 1: toplam AKTS dönem sınırını aşamaz, sınıra eşit olabilir.
    toplam_akts = sum(ders["akts"] for ders in dersler)
    if toplam_akts > donem["maks_akts"]:
        ihlaller.append(bulgu(
            "AKTS_ASIMI",
            f"Toplam {toplam_akts} AKTS, dönem sınırı olan {donem['maks_akts']} AKTS'yi aşıyor.",
        ))

    # Koda göre sıralanır: dersler hangi sırayla eklenirse eklensin sonuç aynı kalır.
    for ders in sorted(dersler, key=lambda d: d["kod"]):
        # Kural 2: tamamlanmış ders yeniden planlanamaz.
        if ders["id"] in tamamlananlar:
            ihlaller.append(bulgu(
                "DERS_TAMAMLANMIS", f"{ders['kod']} daha önce tamamlanmış.", ders))

        # Kural 3: her ön koşul önceki bir dönemde tamamlanmış olmalıdır.
        for onkosul in sorted(onkosullar.get(ders["id"], []), key=lambda d: d["kod"]):
            if onkosul["id"] not in tamamlananlar:
                neden = eksik_nedeni(onkosul, dersler, kayitlar)
                ihlaller.append(bulgu(
                    "ONKOSUL_EKSIK",
                    f"{ders['kod']} için {onkosul['kod']} ön koşulu eksik: {neden}.",
                    ders,
                ))

        # Kural 4: süren ders yalnızca uyarıdır, planı geçersiz yapmaz.
        if ders["id"] in devam_edenler:
            uyarilar.append(bulgu(
                "DERS_DEVAM_EDIYOR", f"{ders['kod']} dersini şu anda alıyorsunuz.", ders))

    return {
        "gecerli": not ihlaller,
        "toplam_akts": toplam_akts,
        "maks_akts": donem["maks_akts"],
        "ihlaller": ihlaller,
        "uyarilar": uyarilar,
    }
