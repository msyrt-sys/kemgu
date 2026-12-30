"""İlk proje zincirini yalnız yerel Linux arşivi ve sistem araçlarıyla sına."""
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

KOK = Path(__file__).resolve().parents[2]
PAKET = f"kemgu-ilk-1.0.0-aday1-{platform.machine()}-linux"


def dogrula(kosul, neden):
    if not kosul:
        raise ValueError(neden)


class Oturum:
    def __init__(self, oda):
        self.oda = oda
        ev = oda / "Boş ev"
        ev.mkdir()
        self.ortam = dict(HOME=str(ev), TMPDIR=str(oda), PATH=os.defpath, LC_ALL="C.UTF-8")
        subprocess.run(["clang", KOK / "tests/surum143/yalit.c", "-o", oda / "yalit"], check=True)
        ret = self.kos("cat", KOK / "Makefile")
        dogrula(ret.returncode == 1 and not ret.stdout and "Permission denied" in ret.stderr,
                "Depo okuması engellenmedi")

    def kos(self, *komut):
        return subprocess.run(["./yalit", *komut], cwd=self.oda, env=self.ortam,
                              stdin=subprocess.DEVNULL, capture_output=True,
                              encoding="utf-8", timeout=12)

    def adim(self, komut, beklenen=""):
        bas = monotonic()
        r = self.kos("/bin/sh", "-ec", komut)
        ms = (monotonic() - bas) * 1000
        print(f"{ms:8.2f} ms · {komut.splitlines()[0]} · rc={r.returncode} "
              f"· {r.stdout.rstrip() or 'sessiz'}", flush=True)
        dogrula((r.returncode, r.stdout, r.stderr) == (0, beklenen, ""), (komut, r))


def ilk(oturum):
    oturum.adim(f"tar -xzf {PAKET}.tar.gz")
    oturum.adim(f"cd {PAKET} && sha256sum --quiet -c SHA256SUMS")
    oturum.adim(f'./{PAKET}/kur.sh --hedef "$HOME/.local/kemgu"')
    oturum.ortam["PATH"] = oturum.ortam["HOME"] + "/.local/kemgu:" + os.defpath
    oturum.adim("kemgu surum", "1.0.0-aday1\n")
    oturum.adim('cp -R "$(dirname "$(readlink -f "$(command -v kemgu)")")/ornekler/proje" hesap')
    oturum.adim("kemgu derle hesap/ana.kem -o hesap/program")
    # python3 -c 'print(*(2*n - 2*n//10 for n in (15,20)))'
    oturum.adim("./hesap/program", "27\n36\n")
    oturum.adim("""cat > hesap/sina.kem <<'KEM'
kullan tutar::{toplam};
işlev main() -> tam32 {
    eğer toplam(15, 2) != 27 { ver 1; }
    yazdir_metin("İndirim geçti");
    ver 0;
}
KEM""")
    oturum.adim("kemgu calistir hesap/sina.kem", "İndirim geçti\n")
    oturum.adim("""grep '^genel işlev ' hesap/tutar.kem > hesap/API.md""")
    dogrula((oturum.oda / "hesap/API.md").read_text(encoding="utf-8") ==
            "genel işlev toplam(fiyat: tam32, adet: tam32) -> tam32 {\n", "Genel imza")


def komutlar(metin):
    # Her belge satırı yeni kabukta çalışır. Alıntılı çok satırlı
    # kaynaklar kapatma satırına kadar tek komutun parçasıdır.
    for blok in re.findall(r"^```shell\n(.*?)^```$", metin, re.M | re.S):
        satirlar = iter(blok.splitlines())
        for satir in satirlar:
            son = re.search(r"<<'(\w+)'$", satir)
            if son:
                for ek in satirlar:
                    satir += "\n" + ek
                    if ek == son[1]:
                        break
                else:
                    raise ValueError("Kaynak bloğu kapanmadı")
            yield satir


KOLI = ("# Koli sayısı\n"
        "koli_say(adet) 0 ile 999999 ürün için gereken altılı koli sayısını verir.\n")
FIYAT = ("# Gönderi ücreti\n"
         "ucret(sayi) 0 ile 166667 koli için 5 lira taban ve koli başına 7 lira alır.\n")


def projeler(oturum):
    # python3 -c 'from math import ceil; print(ceil(17/6),5+2*7,5+7*ceil(19/6))'
    beklenen = {
        "./arac/program 17": "3\n",
        "./kitaplik/program": "19\n",
        "./sevkiyat/program": "33\n",
        "(cd arac && make -s sina)": "Koli geçti\n",
        "(cd kitaplik && make -s sina)": "Fiyat geçti\n",
        "(cd sevkiyat && make -s sina)": "Sevkiyat geçti\n",
        "cat arac/API.md": KOLI,
        "cat kitaplik/API.md": FIYAT,
        "cat sevkiyat/API.md": KOLI + FIYAT,
    }
    metin = (KOK / "belgeler/Ilk_Proje.md").read_text(encoding="utf-8")
    for komut in komutlar(metin):
        oturum.adim(komut, beklenen.pop(komut, ""))
    dogrula(not beklenen, f"Eksik adımlar {list(beklenen)}")


def ana():
    bas = monotonic()
    with TemporaryDirectory(prefix="proje280-", dir="/tmp") as td:
        oda = Path(td).resolve()
        dogrula(not oda.is_relative_to(KOK), "Depo dışı dizin gerekli")
        subprocess.run([sys.executable, "-IB", KOK / "tools/kurulum/paket.py",
                        "--cikti", oda], check=True)
        dogrula(list(oda.iterdir()) == [oda / f"{PAKET}.tar.gz"], "Tek arşiv bekleniyor")
        oturum = Oturum(oda)
        ilk(oturum)
        projeler(oturum)
    print(f"PROJE280 OK · {monotonic()-bas:.2f} sn")


if __name__ == "__main__":
    ana()
