"""olc.mk ile kaydedilen alt make tariflerini hedef başına topla."""
from collections import defaultdict
from pathlib import Path
import sys


def oku(yol):
    sureler = defaultdict(list)
    for satir in yol.read_text(encoding="utf-8").splitlines():
        if not satir.startswith("1 "):
            continue
        _, hedef, duvar, kullanici, sistem, rc = satir.split()
        if rc != "0":
            raise ValueError(f"{hedef} başarısız, çıkış {rc}")
        if "/" not in hedef:
            sureler[hedef].append((float(duvar), float(kullanici), float(sistem)))
    taban = Path(__file__).with_name("taban.tsv").read_text(encoding="utf-8")
    hedefler = {s.split("\t")[0] for s in taban.splitlines() if not s.startswith("#")}
    # İki eski tarifin komutu artık yalnız alt hedeflerinde.
    for eski, parcalar in (("hedef131-kanit", ("boz131", "eslik131")),
                           ("calistir_kesirli132", ("uzun132", "asan132"))):
        if all("konak267-" + ad in sureler for ad in parcalar):
            hedefler.remove(eski)
    if any(h.startswith("konak267-") for h in sureler):
        hedefler.update(f"konak267-depo-{i}" for i in range(4))
        hedefler.update(f"konak267-boz{lig}-{i}" for lig in (198, 202) for i in range(2))
        hedefler.add("konak267-olcum215")
        hedefler.update("konak267-215-" + ad for ad in "regex dosya json metin sayi dizi".split())
    if hedefler - sureler.keys():
        raise ValueError(f"Eksik ölçüm {hedefler - sureler.keys()}")
    for hedef, satirlar in sorted(sureler.items()):
        t, u, s = map(sum, zip(*satirlar))
        oran = f"{100*(u+s)/t:.1f}" if t else "-"
        yield yol.stem, hedef, len(satirlar), f"{t:.2f}", f"{u:.2f}", f"{s:.2f}", oran


if __name__ == "__main__":
    print("koşu\thedef\tsatır\tduvar_sn\tkullanıcı_sn\tsistem_sn\tişlemci_%")
    for yol in sys.argv[1:]:
        for satir in oku(Path(yol)):
            print(*satir, sep="\t")
