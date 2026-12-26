"""Taslağın sürüm işaretlerini ve her maddede anılan gerçek make hedeflerini denetle."""
from pathlib import Path
import re

from make_tarifleri import tarifleri_oku

KOK = Path(__file__).resolve().parents[2]
NOTLAR = KOK/'belgeler/SURUM_NOTLARI_1.0.md'
SURUM = re.compile(r'[1-9][0-9]*\.(?:0|[1-9][0-9]*)(?:\.[1-9][0-9]*)?')
BOLUMLER = ('Kurulum ve desteklenen sanal donanım', 'Kullanım', 'Bilinen sınırlar', 'Sürüm numarası')


def denetle(metin, hedefler):
    bas, *satirlar = metin.splitlines()
    ad = NOTLAR.stem.removeprefix('SURUM_NOTLARI_')
    assert SURUM.fullmatch(ad) and bas == f'# KEMGU {ad} sürüm notları (taslak)'
    bolumler = {}
    for s in filter(None, satirlar):
        if s.startswith('## '):
            assert s[3:] not in bolumler
            bolumler[s[3:]] = []
            continue
        assert s.startswith('- ') and bolumler, s
        es = re.search(r'\((`[a-z0-9_]+`(?:, `[a-z0-9_]+`)*)\)$', s)
        assert es, ('Kapısız madde', s)
        for hedef in es[1].replace('`', '').split(', '):
            assert hedef in hedefler and hedefler[hedef].komut, ('Eksik kapı', hedef)
        bolumler[next(reversed(bolumler))].append(s)
    assert tuple(bolumler) == BOLUMLER and all(bolumler.values())
    kural = bolumler[BOLUMLER[-1]][0]
    assert re.findall(r'`([0-9.]+)`', kural) == [ad, ad+'.1']
    assert SURUM.fullmatch(ad+'.1') and not any(map(SURUM.fullmatch, (ad+'.0', '01.0', '1.00', '1')))
    print('Sürüm taslağı', ad, sum(map(len, bolumler.values())), 'madde, kapı adları geçerli')


if __name__ == '__main__':
    denetle(NOTLAR.read_text(encoding='utf-8'), tarifleri_oku(KOK))
