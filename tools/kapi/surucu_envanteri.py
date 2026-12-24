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
IZIN = re.compile(
    r"Makefile|test/[^/]+\.sh|(?:tests(?!/derleyici/)|drivers|docs|runtime/mimari|tools/(?:kapi|kosucu)|"
    r"test/(?:ornekler|kullanici|olcum|kapi_haritasi\.d)|otomasyon/chatgpt)/.+|"
    r"belgeler/(?:KEMGU_OS_[^/]+|KAPI_YUZEY_HARITASI)\.md"
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=KOK, encoding="utf-8")


def kapsam84(yollar):
    yasak = sorted(y for y in yollar if not IZIN.fullmatch(y))
    if yasak:
        raise ValueError(f"Dalga 84 kapsam dışı yollar {yasak}")
    # İlk görev commit'indeki (36287d06) nesne. Sığ kopyada da denetlenir.
    if git("hash-object", GOREV).strip() != "3f4948b42e1d2a869b82025dc3d08e14c13807c0":
        raise ValueError(f"Görev dosyası değişti ({GOREV})")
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


def denetle(dalga):
    taban = git("merge-base", "origin/main", "HEAD").strip()
    yollar = set(git("diff", "--no-renames", "--name-only", "-z", taban, "--").split("\0")) - {""}
    # Eski envanterler aynı kapsam işlevini modül düzeyinde içe aktarıyor.
    # Yalnız bu görevde, aynı envanter ve PNG denetimlerine güncel listeyi ver.
    if GOREV85 in yollar or GOREV in yollar:
        def kapsam():
            return kapsam85(yollar) if GOREV85 in yollar else kapsam84(yollar)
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
