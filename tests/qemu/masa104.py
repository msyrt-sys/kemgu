"""Aynı tuşların ve ayar kayıtlarının ikinci açılışta iki mimarideki etkisi."""
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, veri_fat
from dalga43_masaustu import ayar_dosyasi, tikla, KOMUT
from masa100 import (ACILIS, CEKIRDEK, Fat, ODAK, acilis_konsolu, boot, cekirdek_derle,
                     derle, hucre, imaj, kapat, kurulu_imaj, menu, veri_yukle)
from masa103 import Masa

AYAR = {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\n'}
ACIK = dict(on=0x101820, arka=0xf2f5f8)
SEC = dict(on=0x101820, arka=0x9dc3e9)


def oturum(c, ikinci):
    def sec(i):
        x, y = 106, 103+i*16
        if isinstance(c, Masa):
            c.tikla(x, y)
        else:
            tikla(c, x, y)

    if not ikinci:
        hucre(c, 72, 68, 'Terminal 1', arka=ODAK)
        menu(c, 'Ayarlar', 4)
        hucre(c, 88, 148, 'Klavye: Türkçe Q')
        sec(1)
        hucre(c, 88, 116, 'Açık tema F3', **SEC)
        sec(4)
        c.vurus('4', 'shift')
        c.input('03:00')
        hucre(c, 88, 164, 'UTC farkı (dk): 180', **SEC)
        sec(3)
        hucre(c, 88, 148, 'Klavye: US', **SEC)
        c.vurus('right', 'alt')
        hucre(c, 96, 116, 'Açık tema F3', **ACIK)
    else:
        # Ayarlar penceresi varsayılan konumdan sekiz piksel sağda açılmalı.
        for y, metin in [(116, 'Açık tema F3'), (148, 'Klavye: US'), (164, 'UTC farkı (dk): 180')]:
            hucre(c, 96, y, metin, **ACIK)


def disk_denetle(fat):
    fat.verify_info()
    cfg = ayar_dosyasi(fat, 'sistem.cfg')
    assert b'klavye=us\n' in cfg and b'saat_dilimi=+03:00\n' in cfg, cfg
    assert ayar_dosyasi(fat, 'erisim') == b'13\n'
    assert len(ayar_dosyasi(fat, 'masa.dat')) >= 32
    return cfg


def arm(w, derleyici, cekirdek):
    elf = w/'masaustu.elf'
    derle(derleyici, Path('test/kullanici/masaustu.kem'), elf, arm=True)
    veri = {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': AYAR}
    disk = w/'ilk/disk.img'
    for ikinci in (False, True):
        with kabuk_ac(w/('ikinci' if ikinci else 'ilk'), cekirdek, True,
                      dosyalar=veri, disk=disk if ikinci else None, ek=(*EK, '-no-reboot')) as (s, q, _):
            c = Masa(w, s, q, cekirdek)
            s.yaz(b'baslat masaustu oturum\n')
            oturum(c, ikinci)
            c.vurus('esc')
            s.bekle(ISTEM)
            s.komut('sonuc', b'0\n')
            assert c.bos() == 3584
        cfg = disk_denetle(veri_fat(disk))
        print('ARM64 ayar ve pencere OK', 1+ikinci)
    return cfg


def x86(w, derleyici):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    elf = w/'masaustu.elf'
    derle(derleyici, Path('test/kullanici/masaustu.kem'), elf)
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32*2048)
    veri_yukle(w, veri, {'ayarlar': AYAR, '': {elf.name: elf.read_bytes()}})
    for ikinci in (False, True):
        with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                  gop_coz=(1280, 800)) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            konum = len(c.output())
            if ikinci:
                for tus in KOMUT+'\n':
                    c.vurus({'/': 'slash', '.': 'dot', ' ': 'spc', '\n': 'ret'}.get(tus, tus))
            else:
                c.input(KOMUT)
            oturum(c, ikinci)
            kapat(c, konum)
            c.shutdown()
        cfg = disk_denetle(Fat(veri.read()))
        print('x86_64 ayar ve pencere OK', 1+ikinci)
    return cfg


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='m104-') as tmp:
        kok = Path(tmp).resolve()
        son = []
        for ad, dene in [('aarch64', arm), ('x86_64', x86)]:
            if sys.argv[2:] and ad not in sys.argv[2:]:
                continue
            if not shutil.which('qemu-system-'+ad):
                print('ATLANDI (qemu-system-'+ad+' yok)')
                continue
            w = kok/ad
            w.mkdir()
            son.append(dene(w, sys.argv[1], *([Path('build/kem_os.img').resolve()] if dene == arm else [])))
        if len(son) == 2:
            assert son[0] == son[1], son
            print('İki mimaride aynı sistem.cfg OK')
