"""Hizasız x86 kopyasını konuk ELF'sinde eski sağlama ile karşılaştır."""
import argparse
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from olc213 import D, olc207


def programlar(w, adet):
    s = olc207.oku(Path('test/ornekler/kem_os_x86_kabuk.kem'))
    kod = olc207.govde(s, 'ag_kopya_topla')
    kod += '''
çıplak işlev kis_buf_oku8(a: tam64,i: tam32) -> tam32 { ver sis_bayt_al(a+(i olarak tam64)); }
çıplak işlev kis_buf_yaz8(a: tam64,i: tam32,v: tam32) { sis_bayt_koy(a+(i olarak tam64),v); }
'''
    kod += olc207.oku(D/'toplam.kem.in')
    # Kullanıcı ELF'i çekirdekle aynı adlı işlev taşıyamaz. Gövde aynı kalır.
    kod = kod.replace('ag_kopya_topla', 'kopya213')
    kod += '''
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    değişken p: tam64=kag_ayir(8192);
    eğer p==0 { ver 40; }
    ver dene213(p,ADET);
}
'''
    kaynak = {'sag': kod.replace('ADET', str(adet))}
    for ad, eski, yeni in [('tek', '(once&1)!=0', 'yanlış'),
                           ('son', 'kis_buf_yaz8(dst,i,v);', 'kis_buf_yaz8(dst,i,v^1);')]:
        assert kod.count(eski) == 1
        kaynak[ad] = kod.replace(eski, yeni).replace('ADET', '64')
    return olc207.derle207(w, False, kaynak)


def denetle(uart, adet):
    for ad, rc in [('sag', 0), ('tek', 41), ('son', 43)]:
        uart.gonder(f'calistir /diskler/usb0p2/bin/{ad}.elf\r'.encode())
        ham = uart.bekle(b'KABUK_HAZIR\n', 100)
        assert re.search(fr'\[{ad}\.elf pid=\d+ cikis={rc}\]\nKABUK_HAZIR\n$'.encode(), ham), ham[-300:]
        print(ad, adet if not rc else 64, 'çıkış', rc)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('pc', type=Path)
    a = p.parse_args()
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='s213-') as td:
        w = Path(td).resolve()
        elf = programlar(w, 1000000)
        with olc207.pc_ac(w/'q', a.pc, elf, 1, ag=('-nic', 'none')) as (q, proc, seri), seri.open('rb') as f:
            c = olc207.Console(w/'q', q, proc, seri)
            f.seek(0, 2)
            denetle(olc207.SeriAkis(proc, f), 1000000)
            c.expected = c.output()
            c.shutdown()
