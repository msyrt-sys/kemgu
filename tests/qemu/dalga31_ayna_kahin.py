"""İki bağımsız VirtIO PCI diskinde ayna ve gerçek PCIe çıkarma/takma."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar

SEKTOR = 512
SAYI = 128


def sektor(z, no):
    return z[no * SEKTOR:(no + 1) * SEKTOR]


def kos(w):
    u, n, s = imajlar(w, {})
    a, b = (w / f'uye{i}.img' for i in range(2))
    kaynak = bytes(range(256)) * (SAYI * 2)
    a.write_bytes(kaynak)
    b.write_bytes(bytes(len(kaynak)))
    aygit = ['-nic', 'none', '-global', 'ICH9-LPC.acpi-pci-hotplug-with-bridge-support=off']
    for i, disk in enumerate((a, b)):
        aygit += ['-device', f'pcie-root-port,addr=0x{20 + i:x},id=ayna{i},chassis={20 + i},slot={20 + i}',
                  '-blockdev', f'driver=file,filename={disk},node-name=aynaf{i}',
                  '-blockdev', f'driver=raw,file=aynaf{i},node-name=aynab{i}',
                  '-device', f'virtio-blk-pci,disable-modern=on,disable-legacy=off,vectors=0,bus=ayna{i},id=uye{i},drive=aynab{i}']
    with boot(w, u[0], n, s, ag_aygitlari=aygit) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('ayna durum', b'HATA ayna kurulu degil\n')
        c.run('ayna kur')
        assert a.read_bytes() == b.read_bytes() == kaynak
        c.run('ayna durum', b'AYNA ETKIN 3\n')
        c.run('ayna oku 128', b'HATA ayna sektor siniri\n')
        c.run('ayna yaz 7 iki')
        bek = b'iki'.ljust(SEKTOR, b'\0')
        assert sektor(a.read_bytes(), 7) == sektor(b.read_bytes(), 7) == bek
        c.run('ayna oku 7', b'iki\n')
        q.call('device_del', {'id': 'uye0'})
        c.run('ayna ayir 0')
        def cikarildi():
            q.call('query-status')
            return any(o.get('event') == 'DEVICE_DELETED' and o.get('data', {}).get('device') == 'uye0'
                       for o in q.olaylar)
        wait_for(p, cikarildi)
        c.run('ayna durum', b'AYNA ETKIN 2\n')
        c.run('ayna ayir 1', b'HATA aynanin son uyesi\n')
        c.run('ayna oku 7', b'iki\n')
        c.run('ayna yaz 7 tek')
        assert sektor(a.read_bytes(), 7) == bek
        assert sektor(b.read_bytes(), 7) == b'tek'.ljust(SEKTOR, b'\0')
        c.run('ayna esitle 0', b'HATA ayna disk ayrildi\n')
        q.call('device_add', dict(driver='virtio-blk-pci', id='uye0', bus='ayna0',
                                  drive='aynab0', vectors=0, **{'disable-modern': True, 'disable-legacy': 'off'}))
        c.run('ayna esitle 0')
        c.run('ayna durum', b'AYNA ETKIN 3\n')
        c.run('ayna oku 7', b'tek\n')
    bek = kaynak[:7 * SEKTOR] + b'tek'.ljust(SEKTOR, b'\0') + kaynak[8 * SEKTOR:]
    assert a.read_bytes() == b.read_bytes() == bek
    print('PCIe aygıt çıkarma, düşmüş ayna ve bayt eşitliğinde yeniden eşitleme doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
