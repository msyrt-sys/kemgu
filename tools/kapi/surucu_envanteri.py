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
GOREV85 = "otomasyon/chatgpt/CODEX_GOREV_85.md"
IZIN85 = re.compile(
    r"(?:README|CONTRIBUTING|BADGES|BARE_METAL_DESTEK|NOTES_TRACK_B|PROGRESS|KIRMIZI_QUEUE)\.md|"
    r"belgeler/(?!KEMGU_1\.0_Hedefi\.md)(?:arsiv/)?[^/]+\.md|"
    r"(?:tests(?!/derleyici/)|drivers|docs|tools/(?:kapi|kosucu|g6)|"
    r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+|"
    r"test/[^/]+_harness\.sh|Makefile|boot/(?:kilavuz|masa_yardim|kabuk_yardim)\.dat"
)
GOREV88 = "otomasyon/chatgpt/CODEX_GOREV_88.md"
TABAN88 = "f3246262f804e14c8dacc7d4a391b688643a616c"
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


def kapsam85(yollar):
    if git("hash-object", GOREV85).strip() != "54bcc1a13572b9c22d080c0cc87f1b03e8f35283":
        raise ValueError(f"Görev dosyası değişti ({GOREV85})")
    yasak = {y for y in yollar if not IZIN85.fullmatch(y)}
    # 7209d5b1 tabanından gelen tek kapsam dışı dosya 84 ile aynı kalmalı.
    miras = "runtime/mimari/x86_64/kem_guc_hw.kem"
    if GOREV in yollar:
        kapsam84({GOREV})
        if miras in yasak and git("hash-object", miras).strip() == "68c9636a414852e5ac8bf96b02bd9a43edd1e433":
            yasak.remove(miras)
    if yasak:
        raise ValueError(f"Dalga 85 kapsam dışı yollar {sorted(yasak)}")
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


def kapsam88(yollar):
    # 86 ve 88 aynı izin listesine sahip. 85'ten devralınan diğer
    # belgelerin ve araçların hem içeriği hem dosya kipi sabit kalmalı.
    if git("hash-object", GOREV88).strip() != "1c0279f615b8a20ca87826434b54630e28e980a1":
        raise ValueError(f"Görev dosyası değişti ({GOREV88})")
    if GOREV85 in yollar:
        kapsam85({GOREV85})
    if GOREV86 in yollar:
        kapsam86({GOREV86})
    if GOREV in yollar:
        gorev84_dogrula()
    dis = sorted(y for y in yollar if not IZIN86.fullmatch(y))
    if dis:
        fark = git("diff", "--no-renames", "--name-only", "-z", TABAN88, "--", *dis)
        if fark:
            raise ValueError(f"Dalga 88 kapsam dışı yollar {fark.split(chr(0))[:-1]}")
    return len(yollar)


def denetle(dalga):
    taban = git("merge-base", "origin/main", "HEAD").strip()
    yollar = set(git("diff", "--no-renames", "--name-only", "-z", taban, "--").split("\0")) - {""}
    # Eski envanterler aynı kapsam işlevini modül düzeyinde içe aktarıyor.
    # Yalnız bu görevde, aynı envanter ve PNG denetimlerine güncel listeyi ver.
    for gorev, kontrol in ((GOREV88, kapsam88), (GOREV86, kapsam86),
                           (GOREV85, kapsam85), (GOREV, kapsam84)):
        if gorev in yollar:
            def kapsam():
                return kontrol(yollar)
            dalga43_envanter.kapsam = dalga44_envanter.kapsam = kapsam
            break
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
