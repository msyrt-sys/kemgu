"""Yayınlı geçersizlemeden sonra, iki ayrılmış sayfanın teslimini QMP ile ölçer."""
from pathlib import Path
import struct

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from qemu_arm import hizlandirici
from smp_kahin import bellek, sayac, semboller


def olc(dizin, yerel):
    kip = f'sabit KAT_YEREL: tam64 = {int(yerel)};'
    imaj = deney_derle(dizin, 'arm_tlb_yayin_konuk.kem', kip)
    sim = semboller(imaj.with_suffix('.elf'))
    with makine(dizin, imaj, Path('build/kem_user.elf'), 2, 'kvm', 3) as (q, p, seri):
        bekle('ARM yayınlı çeviri ölçümü', seri.read_bytes,
              lambda b: b'ARM TLB ORNEK SON' in b, sure=20, surec=p)
        q.call('stop')
        alan = sayac(q, dizin, sim['kat_ornek_alan'])
        assert sayac(q, dizin, alan) == sayac(q, dizin, alan+8) == 1000
        a, b = struct.unpack('<QQ', bellek(q, dizin, alan+16, 16))
        assert sayac(q, dizin, alan+32) == 200402
        assert a != b and a % 4096 == b % 4096 == 0 and len(q.call('query-cpus-fast')) == 2
        okuma = struct.unpack('<1000Q', bellek(q, dizin, alan+64, 8000))
        if yerel:
            assert all(v & 1 == 0 for v in okuma), 'Çeviri hatası'
            cerceve = [v & 0x0000fffffffff000 for v in okuma]
            assert set(cerceve) <= {a,b}
            eski = sum(v != (a,b)[i%2] for i,v in enumerate(cerceve))
            print(f'KVM yerel TLBI, 1000 PAR_EL1 çevirisi, eski={eski}, güncel={1000-eski}')
            return
        farkli = sum(v != 200401+i%2 for i, v in enumerate(okuma))
        print(f'KVM iki vCPU, A={a:#x}, B={b:#x}, {len(okuma)} teslim, '
              f'eski okuma={farkli}, A/B={okuma.count(200401)}/{okuma.count(200402)}')
        assert farkli == 0


if __name__ == '__main__':
    if hizlandirici() == 'kvm':
        for yerel in (False, True):
            with calisma_dizini(prefix='tlb-yayin-') as td:
                olc(Path(td), yerel)
    else:
        print('ATLANDI (KVM yok): arm_tlb_yayin, TCG fiziksel çekirdek TLB davranışını ölçmez')
