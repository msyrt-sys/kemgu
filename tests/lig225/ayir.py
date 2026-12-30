"""Yalnız lig217'nin sabit, önce denetimli çalıştırılan girdilerinde okuma maliyetleri."""
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lig217'))
from lig import calistir, hazirla, kem, oku, yaz, cevir, bagla
from olc import tablo
from deney import duzelt

# Hızlı kopyadaki okuma sırası. Karar ağacında A iki p, B dolaylı x.
# BFS'de z[v] ve z[u], Huffman'da iki ayrı kuyruğun başı.
SIRA = {'karar': 'ABAC', 'bfs': 'CABDAB', 'huffman': 'ABAB'}
AD = '@kdl.alk.i32('


def deneme(ir, kol):
    oku32 = re.search(r'^define internal i32 @kdl\.alk\.i32\(.*?^}', ir, re.S | re.M)[0]
    ad = '@deney225('
    def islev(m):
        if m[1] not in SIRA:
            return m[0]
        sec = SIRA[m[1]]
        if m[0].count(AD) != len(sec):
            raise ValueError(m[1])
        it = iter(sec)
        return re.sub(re.escape(AD), lambda _: ad if next(it) in kol else AD, m[0])
    govde = re.sub(r'^define i32 @(\w+)\([^\n]*\{\n.*?^}', islev, ir, flags=re.S | re.M)
    return govde+'\n'+duzelt(oku32, 'S').replace(AD, ad)+'\n'


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='ayir225-') as td:
        d = Path(td)
        hazirla(d, [2], list(SIRA))
        ll = kem(d)
        exe = bagla(d, 'K', cevir(d, 'K', ll))
        for is_adi in SIRA:
            calistir(exe, is_adi, 2)
        kollar = {'K': ll}
        for kol in ['A', 'B', 'AB', 'ABCD']:
            kollar[kol] = d/(kol+'.ll')
            yaz(kollar[kol], deneme(oku(ll), kol))
        tablo(d, kollar, list(SIRA), [2], 81)
