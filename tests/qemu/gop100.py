"""OVMF'nin GOP alanını QMP üzerinden oku. Aynı ilk kareyi seri kayıtta ara."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from bekle import bekle
from dalga12_kahin import boot
from kapi.ekran100 import KIPLER, denetle, ilk, model
from masa100 import hazirla, katman
from masa_ozet import ozetler
from psf_kahin import screendump
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def dolgulu(w):
    nesne = w/'gop.obj'
    subprocess.run(['clang', '--target=x86_64-unknown-windows', '-ffreestanding',
                    '-fno-stack-protector', '-fno-builtin', '-mno-red-zone', '-Wall',
                    '-Wextra', '-Werror', '-O2', '-c', 'tests/qemu/gop100.c', '-o', nesne],
                   check=True)
    subprocess.run(['lld-link', '-subsystem:efi_application', '-entry:efi_main',
                    '-nodefaultlib', '-out:'+str(w/'esp/EFI/BOOT/BOOTX64.EFI'), nesne], check=True)


def kos(w, boy, dolgu=False):
    if dolgu:
        dolgulu(w)
    usb, nvme, sata = imajlar(w, {}, masaustu=(w/'masaustu.elf').read_bytes())
    kip = (1920, 1080) if dolgu else boy
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=kip,
              ag_aygitlari=('-nic', 'none'), seri_stdio=True) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        v = bekle('İlk dört GOP özeti', ser.read_bytes,
                  lambda x: x.count(b'EKRAN OZET') >= 4 and x.endswith(b'\n'), sure=45, surec=p)
        g, y = denetle(v)
        assert boy == (g, y)
        bilgi = dict((int(i), int(n)) for i, n in re.findall(rb'^BILGI (\d+) (\d+)$', v, re.M))
        fb, boyut, gen, yuk, adim, bicim = (bilgi[i] for i in range(3, 9))
        assert (gen, yuk, bicim) == (g, y, 1)
        assert adim == kip[0]*4 and boyut >= adim*y and (adim > g*4) == dolgu
        q.call('stop')
        try:
            ham = c.mem(fb, adim*y)
            ekran = Image.frombytes('RGB', boy, ham, 'raw', 'BGRX', adim)
            gw, gh, gorunen = screendump(q.f, w/'gop.ppm', q.response)
        finally:
            q.call('cont')
        hesap = ozetler(ekran.tobytes(), g, y, ilk(g))
        gelen = [s for s in v.splitlines() if s.startswith(b'EKRAN OZET')]
        assert hesap == gelen, (hesap, gelen)
        if boy == (1366, 768) and not dolgu and (gw, gh) == (1360, 768):
            # std VGA donanım taramasında genişlik sekizin katına kırpılıyor.
            # Bu kipte yalnız GOP belleği 1366. Görünür 1366'yı dolgulu koşu sınar.
            assert Image.frombytes('RGB', (gw, gh), ham, 'raw', 'BGRX').tobytes() == gorunen
            print('QEMU std VGA 1360×768, OVMF GOP 1366×768', flush=True)
        else:
            assert (gw, gh) == kip
            kesit = Image.frombytes('RGB', kip, gorunen).crop((0, 0, g, y))
            assert ozetler(kesit.tobytes(), g, y, ilk(g)) == hesap
        if boy == (1920, 1080):
            # %200'de seri koordinat mantıksal. Fiziksel başlık ve araçları da karşılaştır.
            bolge = (192, 0, 512, 112)
            hedef = Image.frombytes('RGB', boy, model(g, y)).crop(bolge)
            assert ekran.crop(bolge) == kesit.crop(bolge) == hedef
        print('GOP OK', boy, adim, len(hesap), flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='g100-') as tmp:
        kok = Path(tmp).resolve()
        hazirla(kok, sys.argv[1])
        for g, y in KIPLER:
            kos(katman(kok, str(g)), (g, y))
        kos(katman(kok, 'dolgu'), (1366, 768), True)
