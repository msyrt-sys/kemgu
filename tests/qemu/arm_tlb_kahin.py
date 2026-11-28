"""AP'de geçerli eşlemenin imzası ve kaldırma sonrası iki gerçek çeviri sonucu."""
from pathlib import Path
import struct
import subprocess

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from smp_kahin import bellek, sayac, semboller
from qemu_arm import hizlandirici


def yayin_dogrula(elf):
    # Yanlış kapsamlı bir ikili çok çekirdekli konuğa yüklenmeden yakalanır.
    asm = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn', elf], text=True)
    kod = [' '.join(l.partition(':')[2].split()) for l in asm.splitlines() if ':' in l]
    gorulen = set()
    for i, k in enumerate(kod):
        if k.startswith(('tlbi vae1', 'tlbi aside1')):
            komut = k.split()[1].rstrip(',')
            assert komut in ('vae1is', 'aside1is'), ('yayın kapsamı', k)
            assert kod[i-1]=='dsb ishst' and kod[i+1:i+3]==['dsb ish','isb'], k
            gorulen.add(komut)
    assert gorulen == {'vae1is', 'aside1is'}, gorulen


def dene(imaj, hiz, gic):
    elf = imaj.with_suffix('.elf')
    yayin_dogrula(elf)
    sim = semboller(elf)
    with calisma_dizini(prefix='arm-tlb-') as td:
        w = Path(td)
        with makine(w, imaj, Path('build/kem_user.elf'), 2, hiz, gic) as (q,p,seri):
            bekle('ARM TLB çekirdekler arası ölçüm', seri.read_bytes, lambda b: b'ARM TLB SON' in b, sure=10, surec=p)
            q.call('stop')
            d = sayac(q,w,sim['kat_sonuc'])
            faz, once, imza, sonra, pa, bsp, ap, bos = struct.unpack('<8Q',bellek(q,w,d,64))
            print(f'ARM TLB {hiz} v{gic} AP={ap} PA={pa:#x} PAR={once:#x}/{sonra:#x} '
                  f'BSP={bsp:#x} imza={imza} boş={bos}',flush=True)
            assert faz==3 and ap==1 and bos==256 and imza==190013
            assert once & 1 == 0 and once & 0x0000fffffffff000 == pa
            assert sonra & 1 == bsp & 1 == 1 and (sonra>>1)&63 == (bsp>>1)&63 == 7


if __name__ == '__main__':
    with calisma_dizini(prefix='arm-tlb-derle-') as td:
        imaj = deney_derle(Path(td),'arm_tlb_konuk.kem')
        for hiz,gic in [('tcg',2),('tcg',3)]+([('kvm',3)] if hizlandirici()=='kvm' else []):
            dene(imaj,hiz,gic)
