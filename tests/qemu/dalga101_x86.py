"""Aynı bariyer ve semafor deneyini gerçek UEFI açılışında çalıştır."""
import os
from pathlib import Path
import re
import struct
import subprocess

from bekle import bekle, BeklemeAsimi
from calisma_dizini import calisma_dizini
from smp_kahin import acilis, bellek, kesif, sayac, semboller


def kos(w, n, tur):
    sim = semboller(w/'k.elf')
    with acilis(w/str(n),w/'pc.img',n) as (q,p,seri):
        kesif(q,p,seri,w,sim,n)
        k = sayac(q,w,sim['smp_deney_alani'])
        assert k and k % 64 == 0

        def oku():
            ham = bellek(q,w,k+512,n*512)
            return seri.read_bytes(), list(struct.iter_unpack('<64Q',ham))

        try:
            bekle('bariyer',oku,lambda v: re.search(rb'D101 SON [0-9a-fA-F]+\r?\n',v[0]),
                  sure=35,aralik=.2,surec=p,ilerleme=lambda v:sum(r[36] for r in v[1]))
        except BeklemeAsimi:
            ad = ['başlangıç','kilit','semafor','bariyer','bitti']
            print([(i,ad[r[35]],r[36],r[37]) for i,r in enumerate(oku()[1])],flush=True)
            raise
        q.call('stop')
        veri, kayit = oku()
        bilet, sunulan = struct.unpack('<II',bellek(q,w,k,8))
        izin, kilit, sem = struct.unpack('<3Q',bellek(q,w,k+64,24))
        assert bilet == sunulan == sum(r[38] for r in kayit) >= n*tur
        assert izin == 1 and kilit == sem == n*tur
        derinlik = struct.unpack(f'<{n}Q', bellek(q,w,k+96,8*n))
        assert all(128 <= d < 16384 for d in derinlik), derinlik
        print('BSP/AP yığın (bayt)', derinlik, flush=True)
        assert all(r[35:38] == (4,tur,tur) and r[38]>=tur for r in kayit)
        sonuc, = re.findall(rb'D101 SON ([0-9a-fA-F]+)\r?\n',veri)
        assert int(sonuc,16)==sem
        print('x86 SMP',n,'kilit',kilit,'semafor',sem,'bariyer',tur,'bilet',bilet,flush=True)


def matris(tur=100000):
    with calisma_dizini(prefix='d101-x-') as td:
        w = Path(td)
        ek = Path(__file__).with_name('dalga101_smp.kem').read_text(encoding='utf-8')
        ek += Path(__file__).with_suffix('.kem').read_text(encoding='utf-8')
        kaynak = w/'kem_os_x86_uefi.kem'
        ana = Path('test/ornekler/kem_os_x86_uefi.kem').read_text(encoding='utf-8')
        kaynak.write_text(ana+f'\nsabit D101_TUR: tam64={tur};\n'+ek,encoding='utf-8')
        subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,
                       env=dict(os.environ,UEFI_KAYNAK=str(kaynak),UEFI_CALISMA_DIZINI=str(w),
                                UEFI_PC_URET='1',UEFI_PC_GECICI='1',UEFI_YALNIZ_DERLE='1'))
        for n in (2,4):
            kos(w,n,tur)


if __name__ == '__main__':
    matris()
