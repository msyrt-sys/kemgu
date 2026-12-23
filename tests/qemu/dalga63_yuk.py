"""G6 ve T5 kapılarını iki meşgul işlemcide iki TCG konuğuyla ölç."""
import argparse
from pathlib import Path

from dalga58_yuk import KAPILAR, tam, tara

KIPLER = ('kutu', 'sekme', 'onbellek', 'indir', 'hatalar', 'ses')
G6 = {
    f'dalga63-{kip}': [(f'DALGA63 {kip} OK build/codegen$', 1)]
    for kip in ('pci', 'akis', 'kodek', 'wav', 'ahci', 'red', 'buyuk', 'durum')
}
G6['calistir_dalga27_arm_nvme'] = [
    ('ARM NVMe PCI BAR yüksek=True ve 1024 bayt OK$', 1),
    ('ARM NVMe PCI BAR yüksek=False ve 1024 bayt OK$', 1),
    ('ARM NVMe aygıtsız şekil OK$', 1),
]
G6['dalga55-cavs'] = [(f'DALGA55 cAVS OK build/codegen {kip}$', 1)
                     for kip in ('HDA uyum', 'DSP atlandı')]
T5 = {
    'dalga63-konak': [
        *((rf'CHATGPT_DOGRULA OK tests/drivers/uygulama/t5_{a}_test[.]kem$', 1)
          for a in ('kutu', 'onbellek', 'indir', 'ses')),
        ('codegen T5 [0-9]+ deneme sıfır tavan OK$', 1),
        ('T5 sekme ve önbellek OK 100456 67752$', 1),
    ],
    'dalga63-okuyucu': [(f'T5 QEMU build/codegen {kip} OK$', 1)
                         for kip in KIPLER],
}
KAPILAR.update(G6)
KAPILAR.update(T5)
HEDEFLER = [*G6, *T5, 'dalga59-css']


def denetle(yol):
    veri = yol.read_text(encoding='utf-8', errors='replace')
    eksik = [ad for ad in HEDEFLER if not tam(ad, veri)]
    if eksik:
        raise ValueError(f'Atlanan, eksik veya yinelenen kapı {eksik}')
    print('G6 ve T5 kayıtları tamam', len(HEDEFLER))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kapi', action='append', choices=HEDEFLER)
    p.add_argument('--denetle', type=Path)
    a = p.parse_args()
    if a.denetle:
        denetle(a.denetle)
    else:
        raise SystemExit(tara(a.kapi or HEDEFLER))
