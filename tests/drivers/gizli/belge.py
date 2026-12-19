"""Deney belgesindeki sayıların ve komutların protokolle tutarlılığı."""
from pathlib import Path
import sys


def maliyet(n):
    assert 1 <= n <= 2**20
    parca = 1+(n+1023)//1024
    return parca, 5+n+32*parca, 5+n+(40+16+16)*parca


def denetle(kok, donanim=False):
    ana = (kok/'belgeler/Gizli_Hat.md').read_text(encoding='utf-8')
    for ad in ('gizli sec otp a', 'gizli dinle 6600', 'gizli durum',
               'gizli gonder 192.0.2.2 6600 Merhaba', 'gizli dosya', 'KGDEFTER1',
               'İmleci geri almayın', 'Trafik', '64 KiB', '1024 çerçevede'):
        assert ad in ana, ad
    for n in (1, 7, 1024, 1025, 65536, 1048576):
        parca, harcama, udp = maliyet(n)
        assert f'| {n} | {parca} | {harcama} | {16*parca} | {udp} |' in ana
    if donanim:
        g6 = (kok/'docs/drivers/g6_dalga66_sinama.md').read_text(encoding='utf-8')
        assert 'hostfwd=udp:10.57.0.1:6600-:6600' in g6
        kalan = 2**21
        for n in (len(b'Merhaba'), 2**20):
            sira, harcama, _ = maliyet(n)
            kalan -= harcama
            assert f'GIZLI kalan AB BA {kalan} 2097152' in g6
            assert f'GIZLI sira ret neden {sira} 0 0' in g6
    print('Gizli Hat belge denetimi OK')


if __name__ == '__main__':
    denetle(Path('.'), '--g6' in sys.argv)
