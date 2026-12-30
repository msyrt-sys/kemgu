"""Git geçmişi veya Linux çekirdeği gerektirmeyen kısa QEMU kapısı."""
import struct
from time import monotonic
from olc251 import Path, TemporaryDirectory, derle, kos, ext2, fat32, SATIR
from iz251 import olaylar
from kahin import icerik

# Taban ölçümüne göre, kazanımların bir kısmını koruyan komut sınırları.
# 5000 girdili ext2 yazıcısı tabanda desteklenmiyor. Reddi konuk denetler.
TAVAN = {
    'ext2-1-ac': 31000,
    'ext2-100-ac': 125000,
    'fat32-5000-liste': 17000000,
    'ext2-100-olustur': 550000,
    'ext2-100-sil': 320000,
    'ext2-5000-ac': 5100000,
    'ext2-5000-liste': 8500000,
    'fat32-1-olustur': 390000,
    'fat32-1-sil': 300000,
    'fat32-5000-olustur': 25000000,
    'fat32-5000-sil': 22000000,
}
# python3 -B tests/fs251/iz251.py ile iki sürümdeki 100 işlemin ortak sayıları.
OLAY = dict(ext2Y=513, fatY=317, ext2F=212, fatF=194)


def olcum(say):
    assert list(say) == SATIR, 'pencere'
    for k, n in say.items():
        assert 0 < n <= TAVAN.get(k, float('inf')), (k, n)


SIRA = "364feb4ad45d6b9c80ebb16a45227a576713df9953c0f9b2abdb71965071a65d"


def iz(olay):
    say, sira = olay
    assert say == OLAY, say
    assert sira == SIRA, sira


def reddet(f, *arg):
    try:
        f(*arg)
    except AssertionError:
        return 1
    raise AssertionError(('sessiz bozma', f.__name__))


def kapi():
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k251-') as td:
        w = Path(td)
        ex, fa = ext2(w), fat32(w)
        t = derle(w/'olc')
        say = kos(w/'olc', ex, fa, t)
        olcum(say)
        red = reddet(olcum, dict(list(say.items())[1:]))
        for k, sinir in TAVAN.items():
            red += reddet(olcum, dict(say, **{k:sinir+1}))
        d = w/'iz'
        derle(d, yuk='iz')
        kos(d, ex, fa, None, 251, 100)
        p = d/'iz.son'
        iz(olaylar(p, ex, fa))
        sonuc = icerik(d, 251, 100)
        for k, n in OLAY.items():
            red += reddet(iz, (dict(OLAY, **{k:n-1}), SIRA))
        # İlk boşaltmayı bir önceki yazmanın önüne al. Son imaj ve sayılar değişmez.
        veri = p.read_bytes()
        i = 0
        once = 0
        while struct.unpack_from('<I', veri, i+4)[0]:
            once, i = i, i+8+struct.unpack_from('<I', veri, i+4)[0]
        p.write_bytes(veri[:once]+veri[i:i+8]+veri[once:i]+veri[i+8:])
        fark = olaylar(p, ex, fa)
        assert fark[0] == OLAY
        red += reddet(iz, fark)
        p.write_bytes(veri)
        red += reddet(icerik, d, 252, 100)
        # İmajı ve izi ayrı ayrı boz. Kayıp son yazma ve eksik başlık da geçemez.
        for yol in (d/'ext2.son', d/'sektor.son', p):
            b = yol.read_bytes()
            yol.write_bytes(b[:-1] if yol == p else b[:-1]+bytes([b[-1]^1]))
            red += reddet(olaylar, p, ex, fa)
            yol.write_bytes(b)
        print('FS251 OK', len(say), 'pencere', dict(sonuc), OLAY, red, 'bozma',
              round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    kapi()
