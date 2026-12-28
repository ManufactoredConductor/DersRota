-- DersRota ikinci migration (P3-15, #23): şema sürümü 1 -> 2
-- Kaynak tasarım: Docs/ai-tasarimi.md
-- Var olan tablolara dokunmaz, yalnızca AI_OneriDers tablosunu ekler.
-- Yeni kurulumda init_db.py, var olan veritabanında guncelle.py çalıştırır.
PRAGMA foreign_keys = ON;

BEGIN;

-- Önerinin hangi dersle ilgili olduğunu tutar.
-- 'ai': yapay zekânın önerdiği ders.
-- 'kullanici': kullanıcının öneriyi düzenleyip onun yerine seçtiği ders.
CREATE TABLE AI_OneriDers (
    oneri_id  INTEGER NOT NULL REFERENCES AI_Oneri(id) ON DELETE CASCADE,
    ders_id   INTEGER NOT NULL REFERENCES Ders(id) ON DELETE RESTRICT,
    kaynak    VARCHAR(10) NOT NULL CHECK (kaynak IN ('ai', 'kullanici')),
    PRIMARY KEY (oneri_id, ders_id, kaynak)
);

CREATE INDEX ix_oneriders_ders ON AI_OneriDers(ders_id);

PRAGMA user_version = 2;

COMMIT;
