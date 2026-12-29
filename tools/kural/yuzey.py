"""Altın, garanti, dil tanımı ve bağımsız korpusların ortak ölçüm yüzeyi."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
import json
import lzma
import re
import subprocess
import sys

sys.path[:0] = ["tools/altin", "tools/derleme", "tools/belge"]
import cikti
import dil_denetle
import garanti
import ornek_denetle
import sonuc


# İkinci kip barındırılan hedeftir: dizi erişimi orada satır içi, çıplak hedefte çalışma zamanı çağrısıdır (D-1120).
IR_KIP = {"--llvm": "arm64", "--llvm-konak": "x86_64"}


@dataclass(frozen=True)
class Deney:
    ad: str
    yol: Path
    kip: str = "--checkdump"
    cagri: int = 0

    def kos(self, der, kural=""):
        if self.cagri and kural == f",{self.cagri},":
            kural = "cagri" + kural
        secim = ["--kural", kural] if kural else []
        hedef = [] if self.kip == "--bagimliliklar" else ["--mimari", IR_KIP.get(self.kip, "arm64")]
        p = subprocess.run([der, *secim, self.kip.removesuffix("-konak"), *hedef, self.yol], capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=45)
        if p.returncode not in ((0,) if self.kip == "--checkdump" else (0, 1)):
            raise ValueError(f"{self.ad} {self.kip} {kural} rc={p.returncode} {p.stderr[-240:]!r}")
        if self.kip == "--checkdump" and not re.fullmatch(
                rb'OK\r?\n|(?:[A-Z]+\d+[a-z]?\t\d+\t\d+\r?\n)+', p.stdout):
            raise ValueError(f"{self.ad} döküm {p.stdout[:240]!r}")
        if self.kip == "--arayuz" and not (p.stdout.startswith(b"KEMGU-ARAYUZ\t") if p.returncode == 0 else not p.stdout):
            raise ValueError(f"{self.ad} arayüz hükmü ile çıktı uyuşmuyor")
        return p.returncode, p.stdout, p.stderr


def yuzey(td):
    yollar = set(sonuc.kaynaklar())
    bag = set()
    for yol, kip in cikti.girdiler():
        yollar.add(yol)
        if kip == "bağımlılık":
            bag.add(yol)
    for tablo in [sonuc.TABLO, cikti.TABLO]:
        for s in tablo.read_text(encoding="utf-8").splitlines()[1:]:
            yollar.add(Path(s.split("\t")[0]))
    yollar.update(Path("test").glob("*_korpus/**/*.kem"))
    for yol in sorted(yollar):
        if yol.is_relative_to("test/kural_korpus"):
            continue
        if not yol.is_file():
            raise ValueError(f"Kaynak yok {yol}")
        yield Deney(yol.as_posix(), yol)
        if yol in bag:
            yield Deney(yol.as_posix(), yol, "--bagimliliklar")
    pr = garanti.programlar()
    satirlar = garanti.TABLO.read_text(encoding="utf-8").splitlines()
    if set(pr) != {s.rsplit("\t", 1)[0] for s in satirlar if s and not s.startswith("#")}:
        raise ValueError("Garanti tablosu programlarla uyuşmuyor")
    (td / "lib.kem").write_text(garanti.LIB, encoding="utf-8")
    for i, (ad, kaynak) in enumerate(pr.items()):
        yol = td / f"g{i}.kem"
        yol.write_text(kaynak, encoding="utf-8")
        yield Deney("garanti/" + ad.replace("\t", "/"), yol)
    for k, ornekler in dil_denetle.oku(dil_denetle.TANIM.read_text(encoding="utf-8")).items():
        for i, (o, _) in enumerate(ornekler):
            dizin = td / f"{k}-{i}"
            dizin.mkdir()
            yield Deney("dil/" + dizin.name, ornek_denetle.kaynaklari_yaz(o.kaynak, dizin))


def donmus(td):
    # Altın bozma taraması yalnız tanı dökümünü karşılaştırır.
    with lzma.open("test/altin/bozma.jsonl.xz", "rt", encoding="utf-8") as f:
        for i, satir in enumerate(f):
            yol = td / f"b_{i:05d}.kem"
            yol.write_text(json.loads(satir)["kaynak"], encoding="utf-8")
            yield Deney(f"bozma/{i}", yol)


def sirali(havuz, islev, girdiler):
    # Python 3.12 map bütün işleri baştan kuyruğa ekler. Sırayı koru,
    # bir seferde en çok 128 bekleyen iş ve sonuç tut.
    bekleyen = deque()
    for girdi in girdiler:
        if len(bekleyen) == 128:
            yield bekleyen.popleft().result()
        bekleyen.append(havuz.submit(islev, girdi))
    while bekleyen:
        yield bekleyen.popleft().result()


def esitlik(asli, kopya, deneyler, isci):
    def karsilastir(d):
        once = d.kos(asli)
        if once != d.kos(kopya):
            raise ValueError(f"Sıfır sabotaj farkı {d.ad} {d.kip}")
        if d.kip == "--checkdump":
            return once
    dokumler, ir = {}, []
    with ThreadPoolExecutor(isci) as havuz:
        for d, sonuc in zip(deneyler, sirali(havuz, karsilastir, deneyler), strict=True):
            if sonuc is None:
                continue
            if sonuc[1].strip() != b"OK":
                # Konum tabanında tekrar çalıştırmak yerine birebir doğrulanmış baytları tut.
                dokumler[d] = sonuc
            elif not d.ad.startswith("bozma/"):
                ir.append(Deney(d.ad, d.yol, "--llvm"))
        ir += [Deney(d.ad, d.yol, "--llvm-konak") for d in ir if d.yol.is_relative_to("test/cg_korpus")
               and "satıriçi_asm" not in d.yol.read_text(encoding="utf-8")]
        list(sirali(havuz, karsilastir, ir))
    print(f"Bayt eşitliği {len(deneyler)} tanı/bağımlılık + {len(ir)} IR", flush=True)
    return deneyler + ir, dokumler
