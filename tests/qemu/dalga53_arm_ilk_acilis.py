"""Kurulu ARM EFI konuğunda RAMFB ve FAT ilk açılış kâhini."""

import gorunum139
import argparse
from hashlib import sha256
from pathlib import Path

from ag_arm_derle import derle, efi_elf
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga31_arm_kullanici_kahin import parola_yurut
from dalga43_arm import piksel_kahini, tus
from konak167 import efi_gerekli
from dalga51_arm import FIRMWARE, efi_stub_derle
from dalga51_guncel import kurulu_esp
from fat_yazici import bolum
from surec_imaj import dosyali_fat
from uefi_imaj import hazirla_uefi
from uefi_kabuk_kahin import keys

ACILIS = b'ARM ILK ACILIS\n'
PAROLA = 'armkonuk5319'
ESKI_AYAR = b'cekirdek_yuvasi=otomatik\n'
YOL = '/EFI/KEMGU/AYAR.TXT'
KLAVYE = ('-device', 'virtio-keyboard-device', '-m', '128M')


def girdi(q, hucre, metin, *, gizli=False):
    for i, harf in enumerate(metin, 1):
        ad, shift = {'+': ('4', True), '-': ('equal', False)}.get(harf, keys(harf))
        tus(q, ad, *(['shift'] if shift else []))
        gorunen = '*' * i if gizli else metin[:i]
        hucre(32, 128, '> ' + gorunen, on=gorunum139.BEYAZ, arka=0x102040)


def kos(w, derleyici, kaynak, ekran, erisim_ekran=None):
    derle(w, derleyici, kaynak)
    elf = efi_elf(w)
    efi = efi_stub_derle(w)
    girdi_esp = w / 'esp-gpt.img'
    hazirla_uefi(girdi_esp, efi, elf, tani_ayar=ESKI_AYAR)
    esp, veri, disk = (w / ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    esp.write_bytes(bolum(girdi_esp))
    dosyali_fat(veri, {})
    e, v = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    kurulu_esp(e)
    once = Fat(v.read())
    sec = dict(disk=disk, ek=KLAVYE, firmware=FIRMWARE)
    with kabuk_ac(w / 'iptal', elf, True, isaret=ACILIS, **sec) as (c, q, _):
        _, hucre = piksel_kahini(c.seri.parent, c, q)
        hucre(32, 32, 'İlk açılış', on=gorunum139.BEYAZ, arka=gorunum139.PNC_ODAK)
        hucre(32, 64, 'Dil', on=gorunum139.BEYAZ)
        tus(q, 'ret')
        hucre(32, 64, 'Klavye düzeni', on=gorunum139.BEYAZ)
        girdi(q, hucre, 'us')
        tus(q, 'f3')
        hucre(32, 64, 'Klavye düzeni', on=gorunum139.BEYAZ, arka=0)
        hucre(32, 128, '> us', on=0, arka=gorunum139.BEYAZ)
        tus(q, 'f4')
        hucre(32, 32, 'İlk açılış', on=0, arka=gorunum139.BEYAZ, olcek=2)
        hucre(32, 128, '> us', on=0, arka=gorunum139.BEYAZ, olcek=2)
        ppm = hucre(32, 224, 'F3 Karşıtlık   F4 Büyük yazı', on=gorunum139.BEYAZ, arka=0, olcek=2)
        if erisim_ekran:
            from PIL import Image
            with Image.open(ppm) as resim:
                resim.save(erisim_ekran)
        tus(q, 'f3')
        hucre(32, 128, '> us', on=gorunum139.BEYAZ, arka=0x102040, olcek=2)
        tus(q, 'f4')
        hucre(32, 128, '> us', on=gorunum139.BEYAZ, arka=0x102040)
        tus(q, 'f2')
        hucre(32, 64, 'Dil', on=gorunum139.BEYAZ)
        tus(q, 'esc')
        c.bekle(ISTEM)
    assert Fat(e.read()).get(YOL) == ESKI_AYAR
    iptal = Fat(v.read())
    assert iptal.directory(iptal.root) == once.directory(once.root)
    with kabuk_ac(w / 'kaydet', elf, True, isaret=ACILIS, **sec) as (c, q, _):
        _, hucre = piksel_kahini(c.seri.parent, c, q)
        hucre(32, 64, 'Dil', on=gorunum139.BEYAZ)
        tus(q, 'ret')
        hucre(32, 64, 'Klavye düzeni', on=gorunum139.BEYAZ)
        girdi(q, hucre, 'us')
        tus(q, 'ret')
        hucre(32, 64, 'Saat dilimi', on=gorunum139.BEYAZ)
        girdi(q, hucre, '+02:00')
        tus(q, 'ret')
        hucre(32, 64, 'İlk kullanıcı', on=gorunum139.BEYAZ)
        girdi(q, hucre, 'ada')
        tus(q, 'ret')
        hucre(32, 64, 'Parola', on=gorunum139.BEYAZ)
        girdi(q, hucre, 'kisa', gizli=True)
        tus(q, 'ret')
        hucre(32, 160, 'Parola en az 8 bayt olmalı', on=0xffce73)
        girdi(q, hucre, PAROLA, gizli=True)
        tus(q, 'ret')
        hucre(32, 64, 'Ağ', on=gorunum139.BEYAZ)
        tus(q, 'ret')
        hucre(32, 64, 'Güncelleme kaynağı', on=gorunum139.BEYAZ)
        tus(q, 'ret')
        ppm = hucre(32, 64, 'Ayarları onaylayın', on=gorunum139.BEYAZ)
        if ekran:
            from PIL import Image

            with Image.open(ppm) as resim:
                resim.save(ekran)
        tus(q, 'ret')
        c.bekle(ISTEM)
        assert b'GIRIS HAZIR\n' in c.seri.read_bytes()
    yeni = Fat(e.read()).get(YOL)
    assert yeni == ESKI_AYAR + b'ag_ipv4=dhcp\nilk_acilis=dil:tr klavye:us saat:+02:00 kaynak:-\n', yeni
    fat = Fat(v.read())

    def kayit(dizin, dosya):
        kok = next(ad for ad in fat.directory(fat.root) if ad.casefold() == dizin)
        ad = next(ad for ad in fat.get('/' + kok) if ad.casefold() == dosya)
        return fat.get(f'/{kok}/{ad}')

    cfg = kayit('ayarlar', 'sistem.cfg')
    assert b'klavye=us\n' in cfg and b'saat_dilimi=+02:00\n' in cfg, cfg
    db = kayit('sistem', 'kullanicilar')
    ad, uid, gid, ev, tuz, ozet = db.decode().strip().split(':')
    assert (ad, uid, gid, ev) == ('ada', '0', '0', '/ev/ada'), db
    assert len(tuz) == 32 and ozet == sha256((tuz + PAROLA).encode()).hexdigest()
    assert PAROLA.encode() not in yeni + db + cfg
    with kabuk_ac(w / 'giris', elf, True, **sec) as (c, q, _):
        assert b'GIRIS HAZIR\n' in c.seri.read_bytes() and ACILIS not in c.seri.read_bytes()
        parola_yurut(c, 'giris ada', PAROLA, b'GIRIS ada\n')
        c.komut('kimlik', b'ada 0 0\n')
    print(f'DALGA53 ARM İLK AÇILIŞ OK {derleyici}', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, default=Path('build/kem_os_comb.kem'))
    p.add_argument('--ekran', type=Path)
    p.add_argument('--erisim-ekran', type=Path)
    args = p.parse_args()
    efi_gerekli('dalga53-arm')
    with calisma_dizini(prefix='d53-arm-ilk-') as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.ekran, args.erisim_ekran)
