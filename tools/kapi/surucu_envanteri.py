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
GOREV86 = "otomasyon/chatgpt/CODEX_GOREV_86.md"
IZIN86 = re.compile(
    r"Makefile|test/[^/]+_harness\.sh|belgeler/(?:KEMGU_OS_[^/]+|KAPI_YUZEY_HARITASI)\.md|"
    r"(?:tests(?!/derleyici/)|drivers|docs/drivers|boot|tools/(?:kapi|kosucu|yuk)|"
    r"runtime(?!/(?:kdl_runtime[^/]*\.c|kem_heap\.kem|kem_tahliye\.kem)$)|"
    r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+"
)
IZIN = re.compile(
    r"Makefile|test/[^/]+\.sh|(?:tests(?!/derleyici/)|drivers|docs|runtime/mimari|tools/(?:kapi|kosucu)|"
    r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+|"
    r"belgeler/(?:KEMGU_OS_[^/]+|KAPI_YUZEY_HARITASI)\.md"
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=KOK, encoding="utf-8")


def gorev84_dogrula():
    # İlk görev commit'indeki (36287d06) nesne. Sığ kopyada da denetlenir.
    if git("hash-object", GOREV).strip() != "3f4948b42e1d2a869b82025dc3d08e14c13807c0":
        raise ValueError(f"Görev dosyası değişti ({GOREV})")


def kapsam84(yollar):
    yasak = sorted(y for y in yollar if not IZIN.fullmatch(y))
    if yasak:
        raise ValueError(f"Dalga 84 kapsam dışı yollar {yasak}")
    gorev84_dogrula()
    return len(yollar)


def kapsam86(yollar):
    yasak = sorted(y for y in yollar if not IZIN86.fullmatch(y))
    if yasak:
        raise ValueError(f"Dalga 86 kapsam dışı yollar {yasak}")
    if git("hash-object", GOREV86).strip() != "fa7805efdc6f0bfed27424bab70c7bc67bad4f5b":
        raise ValueError(f"Görev dosyası değişti ({GOREV86})")
    if GOREV in yollar:
        gorev84_dogrula()
    return len(yollar)


def denetle(dalga):
    taban = git("merge-base", "origin/main", "HEAD").strip()
    yollar = set(git("diff", "--no-renames", "--name-only", "-z", taban, "--").split("\0")) - {""}
    # Eski envanterler aynı kapsam işlevini modül düzeyinde içe aktarıyor.
    # Yalnız bu görevde, aynı envanter ve PNG denetimlerine güncel listeyi ver.
    if GOREV86 in yollar or GOREV in yollar:
        def kapsam():
            return kapsam86(yollar) if GOREV86 in yollar else kapsam84(yollar)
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
