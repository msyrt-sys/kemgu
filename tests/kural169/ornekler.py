"""Kitapta ve sürüm notunda kullanılan kısa yazımları tam program içinde sına."""
import csv
from dataclasses import dataclass
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/belge"))
from ornek_denetle import Ornek, dene, kaynaklari_yaz

TABLO = Path("docs/drivers/codex169_kurallar.tsv")
KITAP = Path("belgeler/kitap")
NOT = Path("belgeler/Surum_Notlari_1.0.md")


@dataclass(frozen=True)
class Gecis:
    kod: str
    yol: Path
    ders: Path
    eski: str
    yeni: str
    cikti: str
    tanilar: str

    def metinler(self):
        kaynak = self.yol.read_text(encoding="utf-8")
        # İmza değiştiğinde yeni çağıranın hata vermesi, eski bildirimin
        # hangi kurala takıldığını gizlememeli.
        bildirim = kaynak.partition("\n// Önerinin kullanımı\n")[0]
        if bildirim.count(self.yeni) != 1 or self.eski == self.yeni:
            raise ValueError(f"{self.yol} önerisi tek bir yeri göstermeli.")
        return bildirim.replace(self.yeni, self.eski), kaynak


def kayitlar():
    with TABLO.open(encoding="utf-8", newline="") as f:
        kayitlar = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    # Dalga tabanındaki LOOP farkının benzersiz numaraları. Kapıda Git gerekmez.
    araliklar = [(1400, 1427), (1440, 1448), (1460, 1470), (1480, 1485),
                 (1500, 1509), (1520, 1535), (1540, 1540)]
    beklenen = {f"D-{n}" for a, b in araliklar for n in range(a, b + 1)}
    if {k["kayıt"] for k in kayitlar} != beklenen:
        raise ValueError("Ölçüm tablosunda 81 farklı kayıt bekleniyor.")
    return kayitlar


def gecisler():
    sonuc = []
    for k in kayitlar():
        if k["değişim"] == "ret":
            ders, = KITAP.glob(k["ders"] + "-*.md")
            sonuc.append(Gecis(k["kod"], Path(k["örnek"]), ders, k["eski yazım"],
                                k["öneri"], k["çıktı"], k["şimdi"]))
    if len({g.yol for g in sonuc}) != len(sonuc) or {g.yol for g in sonuc} != set(
            Path("tests/kural169/ornek").glob("*.kem")):
        raise ValueError("Ölçüm tablosuyla örnek dosyaları bire bir eşleşmiyor.")
    return sonuc


def tanilar(derleyici, metin, dizin):
    ana = kaynaklari_yaz(metin, dizin)
    sonuc = subprocess.run([derleyici, "--check", ana], capture_output=True,
                           encoding="utf-8", timeout=10)
    kodlar = re.findall(r"^hata\[(\w+)\]:", sonuc.stdout + sonuc.stderr, re.M)
    return sonuc.returncode, ",".join(kodlar)


def sina(g, onceki=None):
    eski, yeni = g.metinler()
    with tempfile.TemporaryDirectory(dir="build") as td:
        dizin = Path(td)
        if onceki and tanilar(onceki, eski, dizin) != (0, ""):
            raise ValueError(f"{g.yol} önceki derleyicide kabul edilmedi.")
        rc, gelen = tanilar(shutil.which("build/codegen") or "build/codegen", eski, dizin)
        if (rc, gelen) != (1, g.tanilar) or gelen.split(",")[0] != g.kod:
            raise ValueError(f"{g.yol} için {g.kod} bekleniyor. Gelen {gelen}, çıkış {rc}.")
        try:
            dene(Ornek(str(g.yol), yeni, "kos", "0", g.cikti + "\n"), "codegen", dizin)
        except (ValueError, subprocess.SubprocessError) as hata:
            raise ValueError(f"{g.yol} önerisi başarısız. {hata}") from hata


if __name__ == "__main__":
    ornekler = gecisler()
    for ornek in ornekler:
        sina(ornek, *sys.argv[1:])
    print(f"{len(ornekler)} ret ve öneri çifti geçti.")
