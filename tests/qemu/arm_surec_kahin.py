"""Aynı anda koşan dört EL0 bağlamını QMP'den ve gerçek miniFS diskinden denetle."""
import argparse
from pathlib import Path
import struct
from time import monotonic

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from smp_kahin import bellek, sayac, semboller
from qemu_arm import hizlandirici


def dene(img, hiz, gic):
    sim = semboller(img.with_suffix('.elf'))
    with calisma_dizini(prefix='arm-surec-') as td:
        w = Path(td)
        with makine(w,img,Path('build/kem_user.elf'),4,hiz,gic) as (q,p,seri):
            d = bekle('ARM süreçler hazır',lambda: sayac(q,w,sim['kap_etkin']),bool,sure=10,surec=p)
            gorulen = []
            son = monotonic()+12
            while not gorulen and monotonic()<son and b'ARM SUREC SON' not in seri.read_bytes():
                q.call('stop')
                kuyruk = bellek(q,w,d+128,4*64)
                pidler = [struct.unpack_from('<Q',kuyruk,64*i+8)[0] for i in range(4)]
                son_svc = [struct.unpack_from('<3Q',kuyruk,64*i+40) for i in range(4)]
                if set(pidler)=={1,2,3,4} and pidler==[svc[0] for svc in son_svc]:
                    for i,pid in enumerate(pidler):
                        r = d+4224+(pid-1)*160
                        tt,sahip,durum = struct.unpack('<3Q',bellek(q,w,r+8,24))
                        assert sahip==i+1 and durum==2 and tt >> 48 == pid
                        assert tt == son_svc[i][1] and son_svc[i][2] & 255 == i
                        gorulen.append((i,pid,hex(tt)))
                q.call('cont')
            bekle('ARM süreçler bitti',seri.read_bytes,lambda b:b'ARM SUREC SON' in b,sure=12,surec=p)
            q.call('stop')
            kayıt = list(struct.iter_unpack('<20Q',bellek(q,w,d+4224,4*160)))
            print(f'ARM SÜREÇ {hiz} v{gic} eşzamanlı={gorulen} '
                  f'maskeler={[r[4] for r in kayıt]} çıkış={[r[5] for r in kayıt]} '
                  f'BSP servis={[r[16] for r in kayıt]}',flush=True)
            assert len(q.call('query-cpus-fast'))==len(gorulen)==4
            assert len({r[11] for r in kayıt})==4
            for i,r in enumerate(kayıt):
                assert r[2]==0 and r[3]==4 and r[5]==0 and r[6]==r[1] and r[8]==i+1
                assert r[10]==1 and r[16]==2 and sayac(q,w,r[11])==i+1
        disk = (w/'disk.img').read_bytes()
        assert disk[:4]==b'MFS1' and disk[512:516]==b'test' and disk[1024:1027]==b'ARM'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--derleyici', choices=('kemgu', 'codegen'), default='kemgu')
    parser.add_argument('--yalniz-kvm', action='store_true')
    secim = parser.parse_args()
    kvm = hizlandirici() == 'kvm'
    if secim.yalniz_kvm and not kvm:
        parser.error('ARM KVM erişimi yok')
    kipler = [] if secim.yalniz_kvm else [('tcg', 2), ('tcg', 3)]
    if kvm:
        kipler.append(('kvm', 3))
    with calisma_dizini(prefix='arm-surec-derle-') as td:
        img=deney_derle(Path(td),'arm_surec_konuk.kem',derleyici=Path('build') / secim.derleyici)
        for hiz,gic in kipler:
            dene(img,hiz,gic)
