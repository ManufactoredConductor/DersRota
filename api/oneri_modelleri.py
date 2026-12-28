"""AI önerisi uçlarının Pydantic modelleri (P3-13, P3-15).

"karar" düz metindir, izin verilen değerleri uç denetler. Nedeni api/plan_modelleri.py
dosyasının başında yazıyor.
"""

from pydantic import BaseModel

from api.modeller import Ders
from api.plan_modelleri import DenetimGiris


class OneriGiris(DenetimGiris):
    """Ekrandaki planın öğrencisi, dönemi ve dersleri. Plan kayıtlı değilse plan_id boştur."""
    plan_id: int | None = None


class KararGiris(BaseModel):
    karar: str                  # kabul, ret veya duzenlendi
    donem_id: int               # karar anında ekrandaki planın dönemi
    ders_idler: list[int]       # karar anında ekrandaki dersler
    ders_id: int | None = None  # yalnızca düzenlemede: kullanıcının seçtiği ders


class Oneri(BaseModel):
    id: int
    ogrenci_id: int
    plan_id: int | None
    onerilen_ders: Ders | None  # eski örnek önerilerde ders bilgisi yoktur
    secilen_ders: Ders | None   # yalnızca düzenlenen öneride doludur
    ozet: str
    gerekce: str
    uyari: str | None           # "AI:" ve "Kural:" ile başlayan satırlar
    karar: str
    model_surumu: str
    olusturma_tarihi: str       # UTC
