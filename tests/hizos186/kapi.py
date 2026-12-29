"""Tek vCPU'da TCG komutları, QMP aygıt sayaçları ve veri bütünlüğü."""
import argparse
from collections import Counter
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from olc import AG, girdi, programlar, sunucu
from yas115 import Sayac


def io(q):
    s, = [d['stats'] for d in q.call('query-blockstats') if d.get('device') == 'd0']
    return Counter({k: s[k] for k in ('rd_operations', 'rd_bytes', 'wr_operations', 'flush_operations')})


def kos(w, imaj):
    elf = programlar(w, ('sinir',))
    say = Sayac(w, imaj.with_suffix('.elf'))
    hatalar = []
    with kabuk_ac(w/'q', imaj, dosyalar={'bin': elf, **girdi()}, ek=('-no-reboot', *say.ek), ag=AG) as (c, q, _):
        assert len(q.call('query-cpus-fast')) == 1
        for ad in ('cpu', 'disk', 'dizin', 'ag'):
            once = say.oku()
            ilk = io(q)
            if ad == 'ag':
                with sunucu() as port:
                    b = c.komut(f'baslat is {port}', sure=20)
            else:
                b = c.komut('baslat is '+ad, sure=20)
            isler = io(q)-ilk
            sayim = Counter({k.split('/')[-1]: v for k, v in say.fark(once).items()})
            print(ad, b, isler, sum(sayim.values()), sayim.most_common(6), flush=True)
            c.komut('sonuc', b'0\n')
            if ad == 'cpu':
                # Derleyici ael_ayir gövdesini ael_sayfa içine de açabiliyor.
                sayfa = sayim['ael_sayfa']+sayim['ael_ayir']
                if not 0 < sayfa < 4000000:
                    hatalar.append(('sayfa', sayfa))
                if not 0 < sayim['afd_boru_bayt'] < 4000000:
                    hatalar.append(('boru', sayim['afd_boru_bayt']))
            if ad == 'disk':
                assert isler['rd_bytes'] >= 2*(1048576+4096)
                if not 0 < isler['rd_operations'] <= 200:
                    hatalar.append(('okuma', isler['rd_operations']))
            if ad == 'dizin':
                if not 0 < isler['rd_operations'] <= 80:
                    hatalar.append(('dizin', isler['rd_operations']))
                # Dört oluşturma ve silme çiftinin kirli, veri ve temiz evreleri.
                assert isler['wr_operations'] == 56 and isler['flush_operations'] == 32
        for _ in range(2):
            c.komut('baslat sinir', b'')
            c.komut('sonuc', b'0\n')
        c.komut('yaz /ev/deneme bir', b'')
        c.komut('cat /ev/deneme', b'bir\n')
        c.komut('sil /ev/deneme', b'')
        c.komut('yaz /ev/deneme iki', b'')
        c.komut('cat /ev/deneme', b'iki\n')
        assert not hatalar, hatalar
    print('HIZOS186 OK')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--imaj', type=Path, default=Path('build/kem_os.img'))
    a = p.parse_args()
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='s186-') as w:
        kos(Path(w).resolve(), a.imaj)
