"""Bağ/yazım nesli yenilendiğinde eski adlar korunursa EL0 testleri kırılır."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from kapi import IMAJ, hazirla

KAYNAK = Path('runtime/kem_dosya_onbellek.kem')


def boz(w):
    ana = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    s = KAYNAK.read_text(encoding='utf-8')
    # İlk kurulum sağlam. Toplu ve tekil silmede aynı kimlik yazısını boz.
    satir = 'do_koy(a,0);'
    assert s.count(satir) == 2
    bozuk = s.replace(satir, 'eğer do_al(h+8)==0 { do_koy(a,0); }')
    # Yalnız geçici deney biriminde, aynı kaynak doğrudan derlenir.
    i = ana.index('kullan runtime::kem_dosya_onbellek::')
    j = ana.index(';', i)+1
    kaynak = w/'boz.kem'
    kaynak.write_text(ana[:i]+bozuk+ana[j:], encoding='utf-8', newline='')
    return derle(w/'boz', Path('build/kemgu'), kaynak)


def main():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='b193-') as td:
        w = Path(td).resolve()
        elf = hazirla(w)['bin']
        deney = boz(w)
        for sira, (isler, dosya, hata) in enumerate([
                (['ilk'], {}, 14), (['yaz'], {'bir': b'A'}, 15),
                (['kes'], {'bir': b'B'}, 17), (['tasi'], {'bir': b'C'}, 20),
                (['sil'], {'iki': b'C'}, 21), (['yeniden'], {'iki': b'C'}, 34),
                (['oku', 'degis', 'sonra'], {'bir': b'A'}, 32)]):
            for imaj in (IMAJ, deney):
                cpu = 2 if len(isler) > 1 else 1
                with kabuk_ac(w/f'q{sira}-{imaj==deney}', imaj, dosyalar={'bin': elf, '': dosya},
                              ek=('-no-reboot', '-smp', str(cpu))) as (c, q, _):
                    assert len(q.call('query-cpus-fast')) == cpu
                    for ad in isler:
                        c.yaz(('baslat dene '+ad+'\n').encode())
                        c.bekle(b'HAZIR193\n')
                        c.yaz(b'x')
                        c.bekle(b'kemgu> ')
                        kod = int(c.komut('sonuc'))
                        assert kod == (hata if imaj == deney and ad == isler[-1] else 0), (ad, kod)
            print('KIRMIZI', isler, hata, flush=True)


if __name__ == '__main__':
    main()
