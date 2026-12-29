"""Dolu havuz ile ağ ve EL0 masaüstü aynı açılışta."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from arm115 import Arm, EK, hucre, gor, ODAK, tus
from arm_ramfb_kahin import kabuk_ac
from kapi import hazirla, IMAJ
from kapali import simge
from olc import AG, programlar, sunucu
from smp_kahin import sayac
from surec_elf import derle


def dene(w):
    elf = w/'masaustu.elf'
    derle('build/codegen', Path('test/kullanici/masaustu.kem'), elf, arm=True)
    veri = hazirla(w)
    veri['bin'].update(programlar(w))
    veri['bin']['masaustu.elf'] = elf.read_bytes()
    veri['ayarlar'] = {'sistem.cfg': b'ekran=1280x800\n'}
    with kabuk_ac(w/'vm', IMAJ, True, dosyalar=veri, ag=AG, ek=(*EK, '-no-reboot')) as (s, q, _):
        for ad in ('buyuk', 'fazla'):
            s.yaz(('baslat dene '+ad+'\n').encode())
            s.bekle(b'HAZIR193\n')
            s.yaz(b'x')
            s.bekle(b'kemgu> ', sure=30)
            s.komut('sonuc', b'0\n')
        h = sayac(q, w, simge(IMAJ, 'afd_onbellek'))
        assert h and sayac(q, w, h+88) >= 192
        with sunucu() as port:
            s.komut(f'baslat is {port}', sure=40)
            s.komut('sonuc', b'0\n')
        c = Arm(w, s, q, IMAJ.resolve())
        c.adres, c.kopma, c.no = c.sim, 0, 0
        s.yaz(b'baslat masaustu oturum\n')
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK, sure=45)
        c.hazir()
        etkin = c.tur()['etkin']
        print('Etkin süreç maskesi', etkin)
        assert etkin.bit_count() == 1
        tus(q, 'esc')
        s.bekle(b'kemgu> ', sure=30)
        s.komut('sonuc', b'0\n')
        assert c.bos() == 3584 and not c.sayi('ael_dolu')
        assert sayac(q, w, simge(IMAJ, 'afd_onbellek')) == h
        print('ARM masaüstü, terminal ve yerel TCP OK, boş çerçeve', c.bos())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_ELF_ONBELLEK'] = '1'
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='masa193-') as td:
        dene(Path(td).resolve())
