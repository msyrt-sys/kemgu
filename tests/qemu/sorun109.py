"""Kurulumun beş hata iletisini gerçek seri uçta kılavuzla karşılaştır."""
from pathlib import Path
import re
import shutil

from dalga36_pty_qemu import SeriKosucu, qemu_pty, uefi_komutu
from dalga73_pxe import pxe


def iletiler():
    metin = Path('belgeler/KEMGU_Kurulum.md').read_text(encoding='utf-8')
    sorunlar = metin.split('## Sık karşılaşılan sorunlar\n', 1)[1]
    satirlar = re.findall(r'^\| ([^|]+) \| `([^`]+)` \|$', sorunlar, re.M)
    if [ad for ad, _ in satirlar] != ['Ağ yok', 'Ekran modu yok', 'USB klavye yok',
                                       'İmza uymuyor', 'Bellek yetmiyor']:
        raise ValueError(satirlar)
    return [s.encode() for _, s in satirlar]


def karsilastir(ad, v, beklenen):
    if v.count(b'KEMGU EFI GIRIS') != 1 or any(v.splitlines().count(s) != 1 for s in beklenen):
        raise AssertionError((ad, v[-1400:]))


def dene(w):
    mesaj = iletiler()
    for ad, beklenen in (('usb', mesaj[:3]), ('imza', mesaj[3:4]), ('bellek', mesaj[4:])):
        d = w/ad
        d.mkdir()
        if ad == 'usb':
            cmd = uefi_komutu(d, '512M') + [
                '-nic', 'none', '-device', 'qemu-xhci,id=x',
                '-drive', f'file={w}/kem_os_usb.img,format=raw,if=none,id=u,snapshot=on',
                '-device', 'usb-storage,bus=x.0,drive=u,bootindex=1']
            cmd[cmd.index('q35')] += ',i8042=off'
        else:
            agac = w/'pxe'
            if ad == 'imza':
                agac = shutil.copytree(agac, d/'tftp')
                yol = agac/'KEMGU.KGU'
                paket = bytearray(yol.read_bytes())
                # KEMUPD1 başlığında imzanın ilk baytı, dalga58_pxe ile aynı.
                paket[64] ^= 1
                yol.write_bytes(paket)
            cmd = pxe(d, agac)
            if ad == 'bellek':
                cmd[cmd.index('512M')] = '128M'
        with qemu_pty(d, cmd+['-no-reboot']) as (_, q, hedef), (d/'seri.jsonl').open('w', encoding='utf-8') as f:
            with SeriKosucu(hedef, f) as c:
                q.call('cont')
                if ad == 'usb':
                    v = c.bekle(sure=120)
                    assert b'\nseri-ok\n' in c.komut('echo seri-ok').replace(b'\r\n', b'\n')
                else:
                    v = c.bekle(beklenen[0]+b'\r\n', sure=150)
                    assert b'KABUK_HAZIR' not in v and b'KEMGU EFI DEVIR' not in v
                karsilastir(ad, v, beklenen)
                print('Kurulum', ad, *[s.decode() for s in beklenen], sep='\n', flush=True)
