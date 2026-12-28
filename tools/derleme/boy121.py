"""KEMGU'nun metin IR'ında seçilmiş gövdeleri ve özel sabitleri bayt olarak say."""
from collections import Counter
from pathlib import Path
import re
import sys

AD = rb'@(?:"[^"]+"|[-a-zA-Z$._0-9]+)'
GOVDE = re.compile(rb'^define [^\n]*?(' + AD + rb')\([^\n]*\n.*?^\}\n', re.M | re.S)
SABIT = re.compile(rb'^(@\.str\.[^ ]+) = private [^\n]*constant [^\n]+\n', re.M)


def olc(ir):
    # Bildirim, yorum ve metin içindeki @ad kullanıma sayılmaz. Adresi alınan işlev canlıdır.
    satirlar = re.sub(rb'^(?:declare |;).*$', b'', ir, flags=re.M)
    satirlar = re.sub(rb' c"[^"\n]*"', b'', satirlar)
    adet = Counter(re.findall(AD, satirlar))
    govde = list(GOVDE.finditer(ir))
    assert len(govde) == len(re.findall(rb'^define ', ir, re.M)) > 0
    tekrar = []
    bos = []
    ozel = []
    gorulen = set()
    for m in govde:
        ad = m[1]
        if b'$' in ad and not ad.endswith(b'$boy') and ad in gorulen:
            tekrar.append(m)
        gorulen.add(ad)
        if adet[ad] == 1 and ad not in (b'@main', b'@kullanici_main'):
            bos.append(m)
            if ad.startswith(b'@drivers.') or m[0].startswith(b'define internal '):
                ozel.append(m)
    metin = [m for m in SABIT.finditer(ir) if adet[m[1]] == 1]
    return len(govde), (tekrar, bos, metin, ozel)


if __name__ == "__main__":
    for yol in map(Path, sys.argv[1:]):
        veri = yol.read_bytes()
        n, gruplar = olc(veri)
        print(yol, len(veri), n)
        for ad, grup in zip(("tekrar", "atıfsız", "metin", "iç veya sürücü"), gruplar):
            boy = sum(len(m[0]) for m in grup)
            print(ad, len(grup), boy, round(100 * boy / len(veri), 3))
