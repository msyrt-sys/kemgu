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

from arm_smp_kahin import makine
from bekle import bekle
from smp_kahin import bellek, sayac


def hucre_dokum(img, sim, cpular, n, beklenen):
    """hucre ile aynı koşum; sonuç yanlışsa süreç kayıtlarının TAMAMINI döker (G26 teşhisi)."""
    with calisma_dizini(prefix='arm-tara-k-') as td:
        w = Path(td)
        with makine(w, img, Path('build/kem_user.elf'), cpular, 'kvm', 3,
                    deney_parametresi=bytes([n])) as (q, p, seri):
            bekle('Asal programı', seri.read_bytes, lambda b: b'ARM ASAL SON' in b, sure=35, surec=p)
            q.call('stop')
            d = sayac(q, w, sim['kap_etkin'])
            kayit = list(struct.iter_unpack('<20Q', bellek(q, w, d+4224, 160*n)))
            sonuc = [r[5] for r in kayit]
            if sonuc == beklenen:
                return None
            return kayit


adet, cpular, n = (int(x) for x in sys.argv[1:4])
with calisma_dizini(prefix='arm-tara-') as td:
    img = deney_derle(Path(td), 'arm_paralel_konuk.kem', k.asal_kodu())
    sim = semboller(img.with_suffix('.elf'))
    sekiz = sekizde_birler()
    beklenen = [sum(sekiz[i*8//n:(i+1)*8//n]) for i in range(n)]
    hata = 0
    for t in range(adet):
        kayit = hucre_dokum(img, sim, cpular, n, beklenen)
        if kayit is not None:
            hata += 1
            print(f'HATA tur={t} beklenen={beklenen}', flush=True)
            for i, r in enumerate(kayit):
                print(f'  pid={i+1} sonuc={r[5]} fark={r[5]-beklenen[i]} maske={r[4]:#x} kayit={list(r)}', flush=True)
    print(f'BITTI {adet} tur, {hata} hata', flush=True)
    sys.exit(1 if hata else 0)
