"""1f77e80c üzerinde ölçülen hızlı yol ile aynı 22 olayın toplamını karşılaştır."""
from pathlib import Path
from tempfile import TemporaryDirectory

from cizim135 import kos, OLAY


def butce(taban, yeni):
    assert set(taban) == set(yeni) == set(OLAY)
    for ad, (piksel, glif) in taban.items():
        p, g = yeni[ad][:2]
        assert (p > 0, g > 0) == (piksel > 0, glif > 0), ad
        print(ad, p-piksel, g-glif)
    for i, ad in enumerate(('piksel', 'glif')):
        once = sum(v[i] for v in taban.values())
        sonra = sum(v[i] for v in yeni.values())
        print(ad, once, sonra, round(100*(sonra/once-1), 3))
        assert sonra*100 <= once*105, ad


def main():
    yol = Path('tests/drivers/masa139/taban.tsv')
    veri = yol.read_text(encoding='utf-8').splitlines()[1:]
    taban = {ad: (int(p), int(g)) for ad, p, g in (s.split('\t') for s in veri)}
    assert len(veri) == len(taban) == 22
    with TemporaryDirectory(dir='build', prefix='butce139-') as td:
        butce(taban, kos(Path(td).resolve(), True))


if __name__ == '__main__':
    main()
