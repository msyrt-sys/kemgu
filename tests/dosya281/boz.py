"""Derleme ve zaman aşımını ret saymadan geçici masaüstü kopyasını boz."""
from pathlib import Path
from tempfile import TemporaryDirectory

from dosya import KAYNAK, UZUN, degis, denetle, ext_icerik, kos, m, oku
from dalga12_fat import Fat

BOZ = {
    'sirala': ('dosya_once(g.ad,dizi_al(xs,j-ara).ad)', 'yanlış'),
    'd2000_ac': ('dizi_boyut(xs)>=2048', 'dizi_boyut(xs)>=1024'),
    'salt_yaz': ('a.sonuc== -30 { t.dosya.ileti="Bölüm salt okunur"', 'a.sonuc== -30 { t.dosya.ileti="Disk dolu"'),
    'dolu': ('a.sonuc== -28 { t.dosya.ileti="Disk dolu"', 'a.sonuc== -28 { t.dosya.ileti="Yer var"'),
    'ilerleme': ('". Biten "', '". Kalan "'),
}


def reddet(kontrol, veri, beklenen):
    try:
        kontrol(veri)
    except AssertionError as hata:
        assert hata.args == (beklenen,), hata
        print('KIRMIZI', beklenen)
    else:
        raise AssertionError(('Sessiz bozma', beklenen))


def dene():
    s = oku(KAYNAK)
    for eski, yeni in BOZ.values():
        s = degis(s, eski, yeni)
    with TemporaryDirectory(dir='build', prefix='b281-') as td:
        w = Path(td).resolve()
        hata = kos(w, s)
        assert set(BOZ) <= set(hata), hata
        print('KIRMIZI', *hata)
        # Bağımsız okuyucular salt ad ve boy eşliğine razı olmamalı.
        fat = m.veri_fat(w/'disk.img')
        denetle(fat)
        ham = bytearray(fat.data)
        kume = fat.get('/AL')[UZUN][0]
        ham[(fat.first+(kume-2)*fat.spc)*512] ^= 1
        reddet(denetle, Fat(bytes(ham)), ('/AL', UZUN))
        kok = w/'son'
        ext_icerik(kok)
        (kok/'git/z.txt').write_bytes(b'x')
        reddet(ext_icerik, kok, 'git')
        (kok/'git/z.txt').write_bytes(b'z')
        (kok/'al/a.txt').unlink()
        reddet(ext_icerik, kok, 'al')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene()
