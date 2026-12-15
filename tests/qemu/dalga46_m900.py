"""OVMF üzerinden taşınan SMBIOS kimliğini ve PCI raporunu doğrula."""

import re
from pathlib import Path
import sys

from ag_iki_konuk import hazir
from dalga12_kahin import Console, boot, wait_for
from surec_imaj import imajlar


def dene(kok, uretici, eslesmeli):
    w = hazir(kok, 'lenovo' if eslesmeli else 'diger')
    usb, nvme, sata = imajlar(w, {})
    aygitlar = ('-nic', 'none', '-smbios', f'type=1,manufacturer={uretici},product=10FL0001US')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=aygitlar) as (q, p, ser):
        c = Console(w, q, p, ser)
        c.input('donanim rapor')
        wait_for(p, lambda: c.output().count(b'KABUK_HAZIR\n') >= 2, seconds=20)
        rapor = c.output()
        assert b'SMBIOS model 10FL0001US\n' in rapor, rapor
        imza = b'MAKINE Lenovo ThinkCentre M900 Tiny (10FL)\n'
        assert (imza in rapor) == eslesmeli, rapor
        assert b'Sunrise Point xHCI' not in rapor, rapor
        pci = re.findall(rb'^PCI_AYGIT 0000:([0-9a-f]+):([0-9a-f]+)\.([0-9a-f]) ', rapor, re.M)
        durumlar = re.findall(rb'^PCI_BAG (\d+) (.+)$', rapor, re.M)
        assert pci and {int(n) for n, _ in durumlar} == {
            int(b, 16) * 256 + int(d, 16) * 8 + int(f, 16) for b, d, f in pci
        }, rapor
        assert any(d == 'bağlı'.encode() for _, d in durumlar)
        assert any(d == 'sürücü yok'.encode() for _, d in durumlar)
        q.call('quit')
        assert p.wait(timeout=5) == 0
    print(f'DALGA46 M900 SMBIOS {uretici}: PCI raporu ve bağlanma durumları eşleşti', flush=True)


if __name__ == '__main__':
    kok = Path(sys.argv[1]).resolve()
    dene(kok, 'LENOVO', True)
    dene(kok, 'QEMU', False)
