"""C111-001. Tek ön plan komutunda tur bölgesinin istekleri ve gerçek blokları."""
import argparse
import os
from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bekle import bekle
from omur105 import kos, cekirdek_derle
from omur112 import goruntu
from oturum111 import islemler, hucre


def dene(w, adet, iz):
    def derle(w, d, kaynak):
        cekirdek_derle(w, str(Path(__file__).with_name('iz.py').resolve()) if iz else d, kaynak)

    yer, once, ek = [], [], set()
    sira = 0

    def kaydet(c, n):
        nonlocal sira
        canli, bos, blok, sahip = bekle('Durgun yığın', lambda: goruntu(c), surec=c.p)
        alan = {a: b for a, (ad, b) in sahip.items() if ad == 'kabuk_tur_bolge'}
        print('KABUK140', n, canli, bos, len(alan), sum(alan.values()), flush=True)
        if iz:
            from iz import izle
            if not yer:
                yer.extend(izle((w/'ham.ll').read_text(encoding='utf-8'))[1])
            b = c.mem(c.symbols['izler140'], len(yer)*8)
            say = unpack(f'<{len(yer)}Q', b)
            if once:
                for ad, ilk, son in zip(yer, once, say):
                    if ilk != son:
                        print('İstek', son-ilk, ad)
            once[:] = say
            son = c.sayi('sira140')
            assert 0 <= son-sira <= 256
            kayit = unpack('<256Q', c.mem(c.symbols['bloklar140'], 2048))
            while sira < son:
                adres, no = kayit[sira%256:sira%256+2]
                if adres in alan:
                    print('Blok140', n, hex(adres), yer[no], flush=True)
                sira += 2
        return blok, set(alan)

    def acik(c, elf, http, *_):
        tur, olc = islemler(c, elf, http)
        # Konukta iş yapmadan aynı ölçeri iki kez çağır.
        assert olc() == olc()
        _, ilk = kaydet(c, 0)
        for n in range(1, adet+1):
            sonuc = tur()
            if n in {1, 2, 5, 10, 20, 40, 50, adet}:
                print('ELF', sonuc, flush=True)
                _, alan = kaydet(c, n)
        ek.update(alan-ilk)
        assert len(http.istek) == adet

    def kapali(c, *_):
        blok, _ = kaydet(c, 'kapalı')
        print('Ek bloklar', sorted(map(hex, ek)), 'canlı kalan', sorted(map(hex, ek & blok.keys())))
        assert not ek.intersection(blok)

    def guncel(c, x, y, *args, **kw):
        # Dalga 135 ortak başlık ve araç çubuğu. Glifler aynı.
        x, y = {(72, 68): (104, 72), (88, 76): (120, 104),
                (88, 100): (120, 160)}.get((x, y), (x, y))
        return hucre(c, x, y, *args, **kw)

    with patch('omur105.cekirdek_derle', derle), patch('oturum111.hucre', guncel):
        kos(w, 'build/codegen', False, 0, 0, islem=acik, smp=4, kapaninca=kapali)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--adet', type=int, default=60)
    p.add_argument('--iz', action='store_true')
    a = p.parse_args()
    assert a.adet > 0
    os.environ['KEMGU_TAHLIYE_ESIK'] = '65536'
    if a.iz:
        from hashlib import sha256
        kimlik = sha256(Path('build/codegen').read_bytes()+Path(__file__).with_name('iz.py').read_bytes()).hexdigest()[:16]
        os.environ['KEMGU_CEKIRDEK_ONBELLEK_KOK'] = 'build/k140-'+kimlik
    with TemporaryDirectory(dir='build', prefix='k140-') as tmp:
        dene(Path(tmp).resolve(), a.adet, a.iz)
