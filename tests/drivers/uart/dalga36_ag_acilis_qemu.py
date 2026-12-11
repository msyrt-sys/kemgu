"""KEMGU ağ imajını gerçek OVMF PXE ve HTTP Boot üzerinden çalıştır."""

import argparse
import hashlib
from http.client import HTTPConnection
from pathlib import Path
import socket
import struct
import time
import uuid

from dalga36_pty_qemu import qemu_pty, uefi_komutu
from ag_acilis_sunucu import sun
from seri_kosucu import SeriKosucu

URI_TURU = 24
EFI_GLOBAL = uuid.UUID('8be4df61-93ca-11d2-aa0d-00e098032b8c').bytes_le
EFI_AUTH_VARIABLE = uuid.UUID('aaf32c78-947b-439a-a180-2e144ec37792').bytes_le


def ovmf_http_ayar(yol, uri):
    """Boş QEMU VARS kopyasına URI aygıt yolu içeren Boot0080 ekle."""
    veri = bytearray(yol.read_bytes())
    assert veri[40:44] == b'_FVH'
    bas, = struct.unpack_from('<H', veri, 48)
    assert veri[bas:bas+16] == EFI_AUTH_VARIABLE
    boy, = struct.unpack_from('<I', veri, bas+16)
    konum = (bas+28+3) & ~3

    def degisken(ad, deger):
        nonlocal konum
        isim = (ad + '\0').encode('utf-16le')
        baslik = struct.pack('<HBBIQ16sIII16s', 0x55aa, 0x3f, 0, 7, 0, bytes(16), 0,
                             len(isim), len(deger), EFI_GLOBAL)
        kayit = baslik + isim + deger
        son = konum + len(kayit)
        assert son <= bas+boy and all(b == 255 for b in veri[konum:son])
        veri[konum:son] = kayit
        konum = (son+3) & ~3

    uri = uri.encode('ascii') + b'\0'
    ag_yolu = struct.pack('<BBH', 3, URI_TURU, len(uri)+4) + uri + b'\x7f\xff\x04\x00'
    deger = struct.pack('<IH', 1, len(ag_yolu)) + 'KEMGU HTTP\0'.encode('utf-16le') + ag_yolu
    degisken('Boot0080', deger)
    degisken('BootOrder', struct.pack('<H', 0x80))
    yol.write_bytes(veri)


def tftp_kahin(hedef, beklenen):
    # İlk onayı yut, sunucu aynı bloğu tekrar göndermeli.
    alinan = hashlib.sha256()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as bag:
        bag.settimeout(3)
        bag.sendto(b'\0\1BOOTX64.EFI\0octet\0', hedef)
        ilk, adres = bag.recvfrom(517)
        assert bag.recvfrom(517) == (ilk, adres)
        paket = ilk
        sira = 1
        while True:
            assert paket[:4] == struct.pack('!HH', 3, sira)
            alinan.update(paket[4:])
            bag.sendto(struct.pack('!HH', 4, sira), adres)
            if len(paket) < 516:
                break
            paket, diger = bag.recvfrom(517)
            assert diger == adres
            sira = (sira+1) & 65535
        bag.sendto(b'\0\1../BOOTX64.EFI\0octet\0', hedef)
        assert bag.recvfrom(517)[0].startswith(b'\0\5\0\1')
    assert alinan.digest() == beklenen


def http_kahin(hedef, beklenen):
    bag = HTTPConnection(*hedef, timeout=5)
    try:
        bag.request('GET', '/BOOTX64.EFI')
        yanit = bag.getresponse()
        assert yanit.status == 200 and hashlib.sha256(yanit.read()).digest() == beklenen
        bag.request('GET', '/../BOOTX64.EFI')
        yanit = bag.getresponse()
        assert yanit.status == 404
        yanit.read()
    finally:
        bag.close()


def deney(imaj, kok, kip, saglam=True):
    kok.mkdir(parents=True, exist_ok=True)
    komut = uefi_komutu(kok)
    with sun(imaj, tftp_port=0, http_port=0) as (tftp, http):
        if kip == 'pxe':
            ag = f'user,id=lan,restrict=on,tftp={imaj},bootfile=BOOTX64.EFI'
        else:
            port = http[1]
            uri = f'http://10.0.2.100:{port}/BOOTX64.EFI'
            ovmf_http_ayar(kok / 'vars.fd', uri)
            ag = f'user,id=lan,restrict=on,guestfwd=tcp:10.0.2.100:{port}-tcp:127.0.0.1:{port}'
        komut += ['-netdev', ag, '-device', 'e1000e,netdev=lan,bootindex=1', '-device', 'qemu-xhci,id=x']
        with qemu_pty(kok, komut) as (_, qmp, hedef), (kok / 'pty.jsonl').open('w', encoding='utf-8') as gunluk:
            with SeriKosucu(hedef, gunluk) as seri:
                bas = time.monotonic()
                qmp.call('cont')
                if saglam:
                    veri = seri.bekle(sure=60)
                    assert b'KEMGU EFI AG IMI' in veri and b'KEMGU EFI SONRASI' in veri, veri[-600:]
                    assert (b'Start PXE over IPv4' if kip == 'pxe' else b'Start HTTP Boot over IPv4') in veri
                    acilis = time.monotonic() - bas
                    assert b'\nagdan-acilis\n' in seri.komut('echo agdan-acilis')
                else:
                    veri = seri.bekle(b'EFI HATA ELF baslik', sure=60)
                    assert b'KEMGU EFI SONRASI' not in veri and b'KABUK_HAZIR' not in veri
                    acilis = time.monotonic() - bas
        if saglam:
            ozet = hashlib.sha256((imaj / 'BOOTX64.EFI').read_bytes()).digest()
            if kip == 'pxe':
                tftp_kahin(tftp, ozet)
            else:
                http_kahin(http, ozet)
    print(f'OVMF {kip} {"kabuk" if saglam else "bozuk ELF reddi"}: {acilis:.3f} sn', flush=True)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('imaj', type=Path)
    secenek.add_argument('kok', type=Path)
    secenek.add_argument('kip', choices=('pxe', 'http'))
    secenek.add_argument('--bozuk', action='store_true')
    a = secenek.parse_args()
    deney(a.imaj.resolve(), a.kok.resolve(), a.kip, not a.bozuk)
