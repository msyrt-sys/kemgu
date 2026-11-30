"""[D-849] G26 yeniden üretme aracı: ARM EL0 elek hücresini (vCPU=C, N süreç, KVM) art arda koşturur.

Kullanım: python3 tests/qemu/arm_paralel_tara.py ADET C N   (önce `make calistir_arm_smp_paralel` ile
build/kem_os_comb.kem kurulmuş olmalı). Yük altında koşturmak için ayrıca CPU'yu meşgul edin.
Ölçüm (D-849): C=8 N=4, sessiz makinede 0/300; 20 meşgul döngüyle 4/300 hata — hatalı parçalar hep
BÜYÜK (elek işaretleri kayboluyor). Hata satırı çekirdek maskelerini de basar.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import arm_paralel_kahin as k
from arm_deney_derle import deney_derle
from calisma_dizini import calisma_dizini
from smp_kahin import semboller
from smp_paralel_kahin import sekizde_birler

adet, cpular, n = (int(x) for x in sys.argv[1:4])
with calisma_dizini(prefix='arm-tara-') as td:
    img = deney_derle(Path(td), 'arm_paralel_konuk.kem', k.asal_kodu())
    sim = semboller(img.with_suffix('.elf'))
    sekiz = sekizde_birler()
    beklenen = [sum(sekiz[i*8//n:(i+1)*8//n]) for i in range(n)]
    hata = 0
    for t in range(adet):
        try:
            k.hucre(img, sim, 'kvm', cpular, n, sekiz)
        except AssertionError as e:
            hata += 1
            print(f'HATA tur={t} sonuc={e} beklenen={beklenen}', flush=True)
    print(f'BITTI {adet} tur, {hata} hata', flush=True)
    sys.exit(1 if hata else 0)
