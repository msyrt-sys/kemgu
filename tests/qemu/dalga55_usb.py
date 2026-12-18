"""Bağlı kök portlarını ve USBLEGSUP varlığını QMP'den bağımsız ölç."""
from pathlib import Path
import sys

from ag_iki_konuk import hazir
from dalga12_kahin import boot, Console
from dalga54_model import G6, tani_disk, denetle


def olc(q):
    aygit, = (a for bus in q.call('query-pci') for a in bus['devices'] if a.get('qdev_id') == 'x')
    bar, = (b for b in aygit['regions'] if b['bar'] == 0)
    assert bar['address'] > 0

    def oku(ofs):
        assert 0 <= ofs <= bar['size'] - 4 and not ofs % 4
        s = q.call('human-monitor-command', {'command-line': f"xp /1wx {bar['address']+ofs:#x}"})
        return int(s.rsplit(':', 1)[1].strip(), 16)

    cap, adet = oku(0) & 255, oku(4) >> 24
    assert cap >= 32 and 0 < adet <= 255
    ofs = (oku(16) >> 16) * 4
    yetenek = []
    while ofs:
        v = oku(ofs)
        yetenek.append(v & 255)
        assert len(yetenek) <= 64
        ileri = (v >> 8) & 255
        ofs = ofs + ileri * 4 if ileri else 0
    portlar = [oku(cap + 1024 + i * 16) for i in range(adet)]
    bagli = [p for p in portlar if p & 1]
    assert len(bagli) >= 2 and all(p & 512 for p in bagli), (adet, bagli)
    assert 1 not in yetenek, 'QEMU USBLEGSUP sunuyor, devir deneyini genişletin'
    return adet, len(bagli), sum(bool(p & 512) for p in portlar)


if __name__ == '__main__':
    for tur in ('qemu-xhci', 'nec-usb-xhci'):
        w = hazir(Path(sys.argv[1]).resolve(), tur)
        usb, nvme, sata = tani_disk(w)
        ek = ('-nic', 'none', '-smbios', f'type=1,manufacturer=HP,product={G6} PC')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=ek, usb_denetleyici=tur) as (q, p, ser):
            c = Console(w, q, p, ser)
            durum = olc(q)
            c.shutdown()
        satirlar = denetle(usb, G6, ['HDA', 'I219-LM'])
        assert any('0c0330' in s.lower() and 'xhci' in s.lower() for s in satirlar)
        print('DALGA55 USB', sys.argv[2], tur, 'kök/bağlı/PP', *durum, 'USBLEGSUP yok', flush=True)
