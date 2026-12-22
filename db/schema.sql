-- DersRota veritabanı şeması (P3-07, #7)
-- Kaynak tasarım: Docs/er-diyagrami.md
-- Bu dosya ilk migration'dır (şema sürümü 1) ve boş bir veritabanında çalıştırılır.
--
-- ÖNEMLİ: SQLite yabancı anahtarları her bağlantıda ayrıca açılmasını ister.
-- API kodu da bağlantı kurduğunda bu PRAGMA'yı çalıştırmalıdır.
PRAGMA foreign_keys = ON;

BEGIN;

-- Gerçek ad, numara veya e-posta tutulmaz; yalnızca takma ad vardır.
CREATE TABLE Ogrenci (
    id        INTEGER PRIMARY KEY,
    takma_ad  VARCHAR(50) NOT NULL UNIQUE
              CHECK (length(trim(takma_ad)) > 0 AND length(takma_ad) <= 50),
    hedef     TEXT,
    seviye    INTEGER NOT NULL CHECK (seviye IN (1, 2, 3, 4))
);

CREATE TABLE Ders (
    id    INTEGER PRIMARY KEY,
    kod   VARCHAR(10) NOT NULL UNIQUE
          CHECK (length(trim(kod)) > 0 AND length(kod) <= 10),
    ad    VARCHAR(100) NOT NULL
          CHECK (length(trim(ad)) > 0 AND length(ad) <= 100),
    akts  INTEGER NOT NULL CHECK (akts > 0)
);

-- Bir dersin birden çok ön koşulu olabilir; her ön koşul ayrı satırdır.
-- Başka dersin ön koşulu olan bir ders silinemez.
CREATE TABLE DersOnkosul (
    ders_id          INTEGER NOT NULL REFERENCES Ders(id) ON DELETE CASCADE,
    onkosul_ders_id  INTEGER NOT NULL REFERENCES Ders(id) ON DELETE RESTRICT,
    PRIMARY KEY (ders_id, onkosul_ders_id),
    CHECK (ders_id <> onkosul_ders_id)
);

-- yil: akademik yılın başlangıcı (2026 = 2026-2027).
-- maks_akts: örnek, varsayımsal sınırdır; kodda sabit tutulmaz (AC-03).
CREATE TABLE Donem (
    id         INTEGER PRIMARY KEY,
    yil        INTEGER NOT NULL,
    ad         VARCHAR(20) NOT NULL CHECK (ad IN ('Güz', 'Bahar')),
    maks_akts  INTEGER NOT NULL CHECK (maks_akts > 0),
    UNIQUE (yil, ad)
);

-- Aynı ders farklı dönemlerde tekrar alınabilir, aynı dönemde iki kez alınamaz.
-- Harf notları örnektir. Süren dersin notu boş, biten dersin notu dolu olmalıdır.
CREATE TABLE DersKaydi (
    id          INTEGER PRIMARY KEY,
    ogrenci_id  INTEGER NOT NULL REFERENCES Ogrenci(id) ON DELETE CASCADE,
    ders_id     INTEGER NOT NULL REFERENCES Ders(id) ON DELETE RESTRICT,
    donem_id    INTEGER NOT NULL REFERENCES Donem(id) ON DELETE RESTRICT,
    durum       VARCHAR(20) NOT NULL
                CHECK (durum IN ('devam_ediyor', 'tamamlandi', 'basarisiz')),
    sonuc       VARCHAR(5),
    UNIQUE (ogrenci_id, ders_id, donem_id),
    CHECK (
        (durum = 'devam_ediyor' AND sonuc IS NULL)
        OR (durum = 'tamamlandi' AND sonuc IS NOT NULL
            AND sonuc IN ('AA', 'BA', 'BB', 'CB', 'CC', 'DC', 'DD'))
        OR (durum = 'basarisiz' AND sonuc IS NOT NULL
            AND sonuc IN ('FD', 'FF'))
    )
);

-- Toplam AKTS saklanmaz, plan derslerinden hesaplanır (3NF).
CREATE TABLE DonemPlani (
    id          INTEGER PRIMARY KEY,
    ogrenci_id  INTEGER NOT NULL REFERENCES Ogrenci(id) ON DELETE CASCADE,
    donem_id    INTEGER NOT NULL REFERENCES Donem(id) ON DELETE RESTRICT,
    durum       VARCHAR(20) NOT NULL DEFAULT 'taslak'
                CHECK (durum IN ('taslak', 'onaylandi'))
);

CREATE TABLE DonemPlaniDetay (
    id       INTEGER PRIMARY KEY,
    plan_id  INTEGER NOT NULL REFERENCES DonemPlani(id) ON DELETE CASCADE,
    ders_id  INTEGER NOT NULL REFERENCES Ders(id) ON DELETE RESTRICT,
    UNIQUE (plan_id, ders_id)
);

-- Plan silinirse öneri geçmişi kalır, yalnızca plan bağlantısı boşalır.
-- plan_id doluysa planın aynı öğrenciye ait olduğunu uygulama denetler.
CREATE TABLE AI_Oneri (
    id                INTEGER PRIMARY KEY,
    ogrenci_id        INTEGER NOT NULL REFERENCES Ogrenci(id) ON DELETE CASCADE,
    plan_id           INTEGER REFERENCES DonemPlani(id) ON DELETE SET NULL,
    ozet              TEXT NOT NULL,
    gerekce           TEXT NOT NULL,
    uyari             TEXT,
    durum             VARCHAR(20) NOT NULL DEFAULT 'beklemede'
                      CHECK (durum IN ('beklemede', 'kabul', 'ret', 'duzenlendi')),
    model_surumu      VARCHAR(50) NOT NULL,
    olusturma_tarihi  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP  -- UTC
);

-- Benzersizlik kısıtlarının kapsamadığı yabancı anahtar aramaları için indeksler.
CREATE INDEX ix_dersonkosul_onkosul ON DersOnkosul(onkosul_ders_id);
CREATE INDEX ix_derskaydi_ders      ON DersKaydi(ders_id);
CREATE INDEX ix_derskaydi_donem     ON DersKaydi(donem_id);
CREATE INDEX ix_donemplani_ogrenci  ON DonemPlani(ogrenci_id);
CREATE INDEX ix_donemplani_donem    ON DonemPlani(donem_id);
CREATE INDEX ix_plandetay_ders      ON DonemPlaniDetay(ders_id);
CREATE INDEX ix_aioneri_ogrenci     ON AI_Oneri(ogrenci_id);
CREATE INDEX ix_aioneri_plan        ON AI_Oneri(plan_id);

PRAGMA user_version = 1;

COMMIT;
