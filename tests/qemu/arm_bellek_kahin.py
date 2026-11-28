"""Aynı turda canlı kalan heap blokları ve fiziksel çerçeveler için sahiplik hesabı."""
from pathlib import Path
import re
import struct

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from smp_kahin import bellek, sayac, semboller
from qemu_arm import hizlandirici


def ap_tahsis_yolu(imaj):
    ir = (imaj.parent / 'cekirdek.ll').read_text(encoding='utf-8')
    islev = dict(re.findall(r'^define [^@\n]*@([\w.]+)\([^\n]*\) [^{\n]*\{\n(.*?)^\}',
                            ir, re.M | re.S))
    gorulen = set()
    # İkinci kök, BLR ile çağrılan bu deneyin tek iş kutusu hedefidir.
    bekleyen = ['kem_arm_ap', 'kab_isci']
    while bekleyen:
        ad = bekleyen.pop()
        if ad in gorulen:
            continue
        gorulen.add(ad)
        for cagir in re.findall(r'\bcall [^@\n]*@([\w.]+)\(', islev[ad]):
            assert not cagir.startswith('kdl_bolge_'), (ad, cagir)
            if cagir in islev:
                bekleyen.append(cagir)
    assert '@smp_heap_ayir(' in islev['malloc'] and '@smp_heap_iade(' in islev['free']
    print(f'AP çağrı ağında {len(gorulen)} işlev, bölge tahsis çağrısı 0', flush=True)


def dene(imaj, hiz, gic, n):
    sim = semboller(imaj.with_suffix('.elf'))
    with calisma_dizini(prefix='arm-bellek-') as td:
        w = Path(td)
        with makine(w, imaj, Path('build/kem_user.elf'), n, hiz, gic) as (q,p,seri):
            s = bekle('ARM ortak ayırıcılar', seri.read_bytes, lambda b: b'ARM BELLEK' in b and b'\n' in b,
                      sure=15, surec=p)
            q.call('stop')
            assert len(q.call('query-cpus-fast')) == n
            alan = sayac(q,w,sim['kas_kayitlar'])
            cpu = list(struct.iter_unpack('<64Q', bellek(q,w,alan,n*512)))
            k = sayac(q,w,sim['kaf_yonetim'])
            d = sayac(q,w,sim['kab_tablo'])
            hata,h1,h2,f1,f2 = struct.unpack('<5Q',bellek(q,w,d,40))
            print(f'ARM BELLEK {hiz} v{gic} n={n} durum={s.strip()!r} hata={hata} '
                  f'heap={h1}/{h2} çerçeve={f1}/{f2} CPU ham tahsis={[r[60] for r in cpu]}',flush=True)
            assert s.splitlines()[-1] == b'ARM BELLEK OK' and hata == 0
            assert h1 == h2 and f1 == f2 == 256
            assert all(r[60] == r[61] == 64 for r in cpu)
            assert not any(bellek(q,w,k+256,256*8))
            taban = sayac(q,w,k+128)
            veri = bellek(q,w,d+256,n*64*24)
            for tur in range(64):
                tur_verisi = veri[24*n*tur:24*n*(tur+1)]
                aralik = []
                for i,(h,f,kim) in enumerate(struct.iter_unpack('<3Q',tur_verisi)):
                    assert kim == tur*n+i+1 and h % 16 == f % 4096 == 0
                    assert sim['__heap_start'] <= h < sim['__heap_end'] and taban <= f < taban+256*4096
                    aralik.extend([(h,h+64+16*i),(f,f+4096)])
                aralik.sort()
                assert all(a[1] <= b[0] for a,b in zip(aralik,aralik[1:])), tur


if __name__ == '__main__':
    with calisma_dizini(prefix='arm-bellek-derle-') as td:
        imaj = deney_derle(Path(td),'arm_bellek_konuk.kem')
        ap_tahsis_yolu(imaj)
        for hiz in ['tcg'] + (['kvm'] if hizlandirici()=='kvm' else []):
            for n in (4,8):
                dene(imaj,hiz,3 if hiz=='kvm' else 2,n)
