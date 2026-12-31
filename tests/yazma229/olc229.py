"""Dalga 209 yükünü TCG'de çalıştır, QMP ve işlev sayaçlarını aynı aralıkta oku."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

from olcum import BOY, DATA, ESP, boot, Console, denetle, disk, gpt, hazirla, kabuk_ac, KEMGU, say, SeriAkis
from surec_imaj import usb_hazirla
from yas115 import Sayac

# Python: 4 * 64 * 4096 == 2**20
IS = dict(ekle=16, rastgele=32, tasi=1, akis=4)


YOKLAMA = {'vblk_flush', 'vblk_zincir', 'bm_gc_olay_bekle'}


def sayilan(fark):
    return Counter({k: v for k, v in fark.items() if k.split('/')[-1] not in YOKLAMA})


def pencere(q, aygit, sayac, ad, komut):
    ilk = say(q, aygit)
    bas = sayac.oku()
    komut()
    fark = sayac.fark(bas)
    io = say(q, aygit) - ilk
    toplam = sum(sayilan(fark).values())
    bekle = sum(fark.values()) - toplam
    print(aygit, ad, toplam, dict(io), sayilan(fark).most_common(10), flush=True)
    return dict(komut=toplam, yoklama=bekle, io=dict(io), islev=fark)


def arm(w, imaj):
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    v = disk(w, hazirla(w, True))
    iz = Sayac(w, imaj.with_suffix('.elf'), w/'y.elf')
    with kabuk_ac(w/'q', imaj, disk=v.disk, ek=('-no-reboot', *iz.ek)) as (c, q, _):
        assert not q.call('query-kvm')['enabled']
        sonuc = {}
        for ad, n in IS.items():
            sonuc[ad] = pencere(q, 'd0', iz, ad, lambda: c.komut(f'baslat y {ad} /ev {n}', sure=120))
            assert c.komut('sonuc') == b'0\n', ad
    denetle(v, dict(IS, dizin=0))
    return sonuc


def pc(w, imaj):
    shutil.copytree(imaj/'esp', w/'esp')
    shutil.copy(imaj/'k.elf', w)
    elf = hazirla(w, False)
    disk(w, elf)
    usb_hazirla(w, elf)
    usb, veri = gpt(w/'u.img', [(w/'surec-boot.img', 2048, ESP), (w/'v', 0, DATA)],
                    bolum_boylari={DATA: BOY})
    nvme, = gpt(w/'n.img', [(w/'v', 0, KEMGU)], kemgu_sektor=BOY)
    sata, = gpt(w/'s.img', [(w/'v', 0, KEMGU)], kemgu_sektor=BOY)
    iz = Sayac(w, w/'k.elf', w/'y.elf')
    sonuc = {}
    with boot(w, usb, nvme, sata, smp=1, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'none'), qemu_ek=iz.ek) as (q, p, seri), seri.open('rb') as f:
        c = Console(w, q, p, seri)
        f.seek(0, 2)
        uart = SeriAkis(p, f)

        def gonder(cmd):
            for i, b in enumerate(cmd.encode(), 1):
                uart.gonder(bytes([b]))
                uart.bekle(b'> '+cmd[:i].encode(), 5)

        def calistir():
            uart.gonder(b'\r')
            b = uart.bekle(b'KABUK_HAZIR\n', 180)
            assert re.fullmatch(rb'\n\[y.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n', b), (bolum, ad, b)

        for aygit, bolum in [('sata', 'sata0p1'), ('nvme', 'nvme0p1'), ('usb', 'usb0p2')]:
            gonder('bagla --yazilabilir '+bolum)
            uart.gonder(b'\r')
            b = uart.bekle(b'KABUK_HAZIR\n', 30)
            assert b == b'\nKABUK_HAZIR\n', b
            sonuc[aygit] = {}
            for ad, n in IS.items():
                gonder(f'calistir /diskler/usb0p2/bin/y.elf {ad} /diskler/{bolum} {n}')
                sonuc[aygit][ad] = pencere(q, 'd'+aygit, iz, ad, calistir)
        c.expected = c.output()
        c.shutdown()
    for v in (sata, nvme, veri):
        denetle(v, dict(IS, dizin=0))
    return sonuc


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='o229-') as td:
        sonuc = {'arm': arm, 'pc': pc}[sys.argv[1]](Path(td).resolve(), Path(sys.argv[2]))
        Path(sys.argv[3]).write_text(json.dumps(sonuc, indent=2), encoding='utf-8')
