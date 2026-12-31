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
    "tools/altin/sonuc.py", "tools/derleme/modul_cifti.py", "tools/derleme/dilsinama110_olcek.py",
    "tools/kapi/belge_baglari.py", "tools/kural/yuzey.py", "tools/derleme/bozma_taramasi.py",
}
ISLEM = re.compile(r"\.replace\(|\b(?:degis|degistir|tek|yama)\(|\bsed\s+.*s[/|#]|\b(?:g?sub)\(/")
IPUCU = re.compile(r"\.count\((?:once|eski|yer|aran|hedef|kalip|a\)|sabit)|"
                   r"\b(?:degis|degistir|yama)\(|\b(?:sabotaj|bozma)\b")
KAYNAK = re.compile(r"\.kem\b|\.c\b|\.S\b|selfhost/|\.ll\b|\.kemi\b")


def aday(yol, s):
    ad = Path(yol).stem.lower()
    betik = yol.endswith((".sh", ".mk")) or ad == "makefile"
    if not (KAYNAK.search(s) or "sabotaj" in ad or "bozma" in ad):
        return
    ham = not yol.startswith("tools/codex/") and re.search(r"\b(?:kod|s|metin|kaynak|konuk)\.replace\(", s)
    if not (betik or (ham and ".write_" in s and ".read_" in s) or "sabotaj" in ad or "bozma" in ad or IPUCU.search(s)
            or re.search(r"\.(?:replace|count)\(['\"][^'\"]*(?:işlev|değişken|eğer|ver )", s)):
        return
    for no, satir in enumerate(s.splitlines(), 1):
        if satir.lstrip().startswith(("#", "def ", "//")) or not ISLEM.search(satir):
            continue
        if betik and re.search(r"\|\s*(?:grep|sed)\b", satir) and " > " not in satir:
            continue
        if betik and not re.search(r"\.replace\(|\b(?:degis|degistir|yama)\(|\.kem\b|\$kaynak|\$hedef", satir):
            # Tanıların boşluk ve satır sonu düzenlemesi kaynak değişikliği değildir.
            continue
        if yol == "tools/kapi/hedef131.py" and "işlev main" not in satir:
            # Make komutu, yol ve nesne listesini ayrıştıran yardımcılar.
            continue
        neden = {
            "tools/codex/dalga4_kapi.py": "Hedef ve iki metin komut satırından geliyor",
            "test/kucuk142/olcum.py": "Sayaçlar geçici LLVM işlevlerine ekleniyor",
            "test/buyume124/aile.py": "Boyuta göre büyüyen iç içe program üretimi",
            "test/modulhiz130/kapi.py": "Ölçüm anında üretilen modül grafiği",
            "tests/birim96/duzenle.py": "Rastgele modül düzenleme işlemi",
            "tests/birim96/uret.py": "Üretilen birim örneği ve seçilen işlem",
            "tools/donusum/uret.py": "Üretecin seçtiği dönüşüm kuralı",
            "tools/kapi/hedef131.py": "Make hedeflerinden oluşturulan birleşik girişler",
            "tools/derleme/deney112.py": "Seçilen C programı veya üretilmiş LLVM işlevi",
        }.get(yol, "Dolaylı çağrı, hedef ve adet doğrulanamadı")
        yield Kalip(yol, no, "?", satir.strip(), "?", "?", sayiyor=False, bolum="aday", neden=neden)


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
