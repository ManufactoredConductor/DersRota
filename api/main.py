"""DersRota API uygulaması.

Çalıştırma (proje kök klasöründe): python -m uvicorn api.main:app --reload
"""

import logging
import sqlite3

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.rotalar import dersler, donemler, kayitlar, ogrenciler, oneriler, planlar

app = FastAPI(title="DersRota API")

# Arayüz ayrı adresten bağlandığı için tarayıcıya bu adreslere izin verdiğimizi söyleriz.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ogrenciler.router)
app.include_router(dersler.router)
app.include_router(donemler.router)
app.include_router(kayitlar.router)
app.include_router(planlar.router)
app.include_router(oneriler.router)


@app.get("/saglik", tags=["Sağlık"])
def saglik():
    return {"durum": "ok"}


# ---------- Hata mesajları ----------

# Pydantic hata türü -> Türkçe mesaj. {...} içleri hatanın kendi bilgisiyle doldurulur.
DOGRULAMA_MESAJLARI = {
    "missing": "zorunludur",
    "int_type": "tam sayı olmalıdır",
    "int_parsing": "tam sayı olmalıdır",
    "int_from_float": "tam sayı olmalıdır",
    "string_type": "metin olmalıdır",
    "string_too_short": "boş olamaz",
    "string_too_long": "en fazla {max_length} karakter olabilir",
    "greater_than": "{gt} değerinden büyük olmalıdır",
    "greater_than_equal": "en az {ge} olmalıdır",
    "less_than_equal": "en fazla {le} olabilir",
    "literal_error": "Güz veya Bahar olmalıdır",  # tek seçmeli alan dönem adıdır
}


@app.exception_handler(RequestValidationError)
def gecersiz_giris(istek, hata):
    """Pydantic'in İngilizce hatalarını tek bir Türkçe mesaja çevirir."""
    mesajlar = []
    for ayrinti in hata.errors():
        if ayrinti["type"] == "json_invalid":
            mesajlar.append("Gönderilen JSON okunamadı")
            continue
        # Örnek: ("body", "akts") -> "akts". Listede sıra numarası atlanır:
        # ("body", "ders_idler", 0) -> "ders_idler"
        alan = [parca for parca in ayrinti["loc"] if isinstance(parca, str)][-1]
        if alan == "body":
            mesajlar.append("İstek gövdesi geçerli bir JSON nesnesi olmalıdır")
            continue
        mesaj = DOGRULAMA_MESAJLARI.get(ayrinti["type"], "geçersiz")
        mesajlar.append(f"{alan}: {mesaj.format(**ayrinti.get('ctx', {}))}")
    return JSONResponse(status_code=422, content={"detail": "; ".join(mesajlar)})


@app.exception_handler(OverflowError)
def cok_buyuk_sayi(istek, hata):
    """SQLite'ın saklayamayacağı kadar büyük sayılar için."""
    return JSONResponse(status_code=422, content={"detail": "Girilen sayı çok büyük."})


@app.exception_handler(sqlite3.Error)
def veritabani_hatasi(istek, hata):
    """Beklenmeyen SQL hatasını sunucu günlüğüne yazar, kullanıcıya göstermez."""
    logging.getLogger("uvicorn.error").error("Veri tabanı hatası: %s", hata)
    return JSONResponse(
        status_code=500,
        content={"detail": "Veri tabanı işlemi yapılamadı. Lütfen daha sonra tekrar deneyin."},
    )
