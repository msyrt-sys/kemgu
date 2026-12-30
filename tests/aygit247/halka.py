"""İki başı gerçek aygıtta tek tek ve toplu tüket. Sayaçlar çağrıdan bağımsız."""
from pathlib import Path
from tempfile import TemporaryDirectory
from evre import D, olc
from boz import reddet
import re


def kaynak():
    s = olc.kaynak('virtio')
    surucu = olc.tek(olc.oku('drivers/virtio/blk_toplu.kem.in'), 'VT_DMA_TABANI', 'VERI238-DO_DATA')
    s = s[:s.index('işlev vaktar238(')]+surucu+'\n'+olc.oku(D/'halka.kem.in')+s[s.index('işlev main()'):]
    s = s[:s.index('    eğer vblk_kur(bar)')]+'''
    değişken q: VtKuyruk=VtKuyruk {bar:0,dma:0,kilitli:doğru};
    eşleş vt_kur(bar) { hata(e)=>{bm_yaz("VIRTIO HATA kur"); ver 1;} tamam(v)=>{q=v;} }
    eğer dma_frekans()<=0 { bm_yaz("VIRTIO HATA saat"); ver 1; }
    eğer değil halka247(&değişken q,yanlış) veya değil halka247(&değişken q,doğru) veya değil sinir247(&değişken q) {
        bm_yaz("VIRTIO HATA halka"); ver 1;
    }
    bm_yaz("VIRTIO OK"); ver 0;
}
'''
    return s


def denetle(iz):
    # Başlatma sırasındaki boş yoklamaları ilk istekten ayır.
    satirlar = iz.splitlines()
    ilk = next(i for i, x in enumerate(satirlar) if x.startswith('virtio_blk_handle_'))
    gruplar = []
    for x in satirlar[ilk-1:]:
        if x.startswith('virtio_queue_notify '):
            gruplar.append([])
        elif x.startswith('virtio_blk_req_complete '):
            assert x.endswith(' status 0'), ('durum', x)
            gruplar[-1].append('ok')
        else:
            m = re.search(r'handle_(read|write) .* sector (\d+) nsectors (\d+)$', x)
            assert m, ('biçim', x)
            gruplar[-1].append((m[1], int(m[2]), int(m[3])))
    bek = []
    for adet in (1, 2):
        for i in range(0, 12, adet):
            bek.append([('read', 8*(i+j), 8) for j in range(adet)]+['ok']*adet)
        bek.extend([[('write', 2048+8*adet, 8), 'ok'], ['ok']])
    bek.append([('read', 0, 1), 'ok'])
    assert len(gruplar) == len(bek), ('bildirim', gruplar)
    for g, b in zip(gruplar, bek):
        assert g.count('ok') == b.count('ok'), ('tamam', g)
        assert [x for x in g if x != 'ok'] == [x for x in b if x != 'ok'], ('istek', g)


def maliyet(xs):
    for i, x in enumerate(xs):
        kopya = x.get('drivers.ortak.bayt.bayt_ekle', 0)
        assert (kopya > 0) == (i < 7), ('kopya', i, kopya)
    def yaz(x):
        return sum(x.values())-x['vblk_gonder']-x.get('dma_soluklan', 0)
    once, sonra = yaz(xs[6]), yaz(xs[13])
    assert 0 < sonra*100 <= once*97, ('yazma', once, sonra)
    return once, sonra


def calistir():
    with TemporaryDirectory(dir='build', prefix='vt247-') as td:
        w = Path(td)
        tablo, aralik = olc.derle(w, 'virtio', False, kaynak())
        olc.sayac(w, tablo, aralik)
        olc.sifirla(w, tablo, 14)
        ilk, son = olc.imajlar()
        olc.yaz(w/'olay', 'virtio_queue_notify\nvirtio_blk_handle_read\nvirtio_blk_handle_write\nvirtio_blk_req_complete\n')
        olc.calistir(w, olc.komut(w, 'virtio')+['-trace', f'events={w}/olay,file={w}/iz', '-kernel', w/'k.elf'], ilk, b'VIRTIO OK')
        iz = olc.oku(w/'iz')
        denetle(iz)
        reddet('durum', denetle, iz.replace('status 0', 'status 1', 1))
        reddet('istek', denetle, iz.replace('sector 8 ', 'sector 9 ', 1))
        reddet('tamam', denetle, re.sub('virtio_blk_req_complete .*?\n', '', iz, count=1))
        reddet('bildirim', denetle, iz+'virtio_queue_notify fazladan\n')
        bas = 1048576+4096
        assert (w/'disk.img').read_bytes() == ilk[:bas]+son[bas:bas+4096]*2+ilk[bas+8192:]
        xs = olc.oku_sayac(w, tablo, 14)
        once, sonra = maliyet(xs)
        for neden, simge in [('kopya', 'drivers.ortak.bayt.bayt_ekle'), ('yazma', 'ek')]:
            bozuk = list(xs)
            bozuk[13] = dict(xs[13], **{simge: once})
            reddet(neden, maliyet, bozuk)
        print('VIRTIO247 OK zil 12 → 6, yazma', once, '→', sonra, 'iki FLUSH')


if __name__ == '__main__':
    calistir()
