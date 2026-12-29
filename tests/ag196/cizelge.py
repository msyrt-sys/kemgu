"""İki --iz çıktısını ilk kapsayıcı ACK üzerinden paket başına eşle."""
import argparse
from pathlib import Path
import re


def satirlar(yol):
    for satir in yol.read_text(encoding='utf-8').splitlines():
        m = re.fullmatch(r'(\d+) (\w+) (-?\d+) (-?\d+)', satir)
        if m:
            t, ad, x, y = m.groups()
            yield int(t), ad, int(x), int(y)


def cizelge(ad, yol):
    olay = list(satirlar(yol))
    assert olay[0] == (0, 'çağrı', 78, 4096) and olay[-1][1:] == ('dön', 79, 1)
    assert all(a[0] <= b[0] for a, b in zip(olay, olay[1:]))
    bekleyen = []
    giden = []
    onaylar = []
    for t, tur, x, y in olay:
        if tur == 'hazır':
            # Bu bağlantıda seçenek yok, 20 baytlık son kesit boş ACK.
            bekleyen.append((t, x, y-20))
        elif tur in ('bildir', 'toplu'):
            assert len(bekleyen) == (1 if tur == 'bildir' else x)
            giden.extend((*p, t) for p in bekleyen if p[2])
            bekleyen.clear()
        elif tur == 'rx':
            al = t
        elif tur == 'işle':
            isle = t
        elif tur == 'ack':
            assert al <= isle <= t
            onaylar.append((al, isle, t, x))
    assert not bekleyen and sum(p[2] for p in giden) == 32768
    for i, (hazir, son, n, bildir) in enumerate(giden, 1):
        al, isle, ack, _ = next(p for p in onaylar if p[0] >= bildir and (p[3]-son) % 2**32 < 2**31)
        iade = next(t for t, tur, _, _ in olay if tur == 'iade' and t >= bildir)

        def ilk(aranan):
            return next((t for t, tur, _, _ in olay if tur == aranan and bildir <= t <= ack), '-')

        print(ad, i, n, son, hazir, bildir, iade, ilk('kesme'), ilk('uyan'), al, isle, ack, sep='\t')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('once', type=Path)
    p.add_argument('sonra', type=Path)
    a = p.parse_args()
    print('imaj', 'paket', 'bayt', 'sonraki', 'hazır', 'bildir', 'iade', 'kesme', 'uyan', 'rx', 'işle', 'ack', sep='\t')
    cizelge('önce', a.once)
    cizelge('sonra', a.sonra)
