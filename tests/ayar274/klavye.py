"""Üretim ELF'ine virtio tuşları gönder, görünen hücreleri PSF ile karşılaştır."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, m
from arm_kabuk_parite import ISTEM
from dalga43_masaustu import ayar_dosyasi
from masa100 import menu
import gorunum139 as r


def dene(w):
    elf = w/'masaustu.elf'
    m.derle('build/codegen', KAYNAK, elf, arm=True)
    img = Path('build/kem_os.img').resolve()
    disk = m.disk_kur(w, {'bin': {elf.name: elf.read_bytes()},
                          'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}, yonetici=True)
    with m.kabuk_ac(w/'q', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (k, q, _):
        c = m.Tablet(w, k, q, img)
        m.yonetici_giris(k)
        m.hucre(c, *r.baslik(), 'Terminal 1', arka=r.ODAK)
        c.hazir()
        menu(c, 'Ayarlar', 4)

        def gecikme(ms):
            m.hucre(c, *r.ayar(2, 11, deger=True), f'{ms} ms  F7')
            print('Gecikme', ms)

        gecikme(500)
        c.vurus('f7')
        gecikme(750)
        for tus, ms in [('esc', 750), ('ret', 500)]:
            c.vurus('delete')
            m.hucre(c, *r.kutu(1280, 800), 'Varsayılana dönülsün mü?', on=r.BEYAZ, arka=r.BOLME)
            c.vurus(tus)
            gecikme(ms)
        for _ in range(3):
            c.vurus('f10')
            c.hazir()
        c.vurus('f4', 'alt')
        c.hazir()
        c.vurus('esc')
        k.bekle(ISTEM)
        k.komut('sonuc', b'0\n')
    fat = m.veri_fat(disk)
    fat.verify_info()
    cfg = ayar_dosyasi(fat, 'sistem.cfg').splitlines()
    assert b'tekrar_gecikme=750' not in cfg
    assert [s for s in cfg if b'arayuz_olcegi' in s] == [b'arayuz_olcegi=200', b'#arayuz_olcegi=125'], cfg
    print('KLAVYE274 OK', cfg)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='k274-') as td:
        dene(Path(td).resolve())
