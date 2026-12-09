"""x86 QEMU makine türlerini ve CPUID modellerini gerçek UEFI kabuğunda sınar."""

from itertools import product
import os
from pathlib import Path
import sys

from dalga12_kahin import boot
from donanim_kahin import pci_kumesi
from surec_imaj import imajlar
from surec_kahin import SurecConsole


MAKINELER = {'pc': (0x8086, 0x1237), 'q35': (0x8086, 0x29C0)}
MODELLER = ('qemu64', 'Nehalem', 'max')


def hucre(w, makine, model):
    usb, nvme, sata = imajlar(w, {})
    secim = 'qemu64' if os.environ.get('KEMGU_MATRIS_BOZ') == 'cpu' else model
    with boot(w, usb[0], nvme, sata, makine_turu=makine, cpu_modeli=secim,
              ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        assert pci_kumesi(q)['00:00.0'][:2] == MAKINELER[makine]
        cpular = q.call('query-cpus-fast')
        assert len(cpular) == 1 and cpular[0]['target'] == 'x86_64', cpular
        cpu = cpular[0]['qom-path']
        ozellik = lambda ad: q.call('qom-get', {'path': cpu, 'property': ad})
        secilen = q.call('query-cpu-model-expansion', {
            'type': 'full', 'model': {'name': model},
        })['model']['props']
        assert ozellik('model-id') == secilen['model-id'], (model, ozellik('model-id'))
        assert ozellik('vendor') == secilen['vendor']
        rapor = []
        c.run('donanim', rapor.append)
        satir = f"CPU {ozellik('vendor')} {ozellik('model-id')}".strip().encode()
        assert rapor[0].splitlines()[0].strip() == satir, rapor[0][:160]
        c.shutdown()
    print('PC CPU OK', makine, model, satir.decode(), flush=True)


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    for makine, model in product(MAKINELER, MODELLER):
        hucre(w, makine, model)
