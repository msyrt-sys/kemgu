"""43/44 ekran ve mutasyon kâhinlerini etkin görevin yol listesiyle çalıştır."""
from pathlib import Path
import re
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/codex"))
import dalga43_envanter
import dalga44_envanter

SURUCU = (r"(?:tests(?!/derleyici/)|drivers|docs/drivers|boot|tools/(?:kapi|kosucu|yuk)|"
          r"runtime(?!/(?:kdl_runtime[^/]*\.c|kem_heap\.kem|kem_tahliye\.kem)$)|"
          r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+")
KOK_DOSYA = r"Makefile|test/[^/]+_harness\.sh|belgeler/(?:KEMGU_OS_[^/]+|KAPI_YUZEY_HARITASI)\.md"
# dalga: (görev dosyasının ilk commit'indeki nesnesi, izin verilen yollar). Sığ kopyada da denetlenir.
DALGALAR = {
    84: ("3f4948b42e1d2a869b82025dc3d08e14c13807c0",
         r"Makefile|test/[^/]+\.sh|(?:tests(?!/derleyici/)|drivers|docs|runtime/mimari|tools/(?:kapi|kosucu)|"
         r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+|"
         r"belgeler/(?:KEMGU_OS_[^/]+|KAPI_YUZEY_HARITASI)\.md"),
    85: ("54bcc1a13572b9c22d080c0cc87f1b03e8f35283",
         r"(?:README|CONTRIBUTING|BADGES|BARE_METAL_DESTEK|NOTES_TRACK_B|PROGRESS|KIRMIZI_QUEUE)\.md|"
         r"belgeler/(?!KEMGU_1\.0_Hedefi\.md)(?:arsiv/)?[^/]+\.md|"
         r"(?:tests(?!/derleyici/)|drivers|docs|tools/(?:kapi|kosucu|g6)|"
         r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+|"
         r"test/[^/]+_harness\.sh|Makefile|boot/(?:kilavuz|masa_yardim|kabuk_yardim)\.dat"),
    86: ("fa7805efdc6f0bfed27424bab70c7bc67bad4f5b", SURUCU + "|" + KOK_DOSYA),
    # B.8, KAPSAM satırına ek olarak iki kart belgesini adıyla istiyor.
    87: ("b30cab7e5f137d318d2301dbf9eb5c9a69582dd9", SURUCU + "|" + KOK_DOSYA +
         r"|belgeler/(?:ARM64_Fiziksel_Donanim_Kontrol_Listesi|KEMGU_Raspberry_Pi)\.md"),
    90: ("81a442e5a0d0bff9ea9d59a79c205c2f6306d3e3",
         r"(?:stdlib|kütüphane|test/(?:stdlib|ornekler|kapi_haritasi\.d)|tests/stdlib|"
         r"belgeler/(?:kitap|stdlib)|tools/(?:belge|kapi)|otomasyon/chatgpt)/.+|"
         r"tests/drivers/mk/90-[^/]+\.mk|docs/drivers/codex90_[^/]+|belgeler/KAPI_YUZEY_HARITASI\.md"),
    88: ("1c0279f615b8a20ca87826434b54630e28e980a1", SURUCU + "|" + KOK_DOSYA),
    91: ("fee43ab24a49d2619fb5cb794d91fe7d5a69e37c",
         r"(?:tools/(?:donusum|kapi)|tests/derleyici/donusum|test/kapi_haritasi\.d|otomasyon/chatgpt)/.+|"
         r"tests/drivers/mk/91-[^/]+\.mk|docs/drivers/codex91_[^/]+|belgeler/KAPI_YUZEY_HARITASI\.md"),
    92: ("144afdcfadfeb0e1d8869848979e2c3324fa4f72",
         r"README\.md|belgeler/(?:(?:kurulum|kullanici|kitap|surum)/.+|KAPI_YUZEY_HARITASI\.md)|"
         r"boot/(?:kilavuz|masa_yardim|kabuk_yardim)\.dat|tests/drivers/mk/92-[^/]+\.mk|"
         r"docs/drivers/codex92_[^/]+|(?:tests/belge|tools/belge|test/kapi_haritasi\.d|tools/kapi|otomasyon/chatgpt)/.+"),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=KOK, encoding="utf-8")


def gorev(n):
    return f"otomasyon/chatgpt/CODEX_GOREV_{n}.md"


def etkin(yollar):
    return [n for n in DALGALAR if gorev(n) in yollar]


def kapsam_denetle(yollar):
    dalgalar = etkin(yollar)
    for n in dalgalar:
        if git("hash-object", gorev(n)).strip() != DALGALAR[n][0]:
            raise ValueError(f"Görev dosyası değişti ({gorev(n)})")
    # Kapsam tek dalganın kendi dalı için tanımlıdır. Derleyici dalında dalga yoktur, birleştirme dalında birden çoktur.
    if len(dalgalar) != 1:
        return len(yollar)
    izin = re.compile(DALGALAR[dalgalar[0]][1])
    yasak = sorted(y for y in yollar if not izin.fullmatch(y))
    if yasak:
        raise ValueError(f"Dalga {dalgalar} kapsam dışı yollar {yasak}")
    return len(yollar)


def denetle(dalga):
    taban = git("merge-base", "origin/main", "HEAD").strip()
    yollar = set(git("diff", "--no-renames", "--name-only", "-z", taban, "--").split("\0")) - {""}
    # Eski envanterler aynı kapsam işlevini modül düzeyinde içe aktarıyor.
    # Yalnız bu görevde, aynı envanter ve PNG denetimlerine güncel listeyi ver.
    def kapsam():
        return kapsam_denetle(yollar)
    dalga43_envanter.kapsam = dalga44_envanter.kapsam = kapsam
    if dalga == "43":
        dalga43_envanter.denetle(dalga43_envanter.BELGE)
    elif dalga == "44":
        dalga44_envanter.denetle(dalga44_envanter.BELGE, False)
    else:
        raise ValueError(f"Bilinmeyen envanter {dalga}")


if __name__ == "__main__":
    try:
        denetle(sys.argv[1])
    except ValueError as hata:
        raise SystemExit(str(hata))
