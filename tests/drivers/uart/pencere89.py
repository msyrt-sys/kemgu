"""Aynı hareketi iki ayrı konukta yap. Kapanıştaki gerçek FAT kaydını karşılaştır."""
from functools import partial
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import struct
import zlib

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, git, sol, tus, tikla, piksel_kahini, veri_fat
from bekle import bekle
from masa_ozet import arm_hazir

BOY = (1024, 768)


def durum(kayit, n):
    assert len(kayit) == 32 + 1080*n
    assert struct.unpack_from('<QQQ', kayit) == (0x333453414d4d454b, n, n)
    assert zlib.crc32(kayit[:-8]) == struct.unpack_from('<Q', kayit, len(kayit)-8)[0]
    return [struct.unpack_from('<6Q', kayit, 24+1080*i) for i in range(n)]


def dene(w, yol):
    with kabuk_ac(w/'vm', Path('build/kem_os.img').resolve(), True,
                  dosyalar={'ayarlar': {'sistem.cfg': b'ekran=1024x768\n'}}, ek=EK) as (c, q, _):
        c.yaz(b'baslat masaustu oturum\n')
        hazir = arm_hazir(c)[0]
        assert hazir == b'MASAUSTU HAZIR 1024x768', hazir
        kare, hucre = piksel_kahini(w, c, q)
        bas = partial(tus, q)

        def odak(x, y):
            hucre(x+8, y+4, 'Terminal', arka=0x326fb2)

        def renk(x, y, rgb):
            i = 3*(y*1024+x)
            bekle('Başlık veya kenar', lambda: kare()[2][i:i+3].hex(), lambda s: s == rgb,
                  surec=c.surec)

        def surukle(x, y, dx, dy):
            git(q, x, y, *BOY)
            sol(q, True)
            git(q, x+dx, y+dy, *BOY)
            sol(q, False)
            git(q, 990, 700, *BOY)

        odak(192, 128)
        if yol == 'yuk':
            for no in range(3, 33):
                bas('n', 'ctrl')
                odak(48+no*16, 40+no*8)
            bas('n', 'ctrl')
            bas('a')
            hucre(568, 340, 'a')
        else:
            if yol == 'klavye':
                bas('tab', 'alt')
            else:
                tikla(q, 98, 121, *BOY)
            odak(64, 64)
            if yol == 'klavye':
                bas('right', 'alt')
                bas('down', 'alt')
            else:
                surukle(120, 74, 8, 16)
            odak(72, 80)
            if yol == 'klavye':
                bas('right', 'alt', 'shift')
                bas('down', 'alt', 'shift')
            else:
                surukle(342, 238, 8, 16)
            renk(351, 255, '72839a')
            if yol == 'klavye':
                bas('f1')
            else:
                tikla(q, 800, 754, *BOY)
            hucre(104, 68, 'Ayarlar', arka=0x326fb2)
            if yol == 'klavye':
                for i, ad in enumerate(('Koyu tema', 'Duvar Varsayılan', 'Klavye Türkçe Q',
                                        'UTC farkı', 'Ağ DHCP', 'Sabit IPv4 adresi', 'RAMFB 1024x768'), 1):
                    bas('tab')
                    hucre(104, 92+16*i, ad, arka=0x285482)
                for x in (616, 636):
                    bas('tab')
                    renk(x, 68, 'ffffff')
                bas('ret')
            else:
                tikla(q, 644, 76, *BOY)
            odak(72, 80)
        c.yaz(b'q')
        c.bekle(ISTEM)
    kayit = veri_fat(w/'vm/disk.img').get('/AYARLAR/masa.dat')
    if yol == 'yuk':
        sira = durum(kayit, 32)
        assert sira[-1] == (1, 560, 296, 272, 160, 0)
        assert len(set(sira)) == 32
    else:
        assert durum(kayit, 2) == [(1, 192, 128, 272, 160, 0), (1, 72, 80, 280, 176, 0)]
    print('H6 durum', yol, sha256(kayit).hexdigest(), flush=True)
    return kayit


if __name__ == '__main__':
    sonuc = {}
    for yol in ['klavye', 'fare', 'yuk']:
        with TemporaryDirectory(dir='build', prefix='p89-') as tmp:
            sonuc[yol] = dene(Path(tmp).resolve(), yol)
    assert sonuc['klavye'] == sonuc['fare']
