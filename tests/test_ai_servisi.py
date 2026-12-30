"""AI servisi testleri. Gerçek servise istek gitmez: urlopen yerine sahte bir fonksiyon konur."""

import io
import json
import logging
import urllib.error
from types import SimpleNamespace

import pytest

from api import ai_servisi

ANAHTAR = "cok-gizli-deneme-anahtari"
GIRDI = {
    "hedef": "Veri bilimi",
    "tamamlanan_dersler": ["BIL101"],
    "ders_katalogu": [{"kod": "BIL102", "ad": "Nesne Yönelimli Programlama", "akts": 6,
                       "onkosullar": ["BIL101"]}],
    "plan_kisitlari": {"maks_akts": 30, "plandaki_dersler": [], "kalan_akts": 30},
}
ONERI = {"ders_kodu": "BIL102", "oneri": "BIL102 alabilirsin.", "gerekce": "Hedefine uygun.",
         "kullanilan_bilgiler": ["Hedef: veri bilimi"], "uyari": None}


def yanit(icerik, model="deneme-modeli-1"):
    """Servisin döndüreceği HTTP gövdesini hazırlar. icerik metinse olduğu gibi konur."""
    if not isinstance(icerik, str):
        icerik = json.dumps(icerik)
    govde = {"model": model, "choices": [{"message": {"content": icerik}}]}
    return io.BytesIO(json.dumps(govde).encode())


def http_hatasi(kod, govde=b""):
    return urllib.error.HTTPError("http://ai.test", kod, "hata", {}, io.BytesIO(govde))


@pytest.fixture
def servis(monkeypatch):
    """Ayarları yapar. servis.cevaplar sırayla döner, giden istekler servis.istekler'dedir."""
    sahte = SimpleNamespace(cevaplar=[], istekler=[])

    def urlopen(istek, timeout):
        assert timeout == 15
        sahte.istekler.append(istek)
        cevap = sahte.cevaplar.pop(0)
        if isinstance(cevap, Exception):
            raise cevap
        return cevap

    monkeypatch.setenv("AI_ADRES", "http://ai.test/v1/")
    monkeypatch.setenv("AI_MODEL", "deneme-modeli")
    monkeypatch.setenv("AI_ANAHTAR", ANAHTAR)
    monkeypatch.setattr(ai_servisi.urllib.request, "urlopen", urlopen)
    return sahte


def test_dogru_yanit_ve_giden_istek(servis):
    servis.cevaplar = [yanit({"oneriler": [ONERI]})]
    assert ai_servisi.oneri_iste(GIRDI, 1) == ([ONERI], "deneme-modeli-1")

    istek = servis.istekler[0]
    assert istek.full_url == "http://ai.test/v1/chat/completions"
    assert istek.get_header("User-agent") == "DersRota"
    assert istek.get_header("Authorization") == f"Bearer {ANAHTAR}"
    govde = json.loads(istek.data)
    assert govde["model"] == "deneme-modeli"
    assert govde["response_format"]["json_schema"]["strict"] is True
    assert json.loads(govde["messages"][1]["content"]) == GIRDI


def test_yanitta_model_yoksa_ayardaki_yazilir(servis):
    servis.cevaplar = [yanit({"oneriler": [ONERI]}, model=None)]
    assert ai_servisi.oneri_iste(GIRDI, 1)[1] == "deneme-modeli"


def test_bozuk_json_bir_kez_yeniden_denenir(servis):
    servis.cevaplar = [yanit("{yarım kalan"), yanit({"oneriler": [ONERI]})]
    assert ai_servisi.oneri_iste(GIRDI, 1)[0] == [ONERI]
    assert len(servis.istekler) == 2


def test_groq_sema_hatasi_da_yeniden_denenir(servis):
    servis.cevaplar = [http_hatasi(400, b'{"error": {"code": "json_validate_failed"}}'),
                       yanit({"oneriler": [ONERI]})]
    assert ai_servisi.oneri_iste(GIRDI, 1)[0] == [ONERI]


@pytest.mark.parametrize("icerik", [
    "düz metin",
    {},
    {"oneriler": []},
    {"oneriler": [ONERI] * 4},
    {"oneriler": [{ad: deger for ad, deger in ONERI.items() if ad != "gerekce"}]},
    {"oneriler": [{ad: deger for ad, deger in ONERI.items() if ad != "uyari"}]},
    {"oneriler": [{**ONERI, "oneri": "x" * 201}]},
    {"oneriler": [{**ONERI, "gerekce": "  "}]},
    {"oneriler": [{**ONERI, "kullanilan_bilgiler": []}]},
])
def test_bicimi_bozuk_yanit_iki_denemeden_sonra_hata(servis, icerik):
    servis.cevaplar = [yanit(icerik), yanit(icerik)]
    with pytest.raises(ai_servisi.BozukYanit):
        ai_servisi.oneri_iste(GIRDI, 1)
    assert len(servis.istekler) == 2


@pytest.mark.parametrize("govde", [b"<html>", b"[]", b'{"choices": []}',
                                   b'{"choices": [{"message": {"content": null}}]}'])
def test_beklenmeyen_http_govdesi(servis, govde):
    servis.cevaplar = [io.BytesIO(govde), io.BytesIO(govde)]
    with pytest.raises(ai_servisi.BozukYanit):
        ai_servisi.oneri_iste(GIRDI, 1)


@pytest.mark.parametrize("cevap, tur", [
    (TimeoutError("süre doldu"), ai_servisi.Ulasilamadi),
    (urllib.error.URLError("bağlantı yok"), ai_servisi.Ulasilamadi),
    (ConnectionResetError(), ai_servisi.Ulasilamadi),
    (http_hatasi(500), ai_servisi.Ulasilamadi),
    (http_hatasi(401), ai_servisi.Ulasilamadi),
    (http_hatasi(400), ai_servisi.Ulasilamadi),
    (http_hatasi(429), ai_servisi.SinirAsildi),
])
def test_servis_hatasinda_yeniden_denenmez(servis, cevap, tur):
    servis.cevaplar = [cevap]
    with pytest.raises(tur):
        ai_servisi.oneri_iste(GIRDI, 1)
    assert len(servis.istekler) == 1


@pytest.mark.parametrize("ad, deger", [
    ("AI_ANAHTAR", ""), ("AI_MODEL", ""), ("AI_ADRES", ""), ("AI_ADRES", "file:///etc/passwd")])
def test_ayar_eksikse_istek_gitmez(servis, monkeypatch, ad, deger):
    monkeypatch.setenv(ad, deger)
    with pytest.raises(ai_servisi.AyarEksik):
        ai_servisi.oneri_iste(GIRDI, 1)
    assert servis.istekler == []


def test_hata_ve_gunlukte_anahtar_ve_hedef_yok(servis, caplog):
    caplog.set_level(logging.DEBUG)
    sizinti = f"Invalid header value b'Bearer {ANAHTAR}'"
    for cevap in (http_hatasi(401, ANAHTAR.encode()), ValueError(sizinti), OSError(sizinti)):
        servis.cevaplar = [cevap]
        with pytest.raises(ai_servisi.AIHatasi) as hata:
            ai_servisi.oneri_iste(GIRDI, 1)
        assert ANAHTAR not in str(hata.value)
    assert "AI hatası" in caplog.text
    assert ANAHTAR not in caplog.text
    assert GIRDI["hedef"] not in caplog.text


# ---------- İstek sınırı ----------

def test_ogrenci_siniri_ve_yeni_gun(servis, monkeypatch):
    servis.cevaplar = [yanit({"oneriler": [ONERI]}) for _ in range(12)]
    for _ in range(10):
        ai_servisi.oneri_iste(GIRDI, 1)
    with pytest.raises(ai_servisi.SinirAsildi):
        ai_servisi.oneri_iste(GIRDI, 1)
    assert len(servis.istekler) == 10
    ai_servisi.oneri_iste(GIRDI, 2)  # başka öğrencinin hakkı durur

    monkeypatch.setitem(ai_servisi.sayac, "gun", "dün")
    ai_servisi.oneri_iste(GIRDI, 1)


def test_toplam_sinir_yeniden_denemeleri_de_sayar(servis):
    servis.cevaplar = [yanit("bozuk") for _ in range(100)]
    for ogrenci_id in range(40):
        with pytest.raises(ai_servisi.BozukYanit):
            ai_servisi.oneri_iste(GIRDI, ogrenci_id)
    with pytest.raises(ai_servisi.SinirAsildi):
        ai_servisi.oneri_iste(GIRDI, 99)
    assert len(servis.istekler) == 80


# ---------- Ayar dosyası ve sahte yanıt ----------

def test_env_dosyasi_okunur(tmp_path, monkeypatch):
    dosya = tmp_path / ".env"
    dosya.write_text('\ufeff# açıklama\nAI_MODEL = "model-a"\nAI_ADRES=http://a/v1?x=1\n\nbozuk satır\n',
                     encoding="utf-8")
    monkeypatch.setattr(ai_servisi, "ENV_YOLU", dosya)
    assert ai_servisi.env_oku() == {"AI_MODEL": "model-a", "AI_ADRES": "http://a/v1?x=1"}
    monkeypatch.setenv("AI_MODEL", "model-b")  # ortam değişkeni önce gelir
    assert ai_servisi.ayar("AI_MODEL") == "model-b"


def test_sahte_yanit_dis_istek_yapmaz_ve_bicime_uyar(servis, monkeypatch):
    monkeypatch.setenv("AI_SAHTE", "1")
    oneriler, model = ai_servisi.oneri_iste(GIRDI, 1)
    assert model == "sahte-yanit"
    assert servis.istekler == []
    ai_servisi.AICikti.model_validate({"oneriler": oneriler})


def test_gercek_servis_hatasinda_sahte_yanita_gecilmez(servis):
    servis.cevaplar = [TimeoutError()]
    with pytest.raises(ai_servisi.Ulasilamadi):
        ai_servisi.oneri_iste(GIRDI, 1)


@pytest.mark.parametrize("deger, beklenen", [
    ("", 15), ("60", 60), ("120", 120), ("0", 15), ("121", 15), ("-5", 15), ("abc", 15),
])
def test_zaman_asimi_ayarlanabilir(monkeypatch, deger, beklenen):
    monkeypatch.setenv("AI_ZAMAN_ASIMI", deger)
    assert ai_servisi.zaman_asimi() == beklenen
