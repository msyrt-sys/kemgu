"""Gerçek sans-IO sürücüleri ve bağımsız aygıt modelleri. Eski sürüm yerel Git nesnesidir."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import shutil
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from olc import D, oku, yaz
sys.path.insert(0, str(D.parent/'oshiz220'))
from ortak import derle

TABAN = '10cf8788746eea2899bafe0aa0d8c5759d3bc7ff'
KAYNAK = ('nvme/komut', 'nvme/cekirdek', 'ahci/komut', 'ahci/cekirdek', 'usb/depo', 'usb/xhci_trb')
TUR = {
    'nvme': ('NvmeDurum', 'SahteNvme', '65536,4'),
    'ahci': ('AhciDurum', 'SahteAhci', '65536,-1'),
    'usb': ('UsbDepo', 'SahteDepo', '65536,8196,4152,1,2,130,1'),
}


def kur(w, ad, adet, eski):
    w.mkdir()
    shutil.copytree('drivers', w/'drivers')
    shutil.copytree(Path('tests/drivers')/ad, w/'tests/drivers'/ad)
    if eski:
        for yol in KAYNAK:
            p = Path('drivers')/(yol+'.kem')
            (w/p).write_bytes(sp.check_output(['git', 'show', f'{TABAN}:{p}']))
    durum, sahte, ayar = TUR[ad]
    yanit = 'sahte_'+('depo' if ad == 'usb' else ad)
    metin = oku(D/'iz.kem.in')
    for k, v in dict(MODUL=ad+('::depo' if ad == 'usb' else '::cekirdek'),
                     SURUCU='usb_depo' if ad == 'usb' else ad, DURUM=durum, SAHTE=sahte,
                     YANIT=yanit, MODEL=ad+'::'+yanit, AYAR=ayar, ADET=str(adet), AD=ad).items():
        assert k in metin, k
        metin = metin.replace(k, v)
    yaz(w/'iz.kem', metin)
    return derle(w, 'iz.kem', 'iz')


def coz(ad, kayit):
    # Modelin çözümünden bağımsız olarak SQ, FIS ve CBW alanlarını oku.
    komut = []
    veri = bytearray()
    for p, b in kayit:
        if ad == 'nvme' and 73728 <= p < 77824:
            assert len(b) == 64
            op = {0: 'F', 1: 'Y', 2: 'O'}[b[0]]
            lba, n = struct.unpack_from('<QH', b, 40)
            n = n+1 if op != 'F' else 0
        elif ad == 'ahci' and p == 69632:
            op = {234: 'F', 53: 'Y', 37: 'O'}[b[2]]
            lba = int.from_bytes(b[4:7]+b[8:11], 'little')
            n = int.from_bytes(b[12:14], 'little')
        elif ad == 'usb' and p == 131072 and len(b) == 31:
            op = {53: 'F', 42: 'Y', 40: 'O'}[b[15]]
            lba, n = struct.unpack_from('>IxH', b, 17)
        else:
            if p == {'nvme': 81920, 'ahci': 73728, 'usb': 131072}[ad]:
                veri.extend(b)
            continue
        komut.append((op, lba, n))
    return komut, veri


def denetle(ad, tohum, adet, iz, disk, flush):
    bek = bytearray(513*512)
    t = 238+ord(tohum)
    say = Counter()
    pos = 0
    for i in range(adet):
        t = (t*1664525+1013904223) & 0xffffffff
        n = 129 if i % 251 == 0 else 1+(t >> 8) % 4
        lba = (t >> 12) % 384
        op = 'F' if t % 11 == 0 else 'O' if t % 11 <= 5 else 'Y'
        say[op] += 1
        kayit = []
        while True:
            p, boy = struct.unpack_from('<II', iz, pos)
            pos += 8
            b = iz[pos:pos+boy]
            pos += boy
            assert len(b) == boy
            if not p:
                break
            kayit.append((p, b))
        komut, veri = coz(ad, kayit)
        sinir = 16 if ad == 'nvme' else 128
        sira = [('F', 0, 0)] if op == 'F' else [
            (op, lba+j, min(n-j, sinir)) for j in range(0, n, sinir)]
        assert komut == sira, ('sıra', ad, i, komut, sira)
        aralik = slice(lba*512, (lba+n)*512)
        assert b == (bek[aralik] if op == 'O' else b''), ('okuma', ad, i)
        if op == 'Y':
            bek[aralik] = b''.join(DESEN[(t+j)&255] for j in range(n))
            assert veri == bek[aralik], ('yazma', ad, i)
        else:
            assert not veri
    assert pos == len(iz) and flush == say['F'], ('son', pos, len(iz), flush)
    assert bek == disk, ('imaj', ad)
    return say


DESEN = [bytes((t+j*31)&255 for j in range(512)) for t in range(256)]


def esle(ad, taban=True, dene=None):
    dilim = 40 if ad == "nvme" else 30
    adet = 1000
    ozet = sha256()
    with TemporaryDirectory(dir='build', prefix='iz238-') as td:
        w = Path(td)
        yollar = [kur(w/'yeni', ad, adet, False)]
        if taban:
            yollar.append(kur(w/'eski', ad, adet, True))
        say = Counter()
        for i in range(dilim):
            tohum = chr(1+i+dict(nvme=0, ahci=40, usb=70)[ad])
            sonuc = []
            for p in yollar:
                iz, disk = p.parent/'iz.bin', p.parent/'disk.img'
                iz.unlink(missing_ok=True)
                disk.unlink(missing_ok=True)
                flush = int(sp.check_output([p, tohum, iz, disk], timeout=45))
                sonuc.append((iz.read_bytes(), disk.read_bytes(), flush))
            if taban:
                assert sonuc[0] == sonuc[1], ('eşlik', ad, i)
            say.update(denetle(ad, tohum, adet, *sonuc[0]))
            for b in sonuc[0][:2]:
                ozet.update(struct.pack('<Q', len(b)))
                ozet.update(b)
            if i == 0 and dene:
                dene(ad, tohum, adet, *sonuc[0])
        print('IZ238', ad, sum(say.values()), dict(say), ozet.hexdigest(), flush=True)
        return say, ozet.hexdigest()


if __name__ == '__main__':
    for ad in sys.argv[1:] or TUR:
        esle(ad)
