"""Derleyiciyi yalnız tanı ve ağaç dökümü için süre ve bellek sınırıyla çağır."""
from pathlib import Path
import re
import shutil

from tools.derleme import sinirli


def bellek():
    bilgi = Path("/proc/meminfo")
    if bilgi.exists() and int(re.search(r"MemAvailable:\s+(\d+)", bilgi.read_text(encoding="utf-8"))[1]) < 10 * 1024**2:
        raise RuntimeError("Derleme için kullanılabilir bellek 10 GiB altında")


class Derleyici:
    def __init__(self, dizin):
        self.ikili = shutil.which("build/codegen")
        if not self.ikili:
            raise FileNotFoundError("build/codegen")
        self.yol = Path(dizin) / "program.kem"
        tablo = Path("belgeler/dil/tani.md").read_text(encoding="utf-8")
        satirlar = re.findall(r"^\| (\w+\d[a-z]?) \| (.+)$", tablo, re.M)
        self.tum = {k for k, _ in satirlar}
        # P318b ve yinelenen niteleyici de ayrıştırma aşamasında verilir.
        self.soz = {k for k, satir in satirlar if k.startswith("P") or k == "RT006"
                    or (k.startswith("L") and "[DT-SOZ-" in satir)}

    def kos(self, yol, kip):
        bellek()
        p = sinirli.kos([self.ikili, kip, yol], 90)
        if p.kod or p.durum or not p.cikti:
            raise RuntimeError((yol, kip, p.kod, p.durum, p.hata[:250]))
        return p.cikti.decode("utf-8").splitlines()

    def tani(self, yol):
        satirlar = self.kos(yol, "--checkdump")
        if satirlar == ["OK"]:
            return set()
        kodlar = set()
        for satir in satirlar:
            m = re.fullmatch(r"(\w+)\t\d+\t\d+", satir)
            if not m or m[1] not in self.tum:
                raise ValueError((yol, "Bilinmeyen tanı", satir))
            kodlar.add(m[1])
        return kodlar

    def dene(self, kaynak):
        self.yol.write_bytes(kaynak.encode("utf-8"))
        return self.tani(self.yol) & self.soz

    def dogrula(self):
        for kaynak, kod, red in [
            ("işlev f(){}", "", False), ("işlev f(){ver 1}", "P090", True),
            ("işlev f(){a;}", "T002", False), ("işlev f()->tam32{ver doğru;}", "T020", False),
            ("işlev f(){0x;}", "L013", True), ("işlev f(x:Dizi<A,B>){}", "P318b", True),
            ("gerçekzamanlı gerçekzamanlı işlev f(){}", "RT006", True),
        ]:
            sonuc = self.dene(kaynak)
            if bool(sonuc) != red or self.tani(self.yol) != ({kod} if kod else set()):
                raise ValueError(("Tanı ayrımı", kaynak, kod, sonuc))
