"""G6 için gerçek Q35 aygıtlarını, BAR yapraklarını ve sürücüleri karşılaştır."""
from pathlib import Path
import sys

from calisma_dizini import calisma_dizini
from dalga12_kahin import Console, boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga54_model import tani_disk
from dalga12_fat import Fat
from acilis_kaydi import icerik
from pci16_kahin import dugumler, yaprak


def pci(w):
    usb, nvme, sata = tani_disk(w)
    # OVMF köprüdeki non-prefetchable pencereyi 32 bitle sınırlar.
    # Kök NVMe yüksek, köprüdeki ikinci NVMe düşük, virtio BAR4 yüksek.
    ek = ('-nic', 'none', '-audiodev', 'none,id=s', '-device', 'intel-hda,id=h',
          '-device', 'hda-duplex,audiodev=s', '-device', 'pcie-root-port,id=r,chassis=1',
          '-device', 'nvme,id=n,serial=ikincil,bus=r',
          '-device', 'pcie-root-port,id=r2,chassis=2',
          '-device', 'virtio-rng-pci,bus=r2,id=v,disable-legacy=on')
    with boot(w, usb[0], nvme, sata, qemu_ek=ek) as (q, p, ser):
        c = Console(w, q, p, ser)
        agac = list(dugumler(q.call('query-pci')[0]['devices']))
        yuksek = set()
        for a in agac:
            for r in a['regions']:
                adr = r['address']
                if adr >= 2**32:
                    assert r['mem_type_64']
                    for u in (adr, adr + r['size'] - 1):
                        g = yaprak(c, u)
                        assert g & 155 == 155 and g >> 21 == u >> 21, (a, r, g)
                    yuksek.add((a['class_info']['class'], r['prefetch'], bool(a['bus'])))
        print('QMP yüksek BAR', yuksek, flush=True)
        assert (0x108, False, False) in yuksek
        assert any(pref and kopru for _, pref, kopru in yuksek)
        ses, = [a for a in agac if a.get('qdev_id') == 'h']
        bar = ses['regions'][0]['address']
        def oku(ofs, boy):
            # Fiziksel yazmaçları QMP üzerinden konuktan bağımsız oku.
            s = q.call('human-monitor-command', {'command-line': f'xp /1{boy}x {bar+ofs:#x}'})
            return int(s.rsplit(':', 1)[1], 16)
        assert oku(8, 'w') & 1 and oku(14, 'h') & 1
        assert not (oku(76, 'b') | oku(92, 'b')) & 2
        assert 0 < oku(72, 'h') == oku(88, 'h') & 255
        c.shutdown()
    satirlar = icerik(Fat(usb[0].read()), 'efi/kemgu/donanim.txt').decode().splitlines()
    for a in agac:
        bdf = a['bus']*256 + a['slot']*8 + a['function']
        for r in a['regions']:
            adr = r['address']
            if adr <= 0:
                continue
            bas = f"PCI_BAR {bdf} {r['bar']} 0x{adr:016x} {r['size']} "
            son = ' G/Ç' if r['type'] == 'io' else (' yüksek' if adr >= 2**32 else '') + ' eşlendi UC'
            assert sum(s.startswith(bas) and s.endswith(son) for s in satirlar) == 1, (bas, son)
        if a.get('qdev_id') == 'h' or (not a['bus'] and a['class_info']['class'] == 0x108):
            assert f'PCI_BAG {bdf} bağlı' in satirlar, [s for s in satirlar if 'BAG' in s]
    assert any(s.startswith('HDA_CODEC ') for s in satirlar)


def akis(w):
    from ag_arac_kahin import komut
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    ek = ('-nic', 'none', '-audiodev', 'none,id=s', '-device', 'intel-hda,id=h',
          '-device', 'hda-duplex,audiodev=s')
    with boot(w, usb[0], nvme, sata, qemu_ek=ek) as (q, p, ser):
        c = Console(w, q, p, ser)
        for _ in range(2):
            cikti = komut(c, 'ses dene')
            assert cikti == b'HDA RUN zaman asimi SRST\n'*2 + b'HDA PCM OK\nKABUK_HAZIR\n', cikti
            c.expected += cikti
        c.shutdown()


def kodek(w):
    import re
    from ag_arac_kahin import komut
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    ek = ('-nic', 'none', '-audiodev', 'none,id=s', '-device', 'intel-hda,id=h',
          '-device', 'hda-duplex,audiodev=s')
    with boot(w, usb[0], nvme, sata, qemu_ek=ek) as (q, p, ser):
        c = Console(w, q, p, ser)
        s = komut(c, 'ses rapor')
        print(s.decode(), flush=True)
        kim = int(re.search(rb'HDA_CODEC 0 (\d+) ', s)[1])
        assert f'HDA_ADRES 0 yanıt {kim:08x}\n'.encode() in s
        assert 'HDA_ADRES 2 yanıt yok\n'.encode() in s and b'HDA_CIKIS 3 2\n' in s
        c.expected += s
        c.run('ses dene', b'HDA PCM OK\n')
        c.shutdown()


def hdmi(kod):
    # Kodek 2 bağlantı bildirir, QEMU'da ise yalnız adres 0 bağlıdır.
    a = 'kem_mmio_oku16(h.bar+14)&32767;'
    assert kod.count(a) == 2
    return kod.replace(a, '(kem_mmio_oku16(h.bar+14)&32767)|4;')


def deney(kod):
    # Yalnız ilk RUN onayını geciktir. Sonraki SRST okumaları gerçek aygıttan.
    a = 'eğer (kem_fiz_oku8(sd)&2)==0 { ver doğru; }'
    assert kod.count(a) == 1
    return kod.replace(a, 'eğer (kem_fiz_oku8(sd)&2)==0 ve tur>=1000 { ver doğru; }')


if __name__ == '__main__':
    with calisma_dizini(prefix='g6-') as tmp:
        w = Path(tmp)
        kip = sys.argv[2] if len(sys.argv) > 2 else 'pci'
        kaynak = CEKIRDEK
        if kip in ('akis', 'kodek'):
            kaynak = w / CEKIRDEK.name
            kaynak.write_text((deney if kip == 'akis' else hdmi)(CEKIRDEK.read_text(encoding='utf-8')), encoding='utf-8')
        cekirdek_derle(w, sys.argv[1], kaynak)
        {'pci': pci, 'akis': akis, 'kodek': kodek}[kip](w)
        print('DALGA63', kip, 'OK', sys.argv[1])
