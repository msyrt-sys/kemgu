"""Gerçek EL1 BRK yığınları, kilit son tarihi, SGI sonrası duran sayaçlar."""
from pathlib import Path
import struct
from time import monotonic

from arm_deney_derle import deney_derle
from arm_smp_kahin import cpu_aff, makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from smp_kahin import bellek, sayac, semboller
from qemu_arm import hizlandirici


def dene(img,hiz,gic,n):
    sim=semboller(img.with_suffix('.elf'))
    with calisma_dizini(prefix='arm-panik-') as td:
        w=Path(td)
        with makine(w,img,Path('build/kem_user.elf'),n,hiz,gic) as (q,p,seri):
            bekle('İstisna yığınları',seri.read_bytes,lambda b:b'ARM PANIK DENEY' in b,sure=10,surec=p)
            aff=cpu_aff(q,w,sim)
            assert len(q.call('query-cpus-fast'))==n==len(aff)
            alan=sayac(q,w,sim['kas_kayitlar']) if n>1 else sim['kah_bsp_kaydi']
            meta=[sayac(q,w,alan+i*512+496) for i in range(n)]
            assert all(a+16384<=b for a,b in zip(sorted(meta),sorted(meta)[1:]))
            def oku():
                return [struct.unpack('<13Q',bellek(q,w,a,104)) for a in meta]
            def tikler():
                return ([sayac(q,w,alan+i*512+128) for i in range(n)] if n>1
                        else [sayac(q,w,sim['kem_tik'])])
            try:
                rows=bekle('Bütün çekirdekler panikte durdu',oku,lambda rr:all(r[6]==1 for r in rr),sure=1.5,surec=p)
            except (TimeoutError,RuntimeError,AssertionError):
                ilk=tikler()
                bekle('Duran ve ilerleyen CPU ayrımı',tikler,lambda t:t!=ilk,sure=.5,surec=p)
                print(f'ARM PANIK EKSİ {hiz} n={n} duruş={[r[6] for r in oku()]} tık={ilk}/{tikler()}',flush=True)
                raise
            ilk=tikler()
            bas=monotonic()
            def sabit():
                assert tikler()==ilk
                return monotonic()-bas>=.1
            bekle('On timer periyodu',sabit,sure=2,surec=p)
            q.call('stop')
            for i,(a,r) in enumerate(zip(meta,rows)):
                assert r[4]==1 and a+128<=r[1]<a+16384 and not a<=r[0]<a+16384
                assert r[3] & 0xff00ffffff == aff[i] and r[2]>>26==60
                assert r[2]&65535 == (0x1917 if i==int(n>1) else 0x1918)
            t=rows[int(n>1)]
            hz=sayac(q,w,sim['kem_timer_aralik'])*100
            assert t[7] and t[12]==1 and hz//20<=t[11]<2*hz
            print(f'ARM PANIK {hiz} v{gic} n={n} yığın={[hex(r[1]) for r in rows]} '
                  f'aşım={1000*t[11]/hz:.2f}ms duran={n} tık={ilk}',flush=True)


if __name__=='__main__':
    with calisma_dizini(prefix='arm-panik-derle-') as td:
        img=deney_derle(Path(td),'arm_saglamlik_konuk.kem')
        for hiz,gic in [('tcg',2),('tcg',3)]+([('kvm',3)] if hizlandirici()=='kvm' else []):
            for n in (1,2,4,8):
                dene(img,hiz,gic,n)
