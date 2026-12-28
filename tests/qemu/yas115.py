"""Aynı imajın ardışık masaüstü turlarında TCG bloklarını ve süreyi ölç."""
from contextlib import contextmanager, redirect_stdout
import io
import json
from pathlib import Path
import struct
import subprocess
import time

from masa108 import seri
from pxe107 import konuk
from dalga75 import Bellek
from yuk.masa108 import tur

BOY = (1024, 768)


def bellek_bekle():
    while True:
        for satir in Path('/proc/meminfo').read_text(encoding='ascii').splitlines():
            if satir.startswith('MemAvailable:') and int(satir.split()[1]) >= 8*1024**2:
                return
        time.sleep(5)


class Sayac:
    def __init__(self, d, *elfler):
        self.yol = d/'say.bin'
        self.kol = d.parent.name if d.name == 'pxe' else d.name
        simge = {}
        for elf in elfler:
            for satir in subprocess.check_output(['nm', '-S', elf], text=True).splitlines():
                alan = satir.split()
                if len(alan) == 4 and alan[2] in ('t', 'T'):
                    bas, boy = [int(a, 16) for a in alan[:2]]
                    if boy:
                        simge[bas] = (bas+boy, elf.stem+'/'+alan[-1])
        self.ad = ['diger']
        with self.yol.open('wb') as f:
            f.write(bytes(24))
            for bas, (son, ad) in sorted(simge.items()):
                self.ad.append(ad)
                f.write(struct.pack('=QQQ', bas, son, 0))
        so = d/'say.so'
        bellek_bekle()
        subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC',
                        'tests/qemu/say115.c', '-o', so], check=True)
        self.ek = ['-plugin', f'{so},yol={self.yol}']

    def oku(self):
        return [n for _, _, n in struct.iter_unpack('=QQQ', self.yol.read_bytes())]

    def fark(self, once):
        fark = [a-b for a, b in zip(self.oku(), once, strict=True)]
        assert sum(fark) > 0 and min(fark) >= 0
        return {k: n for k, n in zip(self.ad, fark, strict=True) if n}


def heap(m):
    bos = m.sayi('kem_bos')
    alt, ust = m.adres['__heap_start'], m.sayi('kem_bump')
    blok = {}
    while bos:
        assert alt <= bos < ust and bos not in blok
        boy, sonraki = struct.unpack('<QQ', m.oku(bos, 16))
        assert 16 <= boy <= ust-bos
        blok[bos] = boy
        bos = sonraki
    return dict(blok=len(blok), en_buyuk=max(blok.values(), default=0), bump=ust-alt)


@contextmanager
def izle(d, cmd, unix):
    (d/'ilk.fd').write_bytes((d/'vars.fd').read_bytes())
    say = Sayac(d, d.parent/'k.elf', d.parent/'masa.elf')
    (d/'komut.json').write_text(json.dumps(cmd), encoding='utf-8')
    bellek_bekle()
    with seri(d, cmd+say.ek, unix) as (q, s):
        assert len(q.call('query-cpus-fast')) == 1
        s.say = say
        s.m = Bellek(d.parent, q)
        yield q, s


def olc(s, islem, no):
    once = s.say.oku()
    bas = time.monotonic_ns()
    with redirect_stdout(io.StringIO()):
        r = islem()
    ms = (time.monotonic_ns()-bas)/1e6
    fark = s.say.fark(once)
    r.update(kol=s.say.kol, tur=no, gecikme_ms=ms, komut=sum(fark.values()), kopma=s.kopma)
    if no in (1, 2, 3, 10, 100, 480, 1000):
        s.m.q.call('stop')
        try:
            r.update(heap(s.m))
            for k in ('bs_gunluk_konum', 'ag_gunluk_konum', 'kxs_havuz_dolu'):
                if k in s.m.adres:
                    r[k] = s.m.sayi(k)
            if 'kdl_dilim_tablo' in s.m.adres:
                tablo = s.m.oku(s.m.adres['kdl_dilim_tablo'], 272*8)
                r['etkin'] = sum(struct.unpack_from('<Q', tablo, i*272+160)[0]
                                 not in (0, 3, 4) for i in range(8))
        finally:
            s.m.q.call('cont')
        (s.say.yol.parent/f'{no}.json').write_text(json.dumps(fark), encoding='utf-8')
    print(json.dumps(r), flush=True)
    return r


@contextmanager
def kopya(s, ad):
    """Aynı imzalı PXE dosyalarını oku. Yazılabilir OVMF ve diskler ayrıdır."""
    from shutil import copyfile
    from yuk.uzun107 import komut
    from pxe107 import yazma
    kaynak = s.say.yol.parent
    d = kaynak.parent.parent/ad/'pxe'
    d.mkdir(parents=True)
    for elf in ('k.elf', 'masa.elf'):
        copyfile(kaynak.parent/elf, d.parent/elf)
    for disk in ('usb.img', 'nvme.img'):
        copyfile(kaynak/disk, d/disk)
    copyfile(kaynak/'ilk.fd', d/'vars.fd')
    argv = json.loads((kaynak/'komut.json').read_text(encoding='utf-8'))
    cmd = [arg if 'tftp=' in arg else arg.replace(str(kaynak), str(d)) for arg in argv]
    with izle(d, cmd, True) as (q, yeni):
        q.call('cont')
        v = yeni.bekle(sure=150)
        assert v.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI AG IMZA OK' in v
        assert b'RAMDISK kok /ev salt okunur' in v and b'DISK RAM' in v
        komut(yeni, 'ag', b'NIC e1000e')
        komut(yeni, 'ag dhcp', b'DHCP OK')
        from bekle import bekle
        bekle('DHCP', lambda: komut(yeni, 'ag durum'), lambda r: b'DHCP 3 ip 10.0.2.15 ' in r)
        yield yeni
        yazma(q)


def aralik(fark):
    # Eş farklarında Bartlett ağırlıklı Newey-West ortalama standart hatası.
    from statistics import fmean
    from math import sqrt
    n = len(fark)
    assert n >= 60
    ort = fmean(fark)
    u = [v-ort for v in fark]
    toplam = sum(v*v for v in u)
    k = int(n**(1/3))
    for i in range(1, k+1):
        toplam += 2*(1-i/(k+1))*sum(a*b for a, b in zip(u, u[i:]))
    yarim = 1.96*sqrt(max(0, toplam)/(n*(n-1)))
    return [ort, ort-yarim, ort+yarim]


def esle(ad, sol, sag, tur_al, n=60):
    from random import Random
    assert n >= 60 and n % 2 == 0
    sira = [0, 1]*(n//2)
    Random(115).shuffle(sira)
    fark = {'gecikme_ms': [], 'komut': [], 'yuzde': []}
    for i, ilk in enumerate(sira, 1):
        cift = {}
        for j in (ilk, 1-ilk):
            cift[j] = tur_al((sol, sag)[j], ad == 'arti' and j == 0)
        for k in ('gecikme_ms', 'komut'):
            fark[k].append(cift[0][k]-cift[1][k])
        fark['yuzde'].append(100*fark['komut'][-1]/cift[1]['komut'])
        print('ÇİFT', ad, i, ilk, json.dumps(cift), flush=True)
    sonuc = {k: aralik(v) for k, v in fark.items()}
    print('SONUÇ', ad, json.dumps(sonuc), flush=True)
    ort, alt, ust = sonuc['yuzde']
    if ad == 'sifir':
        assert alt <= 0 <= ust, ('İki taze konuk ayrıştı', sonuc)
    if ad == 'arti':
        assert alt > 0 and 9 <= ort <= 11, ('Ek iş kalibrasyonu', sonuc)
    return sonuc


def tam(s, ek=False):
    # Olumlu kontrolde son açık pencerenin özetini konukta yeniden hesapla.
    from yuk.masa108 import Masa
    s.no = getattr(s, 'no', 0)+1
    def calis():
        asil = s.komut

        def komut(satir, **kw):
            if satir == 'masa kayit kapat':
                s.komut = asil
                # 1024×768'de bir özet yaklaşık 9,45 milyon komut.
                # round(0.1 * 1970 / 9.45) = 21. Gerçek oranı sayaçla sına.
                for _ in range(21):
                    Masa(s, *BOY).denetle('Ek özet')
            return asil(satir, **kw)
        try:
            if ek:
                s.komut = komut
            r = tur(s, BOY)
            assert r['adim'] == 39
            return r
        finally:
            s.komut = asil
    return olc(s, calis, s.no)


def uzun(w, kip):
    bellek_bekle()
    with konuk(w/'ana', kip=BOY, oturum_ac=izle) as (s, _):
        if kip == 'kontrol':
            with kopya(s, 'sifir') as t:
                for _ in range(2):
                    tam(s)
                    tam(t)
                esle('sifir', s, t, tam)
                esle('arti', s, t, tam)
            return
        for _ in range(480):
            tam(s)
        with kopya(s, 'taze') as t:
            for _ in range(2):
                tam(t)
            esle('yas', s, t, tam)
        for _ in range(s.no, 1000 if kip == 'bin' else 540):
            tam(s)


if __name__ == '__main__':
    import argparse
    from tempfile import mkdtemp
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kip', choices=('uzun', 'bin', 'kontrol'))
    a = p.parse_args()
    w = Path(mkdtemp(dir='build', prefix='yas115-')).resolve()
    print('Kayıt', w)
    uzun(w, a.kip)
