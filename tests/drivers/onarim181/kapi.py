"""Üretim gövdelerini yerel saat, aygıt ve kullanıcı belleği modellerine bağla."""
from pathlib import Path
import subprocess
import tempfile

DIZIN = Path(__file__).parent
ARM = Path("runtime/mimari/arm64")
X86 = Path("runtime/mimari/x86_64")


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def kes(s, bas, son):
    i = s.index(bas)
    return s[i:s.index(son, i)]


def govde(s, ad):
    i = s.index("işlev " + ad + "(")
    return s[i:s.index("\n}", i)+2] + "\n"


def dene(ad, kod):
    with tempfile.TemporaryDirectory(dir="build", prefix="onarim181-") as yer:
        dosya = Path(yer) / (ad + ".kem")
        dosya.write_text(kod, encoding="utf-8", newline="")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", dosya], check=True, timeout=60)


def x86():
    s = govde(oku(X86 / "kem_apic_hw.kem"), "smp_baslat")
    dene("sipi", oku(DIZIN / "sipi.kem.in") + s[s.index("        no = 1;"):])


if __name__ == "__main__":
    x86()
