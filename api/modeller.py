"""İstek ve yanıtların biçimini tanımlayan Pydantic modelleri.

"Giris" ile biten modeller kullanıcıdan gelen veriyi denetler.
Diğerleri bunlara id ekler ve yanıtlarda kullanılır.
Sınırlar db/schema.sql içindeki kurallarla aynıdır.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

# Baştaki ve sondaki boşluklar silinir, kalan metin boş olamaz.
Metin10 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10)]
Metin50 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Metin100 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class OgrenciGiris(BaseModel):
    takma_ad: Metin50
    hedef: str | None = None
    seviye: int = Field(ge=1, le=4)


class Ogrenci(OgrenciGiris):
    id: int


class DersGiris(BaseModel):
    kod: Metin10
    ad: Metin100
    akts: int = Field(gt=0)


class Ders(DersGiris):
    id: int


class DonemGiris(BaseModel):
    yil: int
    ad: Literal["Güz", "Bahar"]
    maks_akts: int = Field(gt=0)


class Donem(DonemGiris):
    id: int


class OnkosulGiris(BaseModel):
    onkosul_ders_id: int
