"""43/44 ekran ve mutasyon kâhinlerini etkin görevin yol listesiyle çalıştır."""
from pathlib import Path
import re
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/codex"))
import dalga43_envanter
import dalga44_envanter

GOREV = "otomasyon/chatgpt/CODEX_GOREV_84.md"
GOREV87 = "otomasyon/chatgpt/CODEX_GOREV_87.md"
# B.8 iki kart belgesini ayrıca sayar. Diğer belgeler KAPSAM ile sınırlı.
IZIN87 = re.compile(
    r"Makefile|test/[^/]+_harness\.sh|(?:tests(?!/derleyici/)|drivers|boot|docs/drivers|"
    r"runtime(?!/kdl_runtime[^/]*\.c$|/kem_(?:heap|tahliye)\.kem$)|tools/(?:kapi|kosucu|yuk)|"
    r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+|"
    r"belgeler/(?:KEMGU_OS_[^/]+|KAPI_YUZEY_HARITASI|ARM64_Fiziksel_Donanim_Kontrol_Listesi|KEMGU_Raspberry_Pi)\.md"
)
IZIN = re.compile(
    r"Makefile|test/[^/]+\.sh|(?:tests(?!/derleyici/)|drivers|docs|runtime/mimari|tools/(?:kapi|kosucu)|"
    r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+|"
    r"belgeler/(?:KEMGU_OS_[^/]+|KAPI_YUZEY_HARITASI)\.md"
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=KOK, encoding="utf-8")


def gorevi_dogrula(gorev, beklenen):
    # İlk görev commit'indeki nesne. Sığ kopyada da denetlenir.
    if git("hash-object", gorev).strip() != beklenen:
        raise ValueError(f"Görev dosyası değişti ({gorev})")


def kapsam84(yollar):
    yasak = sorted(y for y in yollar if not IZIN.fullmatch(y))
    if yasak:
        raise ValueError(f"Dalga 84 kapsam dışı yollar {yasak}")
    gorevi_dogrula(GOREV, "3f4948b42e1d2a869b82025dc3d08e14c13807c0")
    return len(yollar)


def kapsam87(yollar):
    yasak = sorted(y for y in yollar if not IZIN87.fullmatch(y))
    if yasak:
        raise ValueError(f"Dalga 87 kapsam dışı yollar {yasak}")
    gorevi_dogrula(GOREV87, "b30cab7e5f137d318d2301dbf9eb5c9a69582dd9")
    if GOREV in yollar:
        gorevi_dogrula(GOREV, "3f4948b42e1d2a869b82025dc3d08e14c13807c0")
    return len(yollar)


def denetle(dalga):
    taban = git("merge-base", "origin/main", "HEAD").strip()
    yollar = set(git("diff", "--no-renames", "--name-only", "-z", taban, "--").split("\0")) - {""}
    # Eski envanterler aynı kapsam işlevini modül düzeyinde içe aktarıyor.
    # Yalnız bu görevde, aynı envanter ve PNG denetimlerine güncel listeyi ver.
    if GOREV87 in yollar or GOREV in yollar:
        def kapsam():
            return kapsam87(yollar) if GOREV87 in yollar else kapsam84(yollar)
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
