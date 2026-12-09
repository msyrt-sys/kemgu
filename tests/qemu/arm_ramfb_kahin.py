"""ARM virt RAMFB'yi PL011 çıktısı ve bağımsız PSF pikselleriyle ölç."""
import argparse
from pathlib import Path
import subprocess

from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Qmp
from psf_kahin import font_yukle, glif_ciz, karsilastir, screendump
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat


def kos(w, imaj, aygit):
    w.mkdir()
    esp, veri, disk = (w / ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {})
    gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    soket = w/'qmp'
    seri = w/'seri'
    argv = komut(['-display', 'none', '-kernel', str(imaj), '-monitor', 'none',
                  '-qmp', f'unix:{soket},server=on,wait=off', '-nic', 'none',
                  '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0',
                  '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio',
                  *(['-device', 'ramfb'] if aygit else [])])
    with seri.open('wb') as f, qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(ISTEM)
        yazi = 'Ağaç ve İş'
        c.komut(f'echo {yazi}', (yazi+'\n').encode())
        with qmp_baglan(soket, p) as sock, sock.makefile('wb', buffering=0) as fw, sock.makefile('rb') as fr:
            q = Qmp(fw, fr)
            if aygit:
                ad = w/'ramfb.ppm'
                gen, yuk, pc = screendump(q.f, ad, q.response)
                assert (gen, yuk) == (640, 400), (gen, yuk)
                # İlk iki satır, konuğun yazdığı komut ve sonucudur.
                beklenen = [0] * (gen * 48)
                font = font_yukle()
                satirlar = (f'kemgu> echo {yazi}', yazi, 'kemgu> ')
                for satir, xs in enumerate(satirlar):
                    for sutun, harf in enumerate(xs):
                        glif_ciz(beklenen, gen, 48, font, sutun*8, satir*16, ord(harf), 0xFFFFFF, 0)
                assert karsilastir(pc[:gen*48*3], beklenen, gen) == (0, None)
                assert not any(pc[gen*48*3:])
            else:
                agac = q.call('human-monitor-command', {'command-line': 'info qtree'})
                assert 'dev: ramfb' not in agac
    print('ARM RAMFB OK' if aygit else 'ARM RAMFB YOK: PL011 OK', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sadece', choices=('kemgu', 'codegen'))
    a = p.parse_args()
    derleyiciler = (a.sadece,) if a.sadece else ('kemgu', 'codegen')
    with calisma_dizini(prefix='arm-ramfb-') as dizin:
        w = Path(dizin)
        for d in derleyiciler:
            imaj = derle(w/d, Path('build')/d, Path('build/kem_os_comb.kem'))
            kos(w/f'{d}-var', imaj, True)
            kos(w/f'{d}-yok', imaj, False)
