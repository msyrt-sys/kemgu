"""Kurulu x86 konuğunda sihirbaz pikselleri, iptal ve kalıcı kayıtlar."""

import gorunum139
import argparse
from hashlib import sha256
from pathlib import Path

from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga41_yedek_qemu import fat_oku
from dalga42_masaustu_kahin import uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import kurulu_imaj, kurulu_esp, imajlar
from uefi_kabuk_kahin import keys

PAROLA = 'konuk5319'
KAYNAK = 'http://127.0.0.1/paket'
PROFIL = '10.61.0.42/24 10.61.0.2 10.61.0.3'


def metin(c, satir, yazi, *, on=gorunum139.BEYAZ, arka=gorunum139.IC, olcek=1):
    return uygulama_hucre(c, 32, satir * 16, yazi, on=on, arka=arka, olcek=olcek)[1]


def sihirbazi_gec(c):
    metin(c, 2, 'İlk açılış', arka=gorunum139.PNC_ODAK)
    c.vurus('esc')


def girdi(c, yazi):
    for harf in yazi:
        tus, shift = {'+': ('4', True), '-': ('equal', False)}.get(harf, keys(harf))
        c.vurus(tus, 'shift' if shift else None)


def ayar(disk):
    try:
        return Fat(disk.read()).get('/EFI/KEMGU/AYAR.TXT')
    except KeyError:
        return b''


def olmayan_kayit(veri, yol):
    try:
        fat_oku(veri, yol)
    except StopIteration:
        return
    raise AssertionError(yol)


def kos(w, derleyici, kaynak, ekran, iptal_sonra=False, m900=False, bos_hesap=False, erisim_ekran=None):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa = w / 'masaustu.elf'
    derle(derleyici, kaynak, masa)
    esp, veri = kurulu_imaj(w, masaustu=masa.read_bytes())
    bos = imaj(w, 'bos.img', 32 * 2048)
    nvme = bos if m900 else esp
    aygit = 'sata' if m900 else 'nvme'
    gop = (1024, 768) if m900 else (1280, 800)
    secenek = dict(klavye='usb' if m900 else 'ps2', gop_coz=gop, ag_aygitlari=('-nic', 'none'),
                   nvme_ns=not m900, pci_topolojisi='kok' if m900 else 'duz')
    acilis = dict(acilis=aygit, xhci=m900, **secenek)
    cubuk_y = gorunum139.cubuk(gop[1])
    profil = '' if m900 else PROFIL
    adres = '' if m900 else KAYNAK
    if bos_hesap:
        veri_yukle(w, veri, {'sistem': {'kullanicilar': b''}})
    once = ayar(esp)
    with boot(w, esp, nvme, bos, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert f'ACILIS_BOLUMU /diskler/{aygit}0p1\n'.encode() in ser.read_bytes()
        metin(c, 2, 'İlk açılış', arka=gorunum139.PNC_ODAK)
        metin(c, 4, 'Dil')
        c.vurus('ret')
        metin(c, 4, 'Klavye düzeni')
        girdi(c, 'us')
        metin(c, 8, '> us', arka=0x102040)
        c.vurus('f3')
        metin(c, 4, 'Klavye düzeni', arka=0)
        metin(c, 8, '> us', on=0, arka=gorunum139.BEYAZ)
        c.vurus('f4')
        metin(c, 2, 'İlk açılış', on=0, arka=gorunum139.BEYAZ, olcek=2)
        metin(c, 8, '> us', on=0, arka=gorunum139.BEYAZ, olcek=2)
        ppm = metin(c, 14, 'F3 Karşıtlık   F4 Büyük yazı', arka=0, olcek=2)
        if erisim_ekran:
            from PIL import Image
            with Image.open(ppm) as goruntu:
                goruntu.save(erisim_ekran)
        c.vurus('f3')
        metin(c, 8, '> us', arka=0x102040, olcek=2)
        c.vurus('f4')
        metin(c, 8, '> us', arka=0x102040)
        c.vurus('ret')
        metin(c, 4, 'Saat dilimi')
        c.vurus('f2')
        metin(c, 4, 'Klavye düzeni')
        c.vurus('esc')
        uygulama_hucre(c, 8, cubuk_y, ' KEMGU', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        q.call('quit')
        assert p.wait(timeout=10) == 0
    assert once == ayar(esp)
    olmayan_kayit(veri, ('ayarlar', 'sistem.cfg'))
    if bos_hesap:
        assert fat_oku(veri, ('sistem', 'kullanicilar')) == b''
    else:
        olmayan_kayit(veri, ('sistem', 'kullanicilar'))
    if iptal_sonra:
        return
    # İç ESP salt okunur. Kalıcı ayar işlemi için aynı masaüstünü yazılabilir
    # kurulu USB ile başlat. İç diskteki iptal ve aygıt denetimleri yukarıda.
    (esp, veri), nvme, bos = imajlar(w, {}, masaustu=masa.read_bytes())
    kurulu_esp(esp)
    acilis = dict(acilis='usb', **secenek)
    if bos_hesap:
        veri_yukle(w, veri, {'sistem': {'kullanicilar': b''}})
    with boot(w, esp, nvme, bos, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        metin(c, 4, 'Dil')
        c.vurus('ret')
        metin(c, 4, 'Klavye düzeni')
        c.input('yanlis')
        metin(c, 10, 'Geçersiz seçim', on=0xffce73)
        c.input('us')
        metin(c, 4, 'Saat dilimi')
        girdi(c, '+02:00')
        c.vurus('ret')
        metin(c, 4, 'İlk kullanıcı')
        c.input('ada')
        metin(c, 4, 'Parola')
        c.input('kisa')
        metin(c, 10, 'Parola en az 8 bayt olmalı', on=0xffce73)
        girdi(c, PAROLA)
        metin(c, 8, '> ' + '*' * len(PAROLA), arka=0x102040)
        c.vurus('ret')
        metin(c, 4, 'Ağ')
        c.input(profil)
        metin(c, 4, 'Güncelleme kaynağı')
        c.input(adres)
        ppm = metin(c, 4, 'Ayarları onaylayın')
        if ekran:
            from PIL import Image

            with Image.open(ppm) as goruntu:
                goruntu.save(ekran)
        c.vurus('ret')
        uygulama_hucre(c, 8, cubuk_y, ' KEMGU', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        q.call('quit')
        assert p.wait(timeout=10) == 0
    esp_ayar = ayar(esp)
    assert esp_ayar == (f'ag_ipv4={profil or "dhcp"}\n'
                        f'ilk_acilis=dil:tr klavye:us saat:+02:00 kaynak:{adres or "-"}\n').encode(), esp_ayar
    sistem = fat_oku(veri, ('ayarlar', 'sistem.cfg'))
    assert b'klavye=us\n' in sistem and b'saat_dilimi=+02:00\n' in sistem, sistem
    db = fat_oku(veri, ('sistem', 'kullanicilar'))
    ad, uid, gid, ev, tuz, ozet = db.decode().strip().split(':')
    assert (ad, uid, gid, ev) == ('ada', '0', '0', '/ev/ada'), db
    assert len(tuz) == 32 and ozet == sha256((tuz + PAROLA).encode()).hexdigest()
    assert PAROLA.encode() not in esp_ayar + sistem + db
    with boot(w, esp, nvme, bos, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=gorunum139.BEYAZ, arka=gorunum139.PNC_ODAK)
        for yazi in ('ada', PAROLA):
            for harf in yazi:
                c.vurus(harf)
            c.vurus('ret')
        wait_for(p, lambda: b'GIRIS ada\n' in c.output())
        uygulama_hucre(c, 8, cubuk_y, ' KEMGU', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
    assert ayar(esp) == esp_ayar
    print(f'DALGA53 İLK AÇILIŞ OK {derleyici} {aygit} {secenek["klavye"]} {gop}', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, default=Path('test/kullanici/masaustu.kem'))
    p.add_argument('--ekran', type=Path)
    p.add_argument('--erisim-ekran', type=Path)
    p.add_argument('--iptal-sonra', action='store_true')
    p.add_argument('--m900', action='store_true', help='AHCI/SATA ve USB klavyeli M900 QEMU profili')
    p.add_argument('--bos-hesap', action='store_true')
    args = p.parse_args()
    with calisma_dizini(prefix='d53-ilk-') as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.ekran, args.iptal_sonra,
            args.m900, args.bos_hesap, args.erisim_ekran)
