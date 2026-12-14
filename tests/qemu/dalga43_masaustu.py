"""Kurulu KEMGU masaüstünün QMP ve FAT kapıları."""

import argparse
from pathlib import Path
import re

from bekle import bekle
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga33_pencere_kahin import git
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, veri_yukle
from dalga42_masaustu_kahin import dugme_bekle, duvar_ornekleri, tus_vur, uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import usb_hazirla


KOMUT = 'baslat /ev/masaustu.elf oturum'
AG = ('-netdev', 'user,id=ag,restrict=on', '-device', 'e1000,netdev=ag')
ACILIS = dict(acilis='nvme', xhci=False, klavye='ps2', ag_aygitlari=AG)


def tikla(c, x, y):
    git(c, x, y)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    git(c, 1180, 640)


def ayarlar_ac(c):
    tus_vur(c, 'f1', 'alt')
    for _ in range(4):
        tus_vur(c, 'down')
    tus_vur(c, 'ret')


def ayar_dosyasi(fat, ad):
    kok = next(a for a in fat.directory(fat.root) if a.casefold() == 'ayarlar')
    dosya = next((a for a in fat.get(f'/{kok}') if a.casefold() == ad), None)
    assert dosya is not None, f'{ad} dosyası kalıcı diskte yok'
    return fat.get(f'/{kok}/{dosya}')


def kapat(c, konum):
    c.vurus('esc')
    c.expected = bekle('Masaüstü çıkışı', c.output, lambda s: re.fullmatch(
        rb'(?:DHCP OK\n)?\[masaustu\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n', s[konum:]),
        surec=c.p)
    c.akis += '> ' + KOMUT + '\n' + c.expected[konum:].decode()


def baslat(c, *, us=False, olcek=1, acik=False):
    konum = len(c.output())
    if us:
        for kod in ('b', 'a', 's', 'l', 'a', 't', 'spc', 'slash', 'e', 'v', 'slash',
                    'm', 'a', 's', 'a', 'u', 's', 't', 'u', 'dot', 'e', 'l', 'f',
                    'spc', 'o', 't', 'u', 'r', 'u', 'm', 'ret'):
            c.vurus(kod)
    else:
        c.input(KOMUT)
    renkler = dict(on=0x101820, arka=0xf2f5f8) if acik else {}
    uygulama_hucre(c, 72, 92, '> ', olcek=olcek, **renkler)
    return konum


def ayar_kos(w, nvme, sata, veri, elf, ornek):
    _, png, rgb = duvar_ornekleri()[0]
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes(), 'duvar.png': png}})

    def satir(c, i, metin, *, olcek=1, on=0xe6eef5, arka=0x17283b):
        return uygulama_hucre(c, 88, 100 + i * 16 * olcek, metin, on=on, arka=arka, olcek=olcek)

    def sec(c, i, olcek=1):
        tikla(c, 106, 103 + i * 16 * olcek)

    def duvar(c):
        x, y = 1000, 500
        piksel = int.from_bytes(rgb[y * 3 // 776][x * 4 // 1280], 'big')
        uygulama_hucre(c, x, y, '   ', arka=piksel)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        ayarlar_ac(c)
        satir(c, 0, 'Yazı 1x  F2')
        satir(c, 3, 'Klavye: Türkçe Q')
        satir(c, 5, 'Ağ: DHCP')
        sec(c, 1)
        satir(c, 1, 'Açık tema F3', on=0x101820, arka=0x9dc3e9)
        sec(c, 1)
        satir(c, 1, 'Koyu tema F3', arka=0x285482)
        sec(c, 1)
        satir(c, 1, 'Karşıt tema F3', on=0xffffff, arka=0x0648b0)
        uygulama_hucre(c, 1000, 500, '    ', arka=0)
        sec(c, 1)
        satir(c, 1, 'Açık tema F3', on=0x101820, arka=0x9dc3e9)
        sec(c, 2)
        satir(c, 7, 'Yol, - (düz), boş (varsayılan)', on=0x101820, arka=0xf2f5f8)
        c.input('/ev/yok.png')
        satir(c, 8, 'Resim açılamadı', on=0x101820, arka=0xf2f5f8)
        sec(c, 2)
        c.input('/ev/duvar.png')
        duvar(c)
        sec(c, 2)
        c.input('-')
        uygulama_hucre(c, 1000, 480, '   ', arka=0xaabdc9 + (480 // 24) * 257)
        sec(c, 2)
        c.input('/ev/duvar.png')
        duvar(c)
        sec(c, 4)
        c.input('-14:01')
        satir(c, 8, 'Geçersiz ayar', on=0x101820, arka=0xf2f5f8)
        assert c.mem(c.symbols['kd_saat_dakika'], 4) == bytes(4)
        sec(c, 4)
        c.vurus('4', 'shift')
        c.input('03:00')
        satir(c, 4, 'UTC farkı (dk): 180', on=0x101820, arka=0x9dc3e9)
        assert int.from_bytes(c.mem(c.symbols['kd_saat_dakika'], 4), 'little') == 180
        sec(c, 5)
        c.input('999.0.0.1/24 10.0.2.2 10.0.2.3')
        satir(c, 8, 'Geçersiz ayar', on=0x101820, arka=0xf2f5f8)
        sec(c, 5)
        c.input('10.0.2.42/24 10.0.2.2 10.0.2.3')
        satir(c, 5, 'Ağ: Sabit IPv4', on=0x101820, arka=0x9dc3e9)
        assert c.sayi('ag_ayar_dns') == 167772675
        assert int.from_bytes(c.mem(c.sayi('ag_l3_alan') + 8, 8), 'little') == 167772714
        sec(c, 5)
        satir(c, 5, 'Ağ: DHCP', on=0x101820, arka=0x9dc3e9)
        assert c.mem(c.symbols['ag_otomatik_adres'], 1) == b'\x01'
        sec(c, 6)
        c.input('10.0.2.42/24 10.0.2.2 10.0.2.3')
        satir(c, 5, 'Ağ: Sabit IPv4', on=0x101820, arka=0xf2f5f8)
        sec(c, 3)
        satir(c, 3, 'Klavye: US', on=0x101820, arka=0x9dc3e9)
        sec(c, 2)
        c.vurus('bracket_left')
        satir(c, 8, '> [', on=0x101820, arka=0xf2f5f8)
        tus_vur(c, 'esc')
        tus_vur(c, 'f2')
        _, yol = satir(c, 0, 'Yazı 2x  F2', olcek=2, on=0x101820, arka=0xf2f5f8)
        ornek.write_bytes(yol.read_bytes())
        kapat(c, konum)
        c.shutdown()

    fat = Fat(veri.read())
    assert ayar_dosyasi(fat, 'erisim') == b'23\n/ev/duvar.png'
    kayit = ayar_dosyasi(fat, 'sistem.cfg')
    assert kayit == (b'klavye=us\nsaat_dilimi=+03:00\nekran=1280x800\nag=sabit\n'
                     b'adres=10.0.2.42/24\ngecit=10.0.2.2\ndns=10.0.2.3\noturum=kapali\n'), kayit
    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'10.0.2.42' in komut(c, 'ag adres')
        konum = baslat(c, us=True, olcek=2, acik=True)
        duvar(c)
        ayarlar_ac(c)
        satir(c, 0, 'Yazı 2x  F2', olcek=2, on=0x101820, arka=0xf2f5f8)
        satir(c, 3, 'Klavye: US', olcek=2, on=0x101820, arka=0xf2f5f8)
        satir(c, 4, 'UTC farkı (dk): 180', olcek=2, on=0x101820, arka=0xf2f5f8)
        satir(c, 5, 'Ağ: Sabit IPv4', olcek=2, on=0x101820, arka=0xf2f5f8)
        kapat(c, konum)
        c.shutdown()
    print('DALGA43 AYAR OK PNG, 3 tema, 2x, UTC+03:00, US, DHCP ve sabit IPv4; kalıcı', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, required=True)
    p.add_argument('--ornek', type=Path, required=True)
    p.add_argument('--senaryo', choices=('ayarlar',), required=True)
    a = p.parse_args()
    w = a.calisma.resolve()
    cekirdek_derle(w, a.derleyici, CEKIRDEK)
    elf = w / 'masaustu.elf'
    derle(a.derleyici, a.kaynak, elf)
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, 'hedef.img', HEDEF_SEKTOR)
    sata = imaj(w, 'kucuk.img', 32 * 2048)
    with boot(w, usb, nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'KUR TAMAM\n' in komut(c, 'kur nvme0')
    *_, veri = bolumler(nvme.disk)
    ayar_kos(w, nvme, sata, veri, elf, a.ornek)


if __name__ == '__main__':
    main()
