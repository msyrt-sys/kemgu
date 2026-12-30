"""Aynı kökte üç dizin. KEMGU kodu kullanmadan mke2fs ve mkfs.fat ile kur."""
from pathlib import Path
import struct
import subprocess as sp

ADET = (1, 100, 5000)
EXT = 16 << 20
FAT = 70000 * 512


def denetle(p, fat):
    cmd = ['fsck.fat', '-n'] if fat else ['e2fsck', '-fn']
    r = sp.run([*cmd, p], stdout=sp.PIPE, stderr=sp.STDOUT)
    if r.returncode:
        raise AssertionError(r.stdout.decode(errors='replace'))


def ext2(w):
    kok = w/'kok'
    kok.mkdir()
    for n in ADET:
        d = kok/f'D{n}'
        d.mkdir()
        for i in range(1, n+1):
            (d/f'Belge-{i:05}.txt').touch()
    alt = kok/'Z'
    alt.mkdir()
    (alt/'mutlak').symlink_to('/D1')
    (alt/'goreli').symlink_to('../D1')
    (alt/'dongu').symlink_to('dongu')
    p = w/'ext2.img'
    with p.open('wb') as f:
        f.truncate(EXT)
    sp.run(['mke2fs', '-q', '-t', 'ext2', '-b', '4096', '-N', '6144',
            '-O', '^dir_index', '-d', kok, p], check=True)
    denetle(p, False)
    return p


def kayit(ad, kume=0, dizin=False):
    return struct.pack('<11sB8xH4xH4x', ad.ljust(11).encode(), 16 if dizin else 32, kume >> 16, kume & 65535)


def uzun(i):
    k = kayit(f'B{i:07}TXT')
    s = 0
    for x in k[:11]:
        s = (((s & 1) << 7) + (s >> 1) + x) & 255
    ad = (f'Belge-{i:05}.txt\0').encode('utf-16le').ljust(52, b'\xff')
    def parca(no, b):
        return struct.pack('<B10sBBB12s2x4s', no, b[:10], 15, 0, s, b[10:22], b[22:])
    return parca(66, ad[26:])+parca(1, ad[:26])+k


def fat32(w):
    p = w/'fat.img'
    with p.open('wb') as f:
        f.truncate(FAT)
    sp.run(['mkfs.fat', '--invariant', '-F32', '-s1', p], check=True, stdout=sp.DEVNULL)
    b = bytearray(p.read_bytes())
    ilk = struct.unpack_from('<H', b, 14)[0]
    boy = struct.unpack_from('<I', b, 36)[0]
    veri = ilk+2*boy
    c = 3
    for j, n in enumerate(ADET):
        o = veri*512+j*32
        b[o:o+32] = kayit(f'D{n}', c, True)
        d = kayit('.', c, True)+kayit('..', 0, True)+b''.join(uzun(i) for i in range(1, n+1))
        a = (veri+c-2)*512
        b[a:a+len(d)] = d
        son = c+(len(d)+511)//512
        while c < son:
            for bas in (ilk, ilk+boy):
                struct.pack_into('<I', b, bas*512+c*4, c+1 if c+1<son else 0xfffffff)
            c += 1
    for l in (1, 7):
        # Geçerli fakat dolu bir ipucu, boş küme taramasını da ölçer.
        struct.pack_into('<II', b, l*512+488, struct.unpack_from("<I", b, 32)[0]-veri-(c-2), 2)
    p.write_bytes(b)
    denetle(p, True)
    return p
