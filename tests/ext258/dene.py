"""Dalga 251'in iz konuğunu ext2 komutlarıyla sür. Bütün imajlar geçicidir."""
from pathlib import Path
import re
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, 'tests/fs251')
from olc251 import (EXT, Qmp, bekle, denetle, derle, komut, qemu_ac, qmp_baglan)

KONUK = Path(__file__).with_name('konuk.kem.in')
EX = 0x44000000
KAYIT = struct.Struct('<8I256s256s')


def hazirla(w, boz=None):
    derle(w, yuk='iz', is_yuku=KONUK, boz=boz)


def imaj(w, dizinler, boy=1024):
    kok = w/'kok'
    for d, adlar in dizinler.items():
        klasor = kok/str(d)
        klasor.mkdir(parents=True)
        for ad in adlar:
            (klasor/ad).touch()
    p = w/'ilk.img'
    with p.open('wb') as f:
        f.truncate(EXT)
    sp.run(['mke2fs', '-q', '-t', 'ext2', '-b', str(boy), '-N', '7168',
            '-O', '^dir_index', '-d', kok, p], check=True)
    denetle(p, False)
    return p


def islem(tur, ad, hedef='', veri=(0, 0), d=1, ust=1, hata=''):
    a, b = ad.encode(), hedef.encode()
    assert 0 < len(a) <= 255 and len(b) <= 255
    return KAYIT.pack(tur, len(a), len(b), *veri, d, ust, bool(hata), a, b), hata


def kos(w, p, isler, sure=25, bozuk=False):
    girdi = w/'komut'
    girdi.write_bytes(struct.pack('<I', len(isler))+b''.join(x for x, _ in isler))
    assert girdi.stat().st_size < 0x51000000-0x49000000
    beklenen = ['BAS258']
    for i, (_, hata) in enumerate(isler):
        if hata:
            beklenen.extend([str(i), hata])
    beklenen.append(str(len(isler)))
    seri, yol = w/'seri', w/'qmp'
    argv = komut(['-m', '1024M', '-smp', '1', '-display', 'none', '-nic', 'none',
                  '-no-reboot', '-serial', 'stdio', '-monitor', 'none', '-kernel', w/'k.img',
                  '-device', f'loader,file={p},addr={EX},force-raw=on',
                  '-device', f'loader,file={girdi},addr=0x49000000,force-raw=on',
                  '-qmp', f'unix:{yol},server=on,wait=off'], hiz='auto')
    son, iz = w/'son.img', w/'iz'
    with seri.open('wb') as out, qemu_ac(argv, stdout=out, stdin=sp.DEVNULL) as proc, \
            qmp_baglan(yol, proc) as sock, sock.makefile('rwb', buffering=0) as f:
        q = Qmp(f, f)
        b = bekle('ext258', seri.read_bytes, lambda v: b'OK258\n' in v or b'PANIK' in v
                  or re.search(rb'HATA251\n[^\n]*\n', v), sure=sure, surec=proc, bildirim=seri)
        satir = b.decode().splitlines()
        assert satir[:-2] == beklenen and satir[-1] == 'OK258', satir
        n = int(satir[-2])
        assert 0 < n <= 0x18000000
        for ad, a, boy in [(son, EX, EXT), (iz, 0x51000008, n)]:
            ad.unlink(missing_ok=True)
            q.call('pmemsave', dict(val=a, size=boy, filename=str(ad)))
            assert ad.stat().st_size == boy
    if bozuk:
        assert son.read_bytes() == p.read_bytes(), 'ret imajı değiştirdi'
    else:
        denetle(son, False)
    return son, olaylar(iz.read_bytes(), p, son, isler)


def olaylar(iz, p, son, isler):
    disk = bytearray(p.read_bytes())
    i = 0
    sonuc, adim = [], []
    while i < len(iz):
        a, n = struct.unpack_from('<II', iz, i)
        o = a-EX
        i += 8
        if not n and o == 1:
            sonuc.append(adim)
            adim = []
            continue
        assert 0 <= o <= EXT-n and i+n <= len(iz) and n % 512 == 0
        assert n or not o
        disk[o:o+n] = iz[i:i+n]
        adim.append((o, iz[i:i+n]))
        i += n
    assert not adim and len(sonuc) == len(isler) and disk == son.read_bytes(), 'iz'
    for (_, hata), xs in zip(isler, sonuc, strict=True):
        if hata:
            assert not xs, 'hatalı işlem yazdı'
        if xs:
            assert not xs[-1][1], 'son boşaltma'
    return sonuc


def durum(p, d):
    s = sp.check_output(['debugfs', '-R', f'stat /{d}', p], stderr=sp.PIPE, text=True)
    return tuple(int(re.search(r'\b'+k+r':\s*(\d+)', s)[1]) for k in ('Size', 'Blockcount'))


def onar(p, olay):
    # Bir yazma tamamlandıktan sonra güç kesilirse o önek kendi başına onarılabilmeli.
    disk = bytearray(p.read_bytes())
    ara = p.with_name('kesinti.img')
    say = 0
    for o, b in olay:
        if b:
            disk[o:o+len(b)] = b
            ara.write_bytes(disk)
            r = sp.run(['e2fsck', '-fy', ara], stdout=sp.PIPE, stderr=sp.STDOUT)
            assert r.returncode in (0, 1), r.stdout
            denetle(ara, False)
            say += 1
    return say


def bozuk_imaj(w, p):
    # Çıktı konumunu grup ya da inode boyu varsaymadan debugfs ile bul.
    disk = bytearray(p.read_bytes())
    isler = []
    for n, ofs, deger, hata in [
        (12, 40+12*4, 1, 'ext2 dolu tablo yuvasi'),
        (268, 40+12*4, 0, 'ext2 bos dizin bloku'),
        (524, 40+13*4, EXT//1024, 'ext2 blok aralik disi'),
    ]:
        s = sp.check_output(['debugfs', '-R', f'imap /{n}', p], stderr=sp.PIPE, text=True)
        m = re.search(r'block (\d+), offset (0x[0-9a-fA-F]+)', s)
        i = int(m[1])*1024+int(m[2], 16)
        assert struct.unpack_from('<I', disk, i+4)[0] == n*1024
        struct.pack_into('<I', disk, i+ofs, deger)
        isler.append(islem(0, 'b'*248, d=n, hata=hata))
    q = w/'bozuk.img'
    q.write_bytes(disk)
    kos(w, q, isler, bozuk=True)


def buyume(w):
    # 248 baytlık ad 256 baytlık kayıt tutar. İlk blokta . ve .. bir yuva tüketir.
    esik = (12, 268, 524)
    p = imaj(w, {n: [str(i).zfill(248) for i in range(4*n-1)] for n in esik})
    isler = []
    for n in esik:
        ad = 'a'*248
        isler += [islem(0, ad, d=n, veri=(42, 33)), islem(3, ad, d=n, veri=(42, 33))]
    son, iz = kos(w, p, isler)
    for i, n in enumerate(esik):
        once, sonra = durum(p, n), durum(son, n)
        assert once[0] == n*1024, once
        assert sonra == (once[0]+1024, once[1]+2*(2, 3, 2)[i]), (n, once, sonra)
        assert 0 < len(iz[2*i]) < 32 and not iz[2*i+1], 'tarama yazdı'
    kesinti = onar(p, sum(iz, []))
    bozuk_imaj(w, p)
    print('BÜYÜME', esik, 'kesinti', kesinti, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='ext258-') as td:
        w = Path(td)
        hazirla(w)
        buyume(w)
    print('EXT258 OK', round(monotonic()-bas, 2), 'sn')
