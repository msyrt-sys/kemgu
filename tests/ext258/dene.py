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
    return derle(w, yuk='iz', is_yuku=KONUK, boz=boz)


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


def kos(w, p, isler, sure=25, bozuk=False, say=False):
    girdi = w/'komut'
    girdi.write_bytes(struct.pack('<I', len(isler))+b''.join(x for x, _ in isler))
    assert girdi.stat().st_size < 0x51000000-0x49000000
    beklenen = ['BAS258']
    for i, (_, hata) in enumerate(isler):
        if hata:
            beklenen.extend([str(i), hata])
    beklenen.append(str(len(isler)))
    seri, yol = w/'seri', w/'qmp'
    ek = ['-plugin', f'{w}/say.so,yol={w}/say'] if say else []
    argv = komut(['-m', '1024M', '-smp', '1', '-display', 'none', '-nic', 'none',
                  '-no-reboot', '-serial', 'stdio', '-monitor', 'none', '-kernel', w/'k.img',
                  '-device', f'loader,file={p},addr={EX},force-raw=on',
                  '-device', f'loader,file={girdi},addr=0x49000000,force-raw=on',
                  '-qmp', f'unix:{yol},server=on,wait=off', *ek], hiz='tcg' if say else 'auto')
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


def bmap(p, d, blok):
    no = int(sp.check_output(['debugfs', '-R', f'bmap /{d} {blok}', p], stderr=sp.PIPE))
    assert 0 < no < EXT//1024
    return no*1024


def dolu_imaj(w, p):
    # 1 KiB bloklu imajda çift dolaylı dala geçmek için üç boş blok gerekli.
    # Bir veya iki blok bırak. Ayırma başladıktan sonra tablo sığmamalı.
    q = w/'dolu.img'
    disk = p.read_bytes()
    bos = struct.unpack_from('<I', disk, 1024+12)[0]
    n = max(i for i in range(269, bos) if i+2+(i-268+255)//256 < bos)
    q.write_bytes(disk)
    dolgu = w/'dolgu'
    dolgu.write_bytes(b'x'*(n*1024))
    sp.run(['debugfs', '-w', '-R', f'write {dolgu} /dolgu', q],
           check=True, stdout=sp.PIPE, stderr=sp.PIPE)
    assert struct.unpack_from('<I', q.read_bytes(), 1024+12)[0] in (1, 2)
    denetle(q, False)
    return q


def bozuk_imaj(w, p):
    # Çıktı konumunu grup ya da inode boyu varsaymadan debugfs ile bul.
    disk = bytearray(p.read_bytes())
    isler = []
    for n, ofs, deger, hata in [
        # Üçlü dolaylı boy bu bölüme sığmaz, blok tablosuna gelmeden reddedilir.
        (13, 4, (12+256+256**2+1)*1024, 'ext2 dizin boyu'),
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
    # Her sözcük konumunda NUL ve eğik çizgi. Geçersiz UTF-8 adı ext2'de yasaldır (fsonarim330 ext_ad).
    for j in range(8):
        d = 600+j
        bas = bmap(p, d, 0)
        i = disk.index(b'uzun-ad-258', bas, bas+1024)
        disk[i+j%4] = [0, 47][j//4]
        isler.append(islem(0, 'başka', d=d, hata='ext2 dizin adi'))
    q = w/'bozuk.img'
    q.write_bytes(disk)
    kos(w, q, isler, bozuk=True)


def buyume(w):
    # 248 baytlık ad 256 baytlık kayıt tutar. İlk blokta . ve .. bir yuva tüketir.
    esik = (1, 12, 13, 268, 269, 524)
    adlar = {n: [str(i).zfill(248) for i in range(4*n-1)] for n in esik}
    adlar.update({600+j: ['uzun-ad-258'] for j in range(12)})
    p = imaj(w, adlar)
    isler = []
    for n in esik:
        ad = 'a'*248
        isler += [islem(0, ad, d=n, veri=(42, 33)), islem(3, ad, d=n, veri=(42, 33))]
    son, iz = kos(w, p, isler)
    for i, n in enumerate(esik):
        once, sonra = durum(p, n), durum(son, n)
        assert once[0] == n*1024, once
        assert sonra == (once[0]+1024, once[1]+2*(1, 2, 1, 3, 1, 2)[i]), (n, once, sonra)
        xs = iz[2*i]
        assert 0 < len(xs) < 32 and not iz[2*i+1], 'tarama yazdı'
        # Dosya içeriğinden sonraki evrede yeni dizin bloku ve yeni tablolar var.
        assert xs[1] == (0, b'') and xs[2][0] == bmap(son, n, n), 'veri sırası'
        assert xs.index((0, b''), 2) == 2+(sonra[1]-once[1])//2, 'tablo sırası'
    kesinti = onar(p, sum(iz, []))
    bozuk_imaj(w, p)
    q = dolu_imaj(w, p)
    son, _ = kos(w, q, [islem(0, 'b'*248, d=268, hata='ext2 disk dolu')])
    assert son.read_bytes() == q.read_bytes(), 'yarım ayırma'
    print('BÜYÜME', esik, 'kesinti', kesinti, flush=True)


def degisim(w):
    # 269. blok çift dolaylıdır. 12 bloklu hedef ilk taşımada büyümeli.
    a = [str(i).zfill(248) for i in range(4*269-1)]
    p = imaj(w/'degisim', {1: a, 2: a[:47]})
    x, y, z = ('ö'*124, 'y'*248, 'z'*248)
    v = (113, 1025)
    isler = [
        islem(1, a[-1]), islem(0, x, veri=v), islem(2, x, y),
        islem(2, y, a[0], hata='var'), islem(3, y, veri=v),
        islem(2, y, z, ust=2), islem(3, z, d=2, veri=v),
        islem(2, z, x, d=2), islem(3, x, veri=v),
        islem(1, x), islem(1, x, hata='bulunamadi'),
        islem(4, y), islem(4, y, hata='var'), islem(2, y, z, ust=2),
        islem(5, z, d=2), islem(6, y), islem(1, y),
        islem(0, z, veri=v), islem(3, z, veri=v),
    ]
    son, iz = kos(w, p, isler)
    assert durum(son, 1) == durum(p, 1), 'yuva yeniden kullanılmadı'
    assert durum(son, 2) == (13*1024, 14*2), 'taşıma büyümesi'
    adres = bmap(p, 1, 268)
    assert iz[0][0][0] == adres and iz[0][1] == (0, b''), 'erken bırakma'
    assert iz[2].count((0, b'')) and sum(o == adres for o, _ in iz[2]) == 1, 'aynı blok'
    hedef = bmap(son, 2, 12)
    for i in (5, 13):
        j = next(j for j, (o, _) in enumerate(iz[i]) if o == adres)
        assert j > 1 and iz[i][j-1] == (0, b''), 'kaynak sırası'
        assert any(o == hedef and z.encode() in b for o, b in iz[i][:j-1]), 'hedef sırası'
    # Silinen yuvada son dosyanın adını debugfs'ten bağımsız olarak da denetle.
    assert z.encode() in son.read_bytes()[adres:adres+1024], 'yuva'
    print('DEĞİŞİM', len(iz), 'kesinti', onar(p, sum(iz, [])), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='ext258-') as td:
        w = Path(td)
        hazirla(w)
        buyume(w)
        degisim(w)
    print('EXT258 OK', round(monotonic()-bas, 2), 'sn')
