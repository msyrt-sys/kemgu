"""Seri hattın bağımsız konak hesabı ve gerçek QEMU virt yardımcı bilgisayarı."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import select
import struct
import subprocess
import sys
import time

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'gizli'))
from qemu66 import arm, bekle, calisma_dizini, derle, qmp_baglan
from dalga12_imaj import DATA, gpt
from surec_imaj import dosyali_fat
from tel import hkdf

EK = {0: 50, 1: 124, 21: 159, 22: 220, 24: 24, 30: 39, 33: 104,
      76: 152, 77: 143, 147: 154, 253: 83}


def paket(no, yuk, sira=0, sistem=1, birim=1, anahtar=None, an=None):
    yuk = yuk.rstrip(b'\0') or bytes(1)
    b = bytes([len(yuk), int(anahtar is not None), 0, sira % 256, sistem, birim])
    b += no.to_bytes(3, 'little') + yuk
    c = 65535
    for x in b + bytes([EK[no]]):
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ (0x8408 if c & 1 else 0)
    b = b'\xfd' + b + struct.pack('<H', c)
    if anahtar is not None:
        if an is None:
            an = int((time.time()-1420070400)*100000)
        b += b'\1' + an.to_bytes(6, 'little')
        b += hashlib.sha256(anahtar + b).digest()[:6]
    return b


def sar(b):
    d = bytearray()
    for parca in (struct.pack('<H', len(b)) + b).split(b'\0'):
        while len(parca) >= 254:
            d.extend(b'\xff' + parca[:254])
            parca = parca[254:]
        d.extend(bytes([len(parca)+1]) + parca)
    return bytes(d) + b'\0'


def coz(b):
    assert b[-1] == 0 and 4 < len(b) <= 341 and 0 not in b[:-1]
    i, d = 0, bytearray()
    while i < len(b)-1:
        n = b[i]
        d.extend(b[i+1:i+n])
        i += n
        if n != 255 and i < len(b)-1:
            d.append(0)
    assert i == len(b)-1 and int.from_bytes(d[:2], 'little') == len(d)-2
    return bytes(d[2:])


def oku(s):
    b = bytearray()
    while len(b) < 341:
        x = s.recv(1)
        assert x, 'Seri hat kapandı'
        b.extend(x)
        if x == b'\0':
            return coz(b)
    raise AssertionError('COBS sınırı')


def al(s, n):
    b = bytearray()
    while len(b) < n:
        x = s.recv(n-len(b))
        assert x, 'Kısa okuma'
        b.extend(x)
    return bytes(b)


def oturum(psk, ilk, son):
    return hkdf(hkdf(psk[16:], b'KG1-PSK'+psk[:16], ilk+son), b'MV1-UART')


def kg(psk, kok, yon, tur, no, veri):
    h = struct.pack('<2sBBBBxx16sQII', b'KG', 1, 2, yon, tur, psk[:16], no, 0, len(veri))
    k = hkdf(kok, b'KG1-DATA'+bytes([yon])+struct.pack('>I', no//1024))
    return h+ChaCha20Poly1305(k).encrypt(struct.pack('<IQ', yon, no), veri, h)


@contextmanager
def yardimci(w, imaj, dosyalar, kip='psk'):
    dosyali_fat(w/'sag.fat', {'gizli': dosyalar})
    hedef, = gpt(w/'sag.img', [(w/'sag.fat', 0, DATA)])
    a = arm(imaj, hedef.disk, 'max')
    a[a.index('-M')+1] += ',highmem=off'
    for ad in ('fc', 'rf'):
        a += ['-chardev', f'socket,id={ad},path={w}/{ad},server=on,wait=off']
    a += ['-device', 'pci-serial-2x,addr=3,chardev1=fc,chardev2=rf',
          '-serial', f'unix:{w}/kabuk,server=on,wait=on', '-nic', 'none', '-no-reboot']
    with (w/'arm.log').open('wb') as log, (w/'arm.err').open('wb') as hata:
        p = subprocess.Popen(a, stdout=hata, stderr=hata)
        try:
            with qmp_baglan(w/'kabuk', p) as c, qmp_baglan(w/'fc', p) as f, qmp_baglan(w/'rf', p) as r:
                f.settimeout(8)
                r.settimeout(8)
                bekle(c, log, b'kemgu> ', 60)
                c.sendall(b'mavlink kopru 1 1 --kip psk\n')
                assert b'mavlink kopru <ucus>' in bekle(c, log, b'kemgu> ', 8)
                c.sendall(f'mavlink kopru 1 2 --kip {kip}\n'.encode())
                bekle(c, log, b'MAV UART HAZIR', 12)
                yield f, r, c, log, hedef
        finally:
            p.terminate()
            p.wait(timeout=10)


def sinama(w, imaj):
    psk, k = os.urandom(48), os.urandom(32)
    with yardimci(w, imaj, {'hat.psk': psk, 'mav.key': k}) as (f, r, c, log, _):
        ilk = os.urandom(32)
        r.sendall(sar(b'MV1\0'+psk[:16]+ilk))
        selam = oku(r)
        assert selam[:20] == b'MV1\1'+psk[:16] and len(selam) == 52
        kok = oturum(psk, ilk, selam[20:])
        def gonder(tur, no, veri):
            r.sendall(sar(kg(psk, kok, 0, tur, no, veri)))
        def beklenen(tur, no, veri):
            assert oku(r) == kg(psk, kok, 1, tur, no, veri), ('KG', tur, no)
        gonder(1, 0, b'MVCAN')
        beklenen(1, 0, b'MVCAN')
        hb = paket(0, struct.pack('<IBBBBB', 0, 2, 3, 0, 3, 3))
        f.sendall(hb)
        beklenen(2, 1, hb)
        iyi = paket(21, b'\1\1', 1, 255, 190, k)
        yanlis = paket(21, b'\1\1', 1, 255, 190, os.urandom(32))
        gonder(3, 1, yanlis)
        gonder(3, 2, paket(21, b'\1\1', 1, 255, 190))
        gonder(3, 3, iyi)
        assert al(f, len(iyi)) == iyi
        gonder(3, 3, iyi)
        gonder(3, 4, iyi)
        bekle(c, log, b'GIZLI_HAT KOPUK', 15)
        gonder(3, 5, paket(21, b'\1\1', 2, 255, 190, k))
        son = paket(0, struct.pack('<IBBBBB', 1, 2, 3, 0, 3, 3), 1)
        f.sendall(hb + son)
        assert not select.select([f, r], [], [], .4)[0], 'Kopuk hatta iletim'
        gonder(1, 6, b'MVCAN')
        beklenen(1, 2, b'MVCAN')
        beklenen(2, 3, son)
        gonder(1, 7, b'MVSON')
        assert b'MAV iletim ret 1 5' in bekle(c, log, b'kemgu> ', 12)
        f.setblocking(False)
        try:
            assert not f.recv(1), 'Beklenmeyen komut'
        except BlockingIOError:
            pass
        print('ARM MAVLink UART telemetri, izinli istek, imza ve tekrar retleri OK', flush=True)


if __name__ == '__main__':
    with calisma_dizini('mav69-') as gecici:
        w = Path(gecici)
        sinama(w, derle(w/'arm', Path(sys.argv[1]), Path('build/kem_os_comb.kem')))
