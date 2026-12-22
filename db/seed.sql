-- DersRota örnek verisi (P3-07, #7)
-- Tüm veriler sentetiktir. Dersler, ön koşullar, AKTS değerleri, notlar ve
-- sınırlar varsayımsaldır; gerçek bir kişiyi veya kurum mevzuatını yansıtmaz.
-- Boş şema üzerinde bir kez çalıştırılır.
PRAGMA foreign_keys = ON;

BEGIN;

INSERT INTO Ders (id, kod, ad, akts) VALUES
    (1,  'BIL101', 'Programlamaya Giriş',         6),
    (2,  'BIL102', 'Nesne Yönelimli Programlama', 6),
    (3,  'MAT101', 'Matematik I',                 6),
    (4,  'MAT102', 'Matematik II',                6),
    (5,  'MAT201', 'Ayrık Matematik',             5),
    (6,  'IST201', 'Olasılık ve İstatistik',      5),
    (7,  'BIL201', 'Veri Yapıları',               6),
    (8,  'BIL202', 'Algoritma Analizi',           6),
    (9,  'BIL203', 'Veri Tabanı Sistemleri',      6),
    (10, 'BIL204', 'Web Programlama',             5),
    (11, 'BIL205', 'İşletim Sistemleri',          6),
    (12, 'BIL301', 'Yapay Zekâya Giriş',          6),
    (13, 'BIL302', 'Makine Öğrenmesi',            6),
    (14, 'BIL303', 'Yazılım Mühendisliği',        5),
    (15, 'BIL304', 'Bilgisayar Ağları',           6),
    (16, 'BIL401', 'Bitirme Projesi',             10),
    (17, 'SEC101', 'Girişimcilik',                3);

-- Örnek zincir: BIL101 > BIL102 > BIL201 > BIL301 > BIL302
INSERT INTO DersOnkosul (ders_id, onkosul_ders_id) VALUES
    (2, 1),            -- BIL102: BIL101
    (4, 3),            -- MAT102: MAT101
    (6, 4),            -- IST201: MAT102
    (7, 2),            -- BIL201: BIL102
    (8, 7), (8, 5),    -- BIL202: BIL201 ve MAT201
    (9, 2),            -- BIL203: BIL102
    (10, 2),           -- BIL204: BIL102
    (11, 7),           -- BIL205: BIL201
    (12, 7), (12, 6),  -- BIL301: BIL201 ve IST201
    (13, 12),          -- BIL302: BIL301
    (14, 7), (14, 9),  -- BIL303: BIL201 ve BIL203
    (15, 7),           -- BIL304: BIL201
    (16, 14);          -- BIL401: BIL303

INSERT INTO Donem (id, yil, ad, maks_akts) VALUES
    (1, 2024, 'Güz',   30),
    (2, 2024, 'Bahar', 30),
    (3, 2025, 'Güz',   30),
    (4, 2025, 'Bahar', 30),
    (5, 2026, 'Güz',   30),
    (6, 2026, 'Bahar', 30);

INSERT INTO Ogrenci (id, takma_ad, hedef, seviye) VALUES
    (1, 'ogrenci_a', 'Veri bilimi alanında uzmanlaşmak',   2),
    (2, 'ogrenci_b', 'Web geliştirici olmak',              1),
    (3, 'ogrenci_c', 'Yapay zekâ alanında proje yapmak',   3),
    (4, 'ogrenci_d', NULL,                                 1);  -- boş profil örneği

INSERT INTO DersKaydi (id, ogrenci_id, ders_id, donem_id, durum, sonuc) VALUES
    -- ogrenci_a
    (1,  1, 1,  3, 'tamamlandi',   'BA'),
    (2,  1, 3,  3, 'tamamlandi',   'BB'),
    (3,  1, 5,  3, 'tamamlandi',   'CB'),
    (4,  1, 2,  4, 'tamamlandi',   'AA'),
    (5,  1, 4,  4, 'tamamlandi',   'CC'),
    (6,  1, 7,  5, 'devam_ediyor', NULL),
    (7,  1, 6,  5, 'devam_ediyor', NULL),
    -- ogrenci_b
    (8,  2, 1,  5, 'devam_ediyor', NULL),
    (9,  2, 3,  5, 'devam_ediyor', NULL),
    -- ogrenci_c: BIL102'den kalıp sonraki dönem tekrar almıştır
    (10, 3, 1,  1, 'tamamlandi',   'BB'),
    (11, 3, 3,  1, 'tamamlandi',   'CC'),
    (12, 3, 5,  1, 'tamamlandi',   'BB'),
    (13, 3, 2,  2, 'basarisiz',    'FF'),
    (14, 3, 4,  2, 'tamamlandi',   'CB'),
    (15, 3, 2,  3, 'tamamlandi',   'CC'),
    (16, 3, 6,  3, 'tamamlandi',   'BB'),
    (17, 3, 7,  4, 'tamamlandi',   'BA'),
    (18, 3, 9,  4, 'tamamlandi',   'AA'),
    (19, 3, 8,  5, 'devam_ediyor', NULL);

-- Plan 2 ve 3 bilerek kural dışıdır; kural motoru testlerinde kullanılır.
INSERT INTO DonemPlani (id, ogrenci_id, donem_id, durum) VALUES
    (1, 1, 6, 'onaylandi'),  -- geçerli plan, 14 AKTS
    (2, 2, 6, 'taslak'),     -- AC-02: BIL201'in ön koşulu BIL102 eksik
    (3, 3, 6, 'taslak');     -- AC-03: 31 AKTS, sınır 30

INSERT INTO DonemPlaniDetay (id, plan_id, ders_id) VALUES
    (1, 1, 9), (2, 1, 10), (3, 1, 17),
    (4, 2, 7), (5, 2, 17),
    (6, 3, 12), (7, 3, 14), (8, 3, 10), (9, 3, 17), (10, 3, 11), (11, 3, 15);

-- Bu satırlar elle yazılmış örneklerdir, gerçek bir model çıktısı değildir.
INSERT INTO AI_Oneri
    (id, ogrenci_id, plan_id, ozet, gerekce, uyari, durum, model_surumu, olusturma_tarihi)
VALUES
    (1, 1, 1, 'BIL203 Veri Tabanı Sistemleri dersini plana ekleyebilirsin.',
     'Hedefin veri bilimi ve ön koşul olan BIL102 dersini tamamladın.',
     NULL, 'kabul', 'ornek-veri-v1', '2026-12-01 10:00:00'),
    (2, 2, 2, 'BIL201 Veri Yapıları dersini alabilirsin.',
     'Hedefin web geliştirme ve veri yapıları bu alanda temel bir derstir.',
     'BIL201 için gereken BIL102 henüz tamamlanmadı.',
     'ret', 'ornek-veri-v1', '2026-12-02 11:30:00'),
    (3, 3, NULL, 'BIL301 Yapay Zekâya Giriş dersine öncelik verebilirsin.',
     'Hedefin yapay zekâ; ön koşul olan BIL201 ve IST201 derslerini tamamladın.',
     NULL, 'beklemede', 'ornek-veri-v1', '2026-12-03 09:15:00');

COMMIT;
