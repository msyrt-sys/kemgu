"""Bir seferde yalnız bir iddiayı boz. Başka hatayla düşen sınama geçmez."""
from collections import Counter

say = Counter()


def reddet(neden, denetle, *args):
    try:
        denetle(*args)
    except AssertionError as hata:
        assert hata.args and hata.args[0][0] == neden, hata
        say[neden] += 1
        return
    raise AssertionError(('sessiz bozma', neden))


def evre_boz(r, denetle):
    from evre import TAVAN
    denetle(r)
    if r[:2] in TAVAN:
        b = list(r)
        b[2] += TAVAN[r[:2]]
        b[6] += TAVAN[r[:2]]
        reddet('sabit', denetle, b)
    for i, neden in [(2, 'evre'), (3, 'evre'), (4, 'evre'), (5, 'evre'), (6, 'evre'),
                     (7, 'yazmaç'), (8, 'zil'), (10, 'süre')]:
        b = list(r)
        b[i] = -1
        reddet(neden, denetle, b)


def yoklama():
    from pathlib import Path
    import subprocess
    import sys
    from tempfile import TemporaryDirectory
    from evre import D, olc
    sys.path.insert(0, str(D.parent/'oshiz220'))
    from ortak import derle, kos

    with TemporaryDirectory(dir='build', prefix='yok247-') as td:
        w = Path(td)
        olc.yaz(w/'yok.kem', olc.oku(D/'yoklama.kem.in'))
        subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', w/'yok.kem'], check=True)
        olc.suruculer(w, False)
        for ad, eski, yeni, rc in [
            ('nvme', 've s.beklenen_us<1000 { ver cq_oku(s);', 've yanlış { ver cq_oku(s);', 4),
            ('nvme', 've s.beklenen_us<1000 { s.adim=37;', 've yanlış { s.adim=37;', 5),
            ('ahci', 's.adim=46;', 's.adim=40;', 15),
            ('ahci', 's.adim=47;', 's.adim=41;', 16),
        ]:
            p = w/'drivers'/ad/'cekirdek.kem'
            s = olc.oku(p)
            olc.yaz(p, olc.tek(s, eski, yeni))
            sonuc = kos(derle(w, 'yok.kem', 'boz'+str(rc)))
            assert sonuc == rc, (ad, sonuc, rc)
            olc.yaz(p, s)
            say['yoklama'] += 1
            print('YOKLAMA RED', ad, eski, rc)


if __name__ == '__main__':
    yoklama()
