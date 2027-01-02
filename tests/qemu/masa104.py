"""Aynı tuşların ve ayar kayıtlarının ikinci açılışta iki mimarideki etkisi."""
import gorunum139
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, veri_fat
from dalga31_kullanici_kahin import parola_komut
from dalga31_arm_kullanici_kahin import kayit
from dalga43_masaustu import ayar_dosyasi, tikla, KOMUT
from masa100 import (ACILIS, CEKIRDEK, Fat, ODAK, acilis_konsolu, boot, cekirdek_derle,
                     derle, hucre, imaj, kapat, kurulu_imaj, menu, veri_yukle)
from masa103 import Masa
from oturum104 import Tablet, disk_kur, yonetici_giris

AYAR = {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\n'}
ACIK = dict(on=0x101820, arka=0xf2f5f8)
SEC = dict(on=gorunum139.BEYAZ, arka=gorunum139.SECIM)


def oturum(c, ikinci):
    def sec(i):
        x, y = gorunum139.ayar(2, i)
        x, y = x+10, y+8
        if isinstance(c, Masa):
            c.tikla(x, y)
        else:
            tikla(c, x, y)

    if not ikinci:
        hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
        menu(c, 'Ayarlar', 4)
        hucre(c, *gorunum139.ayar(2, 3, deger=True), 'Türkçe Q')
        sec(1)
        hucre(c, *gorunum139.ayar(2, 1, deger=True), 'Açık  F3', **SEC)
        sec(4)
        hucre(c, *gorunum139.hucre(2, satir=27), 'UTC veya +SS:DD', **ACIK)
        c.vurus('4', 'shift')
        c.input('03:00')
        hucre(c, *gorunum139.ayar(2, 4, deger=True), '180 dk', **SEC)
        sec(3)
        hucre(c, *gorunum139.ayar(2, 3, deger=True), 'US', **SEC)
        c.vurus('right', 'alt')
        x, y = gorunum139.ayar(2, 1, deger=True)
        hucre(c, x+8, y, 'Açık  F3', **ACIK)
    else:
        # Ayarlar penceresi varsayılan konumdan sekiz piksel sağda açılmalı.
        for i, metin in [(1, 'Açık  F3'), (3, 'US'), (4, '180 dk')]:
            x, y = gorunum139.ayar(2, i, deger=True)
            hucre(c, x+8, y, metin, **ACIK)


def disk_denetle(fat):
    fat.verify_info()
    cfg = ayar_dosyasi(fat, 'sistem.cfg')
    assert b'klavye=tr-q\n' in cfg and b'saat_dilimi=+03:00\n' in cfg, cfg
    # Oturum açılınca ortak klavye korunur. Tema ve US hesap kaydında.
    kok = next(ad for ad in fat.directory(fat.root) if ad.casefold() == 'sistem')
    ad = next(ad for ad in fat.get('/'+kok) if ad.casefold() == 'masa-0')
    kisisel = fat.get('/'+kok+'/'+ad)
    assert kisisel == bytes([3, 1]), kisisel
    assert len(ayar_dosyasi(fat, 'masa.dat')) >= 32
    return cfg


def arm(w, derleyici, cekirdek):
    elf = w/'masaustu.elf'
    derle(derleyici, Path('test/kullanici/masaustu.kem'), elf, arm=True)
    veri = {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': AYAR}
    disk = disk_kur(w, veri, yonetici=True)
    for ikinci in (False, True):
        with kabuk_ac(w/('ikinci' if ikinci else 'ilk'), cekirdek, True,
                      disk=disk, ek=(*EK, '-no-reboot')) as (s, q, _):
            c = Tablet(w, s, q, cekirdek)
            yonetici_giris(s)
            oturum(c, ikinci)
            c.hazir()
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
    veri_yukle(w, veri, {'ayarlar': AYAR, '': {elf.name: elf.read_bytes()},
                         'sistem': {'kullanicilar': kayit('yon', 0, 0, 'deneme43')}})
    for ikinci in (False, True):
        with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                  gop_coz=(1280, 800)) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            parola_komut(c, 'giris yon', 'deneme43', b'GIRIS yon\n')
            konum = len(c.output())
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
                print('ATLANDI (qemu-system-'+ad+' yok): masa104')
                continue
            w = kok/ad
            w.mkdir()
            son.append(dene(w, sys.argv[1], *([Path('build/kem_os.img').resolve()] if dene == arm else [])))
        if len(son) == 2:
            assert son[0] == son[1], son
            print('İki mimaride aynı sistem.cfg OK')
