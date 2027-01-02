"""Belge kodunu kendi bağlamında --check ile, kütüphane belgesindeki sonuç yorumlarını koşarak sına."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from ornek_denetle import KOD, kaynaklari_yaz
import sonuc_yorumu

KOK = Path(__file__).resolve().parents[2]
sys.path.extend(str(KOK / d) for d in ("tests/qemu", "tests/stdlib"))
from surec_elf import ORTAK, KEMGU_TUTAMAC_RT
from ortak import kutuphane

BLOK = re.compile(r"^ *(?P<cit>`{3,}|~{3,})[ \t]*(\S*)[^\n]*\n(.*?)^ *(?P=cit)[ \t]*$", re.M | re.S)
RET = re.compile(rf"<!-- ret ({KOD})(?: satir=(\d+))? -->")


def bloklar(yol, metin):
    for m in BLOK.finditer(metin):
        satir = metin.count("\n", 0, m.start()) + 1
        once = metin[:m.start()].rstrip().rsplit("\n", 1)[-1]
        yield satir, m[2], m[3], once


def baglam(yol, kod, once):
    program = re.fullmatch(r"<!-- program: (\w+) -->", once)
    if program and yol.name == "KEMGU_OS_Program_Yazma.md":
        # surec_elf.derle içindeki olağan x86 kullanıcı programı.
        ad = program[1] + ".kem"
        yollar = [*ORTAK, KEMGU_TUTAMAC_RT, "runtime/kullanici/ortak/kem_dosya_parca.kem"]
        parca = Path("runtime/kullanici/x86_64/parcalar") / ad
        if parca.is_file():
            yollar.append(parca)
        return "\n".join([*(Path(p).read_text(encoding="utf-8") for p in yollar), kod]), ["--mimari", "x86_64-none"]
    if yol.parent == Path("belgeler/stdlib"):
        return kutuphane(yol.stem) + "\n" + kod, []
    return kod, []


def imza(yol, kod):
    # İmza tek başına program değildir. Tüm satırı modül kaynağıyla eşleştir.
    kaynak = kutuphane(yol.stem)
    basliklar = re.findall(r"^(?:genel )?(?:işlev [^{]+|yapı [^}]+})", kaynak, re.M)
    bilinen = {" ".join(s.split()) for s in basliklar}
    for satir in kod.strip().split("\n"):
        if " ".join(satir.split()) not in bilinen:
            return f"modülde imza yok: {satir}"


def kontrol(yol, kod, once, tur="kemgu"):
    if not kod.strip():
        return "boş örnek"
    if tur == "imza":
        return imza(yol, kod)
    ham = kod
    if tur == "kemgu-govde":
        kod = "işlev deneme() {\n" + kod + "}\n"
    ret = RET.fullmatch(once)
    if once.startswith("<!-- ret") and not ret:
        return "bozuk ret etiketi"
    kaynak, ek = baglam(yol, kod, once)
    with TemporaryDirectory(dir="build", prefix="ornek154-") as td:
        ana = kaynaklari_yaz(kaynak, Path(td))
        komut = [shutil.which("build/kemgu") or "build/kemgu", "--check", *ek, ana]
        sonuc = subprocess.run(komut, encoding="utf-8", stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=10)
        if ret:
            if sonuc.returncode == 1 and re.search(rf"^hata\[{ret[1]}\]:", sonuc.stdout, re.M):
                if ret[2]:
                    komut[1] = "--checkdump"
                    dokum = subprocess.check_output(komut, encoding="utf-8", timeout=10)
                    if not re.search(rf"^{ret[1]}\t{ret[2]}\t\d+$", dokum, re.M):
                        return f"ret satırı {ret[2]} bekleniyor, gelen {dokum.strip()}"
                return
        elif not sonuc.returncode:
            if yol.parent == Path("belgeler/stdlib"):
                return sonuc_yorumu.denetle(yol.stem, kutuphane(yol.stem), ham, tur)
            return
        return f"beklenen {ret[1] if ret else 'kabul'}, rc={sonuc.returncode} {sonuc.stdout.strip()}"
