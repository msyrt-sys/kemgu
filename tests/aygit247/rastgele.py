"""Virtio için iki bağımsız microvm, gerçek aygıt izi ve sektör kâhini."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from evre import D, olc
import halka
from boz import reddet


def kaynak(adet):
    s = halka.kaynak()
    s = s[:s.index('işlev halka247(')]+olc.oku(D/'rastgele.kem.in').replace('ADET', str(adet))+s[s.index('işlev main()'):]
    return s[:s.index('    eğer değil halka247(')]+'''
    eğer değil iz247(&değişken q) { bm_yaz("VIRTIO HATA iz"); ver 1; }
    bm_yaz("VIRTIO OK"); ver 0;
}
'''


def model(tohum, adet):
    desen = [bytes((i+31*j)&255 for j in range(512)) for i in range(257)]
    ilk = b''.join(desen[1:])
    t = tohum+247
    iz = [('read', 0)]
    for _ in range(adet):
        t = (t*1664525+1013904223)&0xffffffff
        l = 1+((t >> 12)&255)
        if t % 11 == 0:
            iz.append(('flush', 0))
        elif t % 11 <= 5:
            iz.append(('read', l))
        else:
            iz.append(('write', l))
            desen[l] = bytes((t+31*j)&255 for j in range(512))
    return iz, ilk, b''.join(desen[1:])


def coz(iz):
    # Başlıksız tamamlanma, salt OK dönen FLUSH. Başlıklar çağrı
    # sırasındadır, tamamlanmalar ise aynı grupta ters gelebilir.
    komut = []
    bekleyen = set()
    for satir in iz.splitlines():
        m = re.search(r'req (\S+) (.*)$', satir)
        assert m, satir
        no, son = m.groups()
        if satir.startswith('virtio_blk_req_complete '):
            assert son == 'status 0', satir
            if no in bekleyen:
                bekleyen.remove(no)
            else:
                assert not bekleyen
                komut.append(('flush', 0))
        else:
            assert no not in bekleyen
            bekleyen.add(no)
            istek = re.fullmatch(r'sector (\d+) nsectors 1', son)
            assert istek
            komut.append((satir.split()[0].removeprefix('virtio_blk_handle_'), int(istek[1])))
    assert not bekleyen
    return komut


def denetle(iz, bek, disk, son):
    assert iz == bek, ('sıra', len(iz), len(bek))
    assert disk == son, ('veri',)


def calistir(adet=1000, tekrar=1):
    flush = 0
    with TemporaryDirectory(dir='build', prefix='iz247-') as td:
        w = Path(td)
        olc.derle(w, 'virtio', False, kaynak(adet))
        olc.yaz(w/'olay', 'virtio_blk_handle_read\nvirtio_blk_handle_write\nvirtio_blk_req_complete\n')
        argv = olc.komut(w, 'virtio')
        argv = argv[:argv.index('-plugin')]+['-trace', f'events={w}/olay,file={w}/iz', '-kernel', w/'k.elf']
        for t in range(tekrar):
            bek, ilk, son = model(t, adet)
            flush += bek.count(('flush', 0))
            for kip in (0, 1):
                (w/'iz').unlink(missing_ok=True)
                bas = bytes([t, kip])+bytes(510)
                olc.calistir(w, argv, bas+ilk, b'VIRTIO OK')
                iz = coz(olc.oku(w/'iz'))
                disk = (w/'disk.img').read_bytes()
                denetle(iz, bek, disk, bas+son)
                if t == 0:
                    i = iz.index(('flush', 0))
                    reddet('sıra', denetle, iz[:i]+iz[i+1:], bek, disk, bas+son)
                    reddet('sıra', denetle, iz[:i]+iz[i+1:]+[iz[i]], bek, disk, bas+son)
                    reddet('veri', denetle, iz, bek, disk[:-1], bas+son)
    print('VIRTIO IZ247 OK', adet*tekrar, 'istek', flush, 'FLUSH')


if __name__ == '__main__':
    calistir(10000, 10 if '--uzun' in sys.argv else 1)
