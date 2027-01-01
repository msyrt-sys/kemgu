"""239 ret kümesi için LSP'den bağımsız konumlar ve iletiler üret."""
from pathlib import Path
import re
import sys

sys.path.insert(0, "tests/tani269")
from puan import katalog, kos, satirlar, yaz


def konum(s, sat, sut):
    i = int(sat) - 1
    on = s.split("\n")[i].encode()[:int(sut)-1].decode()
    return dict(line=i, character=len(on.encode("utf-16-le")) // 2)


def ornekler(kok):
    kat = katalog()
    sonuc = []
    for _, ad, tur, kod, yer in satirlar(Path("docs/drivers/codex239_sonuc.tsv")):
        if tur != "ret":
            continue
        d = kok / str(len(sonuc))
        d.mkdir()
        ana = yaz(d, kat[ad]).resolve()
        r = kos("build/kemgu", "--check", ana)
        ilk = r.stderr.decode().replace("\r\n", "\n").split("\n\n")[0]
        m = re.search(r"^hata\[(\w+)\]: (.*?)\n  --> (.*):(\d+):(\d+)\n", ilk, re.S | re.M)
        if (r.returncode != 1 or not m or m[1] != kod
                or f"{kod}:{m[4]}:{m[5]}" != yer.split(",")[0]):
            raise ValueError((ad, r.returncode, ilk))
        yol = Path(m[3])
        if yol != ana and yol not in [d / a for a in kat[ad].moduller]:
            raise ValueError((ad, yol))
        s = yol.read_bytes().decode()
        ileti = m[2] + "".join("\n"+a for a in ilk.splitlines()
                               if a.startswith(("  Yardım:", "  Not:", "  Bildirim:")))
        ikinci = re.search(r"^  Bildirim: (\d+):(\d+)$", ilk, re.M)
        sonuc.append(dict(ad=ad, kod=kod, yol=str(yol), ana=str(ana), ileti=ileti,
                          yer=konum(s, m[4], m[5]),
                          ikinci=konum(s, *ikinci.groups()) if ikinci else None))
    if (len(sonuc), len({x["ad"] for x in sonuc}), sum(bool(x["ikinci"]) for x in sonuc),
            sum("  Yardım:" in x["ileti"] for x in sonuc)) != (264, 264, 17, 12):
        raise ValueError("Ret, bildirim veya yardım sayısı değişti")
    return sonuc
