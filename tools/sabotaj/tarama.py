"""Elle eşlenmemiş kaynak düzenleyicilerini görünür kıl."""
from pathlib import Path
import re
import subprocess

from kalip import Kalip, oku

# Kaynak değişimi gibi görünen ama yalnız olay, ikili veri veya belge işleyenler.
VERI = {
    "tests/altin/sonuc_test.py", "tests/belge/karsilastir150.py", "tests/belge154/sabotaj.py",
    "tests/drivers/gizli/ret.py", "tests/drivers/uart/bozuk86.py", "tests/kabul155/kapi.py",
    "tests/qemu/dalga31_duzelt_kahin.py", "tests/qemu/dalga33_notlar_kahin.py",
    "tests/qemu/dalga50_oturum.py", "tests/qemu/masa100.py", "tests/qemu/sabotaj120.py",
    "tools/kapi/belge_baglari.py", "tools/kural/yuzey.py", "tools/derleme/bozma_taramasi.py",
}
ISLEM = re.compile(r"\.replace\(|\b(?:degis|degistir|tek|yama)\(|\bsed\s+.*s[/|#]|\b(?:g?sub)\(/")
IPUCU = re.compile(r"\.count\((?:once|eski|yer|aran|hedef|kalip|a\)|sabit)|"
                   r"\b(?:degis|degistir|yama)\(|\b(?:sabotaj|bozma)\b")
KAYNAK = re.compile(r"\.kem\b|\.c\b|\.S\b|selfhost/|\.ll\b|\.kemi\b")


def aday(yol, s):
    ad = Path(yol).stem.lower()
    if not (KAYNAK.search(s) or "sabotaj" in ad or "bozma" in ad):
        return
    if not ("sabotaj" in ad or "bozma" in ad or IPUCU.search(s)
            or re.search(r"\.(?:replace|count)\(['\"][^'\"]*(?:işlev|değişken|eğer|ver )", s)):
        return
    for no, satir in enumerate(s.splitlines(), 1):
        if satir.lstrip().startswith(("#", "def ", "//")) or not ISLEM.search(satir):
            continue
        yield Kalip(yol, no, "?", satir.strip(), "?", "?", sayiyor=False, bolum="aday",
                    neden="Üretilen metin veya dolaylı çağrı, hedef ve adet doğrulanamadı")


def tara(kayit):
    bilinen = {p.dosya for p in kayit}
    dosyalar = subprocess.check_output(["git", "ls-files", "-coz", "--exclude-standard", "--",
                                        "test/*.py", "tests/*.py", "tools/*.py", "test/*.sh",
                                        "tests/*.sh", "tools/*.sh", "*.mk", "Makefile"])
    for yol in sorted(set(dosyalar.decode().split("\0")) - bilinen - VERI):
        if not yol or yol.startswith(("tools/sabotaj/", "tests/sabotaj158/", "tools/g6/", "tools/kabul/")):
            continue
        if Path(yol).is_file():
            yield from aday(yol, oku(yol))
