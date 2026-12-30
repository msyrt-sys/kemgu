"""Geçmişsiz kapıda kayıtlı DMA özetleri, --taban ile bire bir eski/yeni iz."""
import sys
from evre import olc, kur
from kapi import iz_boz, BOZMA
from esle import TUR, esle


def calistir(taban=False):
    BOZMA.clear()
    bek = dict(l.split('\t') for l in olc.oku(olc.D/'taban.tsv').splitlines())
    toplam = bosaltma = 0
    for ad in TUR:
        say, ozet = esle(ad, taban=taban, dene=iz_boz, yukle=kur)
        assert ozet == bek[ad], ('iz', ad)
        toplam += sum(say.values())
        bosaltma += say['F']
    assert (toplam, bosaltma) == (100000, 9085)
    print('IZ247 OK', toplam, bosaltma)


if __name__ == '__main__':
    calistir('--taban' in sys.argv)
