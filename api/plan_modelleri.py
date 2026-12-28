"""Ders kaydı, dönem planı ve kural denetimi için Pydantic modelleri.

"durum" ve "sonuc" burada düz metindir. İzin verilen değerleri uçlar denetler, çünkü
api/main.py seçmeli alan (Literal) hatalarının hepsine dönem adı mesajını verir.
"""

from pydantic import BaseModel

from api.modeller import Ders, Donem


# ---------- Ders kaydı ----------

class KayitGiris(BaseModel):
    ogrenci_id: int
    ders_id: int
    donem_id: int
    durum: str
    sonuc: str | None = None  # harf notu, ders sürerken boştur


class Kayit(BaseModel):
    id: int
    ogrenci_id: int
    ders: Ders
    donem: Donem
    durum: str
    sonuc: str | None


# ---------- Kural denetimi ----------

class Bulgu(BaseModel):
    """Tek bir ihlal veya uyarı."""
    kural: str
    ders: str | None  # ders kodu, bütün planla ilgiliyse boştur
    mesaj: str


class Denetim(BaseModel):
    gecerli: bool
    toplam_akts: int
    maks_akts: int
    ihlaller: list[Bulgu]
    uyarilar: list[Bulgu]


# ---------- Dönem planı ----------

class DenetimGiris(BaseModel):
    ogrenci_id: int
    donem_id: int
    ders_idler: list[int]


class PlanGiris(DenetimGiris):
    durum: str = "taslak"


class Plan(BaseModel):
    id: int
    ogrenci_id: int
    donem: Donem
    durum: str
    dersler: list[Ders]
    denetim: Denetim
