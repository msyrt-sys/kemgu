"""Q35'in ürettiği büyük DSDT ile güç kesme ve ikinci açılışı ölç."""
import json
import os
from pathlib import Path
import re
import struct
import sys

from dalga12_kahin import Console, QmpKapandi, boot, wait_for
from surec_imaj import imajlar
from uefi_kabuk_kahin import keys


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    # QEMU her PCI köprüsüne gerçek hotplug AML'si ekler.
    aygitlar = ['-device', 'pcie-root-port,id=ust,chassis=200',
                '-device', 'pcie-pci-bridge,id=alt,bus=ust']
    for i in range(24):
        aygitlar.extend(['-device', f'pci-bridge,bus=alt,chassis_nr={i+1}'])
    yeniden_ac = os.environ.get('KEMGU_DSDT_BOZ') != 'reset-cikis'
    with boot(w, usb[0], nvme, sata, ram='512M', yeniden_ac=yeniden_ac,
              debug_cikis=False, ag_aygitlari=aygitlar) as (q, p, ser):
        c = Console(w, q, p, ser)
        ilk = ser.read_bytes()
        fadt = int(re.search(rb'^ACPI_TABLO FACP (\d+)', ilk, re.M)[1])
        f = c.mem(fadt, 148)
        adr = struct.unpack_from('<Q', f, 140)[0] or struct.unpack_from('<I', f, 40)[0]
        boy = struct.unpack_from('<I', c.mem(adr, 8), 4)[0]
        assert 65536 < boy <= 524288, boy
        dsdt = c.mem(adr, boy)
        assert dsdt[:4] == b'DSDT' and sum(dsdt) % 256 == 0 and b'_S5_' in dsdt
        rapor = re.search(rb'^ACPI_DSDT (\d+) (\d+) (-?\d+)$', ilk, re.M)
        adres, uzunluk, tip = map(int, rapor.groups())
        assert (adres, uzunluk) == (adr, boy) and tip in (0, 9, 10)
        for harf in 'yenidenbaslat':
            ad, _ = keys(harf)
            c.vurus(ad)
        q.call('send-key', {'keys':[{'type':'qcode', 'data':'ret'}], 'hold-time':12})
        wait_for(p, lambda: ser.read_bytes()[len(ilk):].count(b'KABUK_HAZIR\n') == 1, 45)
        olay = ser.read_bytes()[len(ilk):]
        assert b'GUC YENIDENBASLAT FADT' in olay and b'ACPI_DSDT ' in olay
        for harf in 'kapat':
            c.vurus(harf)
        try:
            c.tus_gonder('ret', True)
        except (BrokenPipeError, ConnectionResetError, QmpKapandi):
            pass
        assert p.wait(timeout=10) == 0
        assert 'Sistem kapatılıyor.'.encode() in ser.read_bytes()[len(ilk):]
        for line in q.reader:
            mesaj = json.loads(line)
            if 'event' in mesaj:
                q.olaylar.append(mesaj)
        guc = [(e['event'], e['data']['reason']) for e in q.olaylar
               if e['event'] in ('RESET', 'SHUTDOWN') and e.get('data', {}).get('guest')]
        assert guc == [('RESET', 'guest-reset'), ('SHUTDOWN', 'guest-shutdown')], guc
        print(f'DSDT_KAPI adr={adr} boy={boy} tip={tip} FADT RESET ve S5 SHUTDOWN', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
