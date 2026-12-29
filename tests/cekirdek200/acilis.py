"""Seri işaretlere kadar geçen süre. Diskler, ELF ve komut yankısı dışarıda."""
import argparse
import os
from pathlib import Path
import select
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic_ns

from arm_ramfb_kahin import DATA, ESP, dosyali_fat, gpt
from dalga12_kahin import boot, Console
from olc200 import derle, eklenti, oku_say
from qemu_arm import komut, qemu_ac
from seri_akis import SeriAkis
from surec_imaj import imajlar

HAZIR = b'ISTEMCI200'
ARM = [b'[1] BOOT OK', b'ACILIS_ASAMA VIRTIO-BLOK', b'ACILIS_ASAMA GIC/ZAMANLAYICI',
       b'ACILIS_ASAMA VFS', b'ACILIS_ASAMA KABUK', b'kemgu> ']
PC = [b'KEMGU-OS kabuk v0\n', b'DISK USB\n', b'KABUK_HAZIR\n']


def al(p, isaretler):
    # Bir okumada biten iki işarete aynı üst sınırı yaz.
    veri = b''
    damga = []
    son = monotonic_ns()+15_000_000_000
    for isaret in isaretler:
        while isaret not in veri:
            kalan = (son-monotonic_ns())/1e9
            assert kalan > 0 and select.select([p.stdout], [], [], kalan)[0], (isaret, veri[-300:])
            b = os.read(p.stdout.fileno(), 4096)
            saat = monotonic_ns()
            assert b and len(veri) < 1024**2, veri[-300:]
            veri += b.replace(b'\r', b'')
        damga.append(saat)
        veri = veri.split(isaret, 1)[1]
    return damga


def yaz(p, b):
    p.stdin.write(b)
    p.stdin.flush()


def arm(w, elf):
    w.mkdir()
    esp, veri, disk = (w/ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {'bin': elf})
    gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    argv = komut(['-display', 'none', '-m', '256M', '-kernel', 'build/kem_os.img', '-monitor', 'none',
                  '-nic', 'none', '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0',
                  '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio', '-no-reboot'], hiz='kvm')
    bas = monotonic_ns()
    with qemu_ac(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        saat = al(p, ARM)
        yaz(p, b'baslat ilk')
        al(p, [b'baslat ilk'])
        ilk = monotonic_ns()
        yaz(p, b'\n')
        hazir, _ = al(p, [HAZIR, b'kemgu> '])
        yaz(p, b'sonuc\n')
        al(p, [b'sonuc\n0\nkemgu> '])
        return [*(t-bas for t in saat), hazir-ilk]


def pc(w, elf):
    w.mkdir()
    for ad in ('k.elf', 'esp'):
        (w/ad).symlink_to((Path('build/onbellek197_pc')/ad).resolve())
    usb, nvme, sata = imajlar(w, elf)
    bas = []
    with boot(w, usb[0], nvme, sata, smp=1, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'user,model=e1000,restrict=on,ipv6=off'),
              qemu_ek=eklenti(w), baslatma=lambda: bas.append(monotonic_ns())) as (q, p, seri), seri.open('rb') as f:
        uart = SeriAkis(p, f)
        zaman, sayi = [], []
        for s in PC:
            uart.bekle(s, 40)
            zaman.append(monotonic_ns()-bas[0])
            sayi.append(oku_say(w)[0])
        c = Console(w, q, p, seri)
        kom = b'calistir /diskler/usb0p2/bin/ilk.elf'
        for i, b in enumerate(kom, 1):
            uart.gonder(bytes([b]))
            uart.bekle(b'> '+kom[:i])
        once = oku_say(w)[0]
        ilk = monotonic_ns()
        uart.gonder(b'\r')
        uart.bekle(HAZIR)
        zaman.append(monotonic_ns()-ilk)
        sayi.append(oku_say(w)[0]-once)
        assert b'cikis=0]' in uart.bekle(b'KABUK_HAZIR\n')
        c.expected = c.output()
        c.shutdown()
        print('PC komut', sayi)
        return zaman+sayi


def linux(w):
    # Hazır kabuk, aynı on bayt ve başarılı çıkış. Konak işletim sistemi zaten açık.
    with subprocess.Popen(['/bin/sh'], cwd=w, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        yaz(p, b'echo BASLA\n')
        al(p, [b'BASLA\n'])
        yaz(p, b'./ilk')
        bas = monotonic_ns()
        yaz(p, b'\n')
        hazir, = al(p, [HAZIR])
        yaz(p, b'exit\n')
        assert p.wait(timeout=5) == 0
        return [hazir-bas]


def kok(w):
    # newc başlıkları yalnız initramfs'te. Konakta aygıt düğümü oluşturulmaz.
    imaj = bytearray()

    def ekle(ad, kip, veri=b'', aygit=(0, 0)):
        yol = ad.encode()+b'\0'
        alanlar = (len(imaj)+1, kip, 0, 0, 1, 0, len(veri), 0, 0, *aygit, len(yol), 0)
        imaj.extend(b'070701'+b''.join(b'%08x' % x for x in alanlar)+yol)
        imaj.extend(bytes(-len(imaj) % 4))
        imaj.extend(veri)
        imaj.extend(bytes(-len(imaj) % 4))

    ekle('dev', 0o40755)
    ekle('dev/console', 0o20600, aygit=(5, 1))
    ekle('bin', 0o40755)
    ekle('bin/sh', 0o100755, Path('/usr/bin/busybox').read_bytes())
    ekle('init', 0o100755, b'#!/bin/sh\nexport PS1="ilk200> "\nexec /bin/sh -i\n')
    ekle('ilk', 0o100755, (w/'ilk').read_bytes())
    ekle('TRAILER!!!', 0)
    imaj.extend(bytes(-len(imaj) % 512))
    (w/'kok.cpio').write_bytes(imaj)


def linux_kvm(w, imaj):
    argv = komut(['-m', '256M', '-display', 'none', '-kernel', str(imaj),
                  '-initrd', str(w/'kok.cpio'), '-append', 'console=ttyAMA0 quiet rdinit=/init',
                  '-monitor', 'none', '-nic', 'none', '-serial', 'stdio', '-no-reboot'], hiz='kvm')
    bas = monotonic_ns()
    with qemu_ac(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        istem, = al(p, [b'ilk200> '])
        yaz(p, b'/ilk')
        al(p, [b'/ilk'])
        ilk = monotonic_ns()
        yaz(p, b'\n')
        hazir, _ = al(p, [HAZIR, b'ilk200> '])
        yaz(p, b'echo cikis=$?\n')
        al(p, [b'cikis=0\nilk200> '])
        return [istem-bas, hazir-ilk]


def olc(w, imaj):
    src = w/'ilk.kem'
    src.write_text('işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 { sis_metin("ISTEMCI200"); ver 0; }\n',
                   encoding='utf-8', newline='')
    subprocess.run(['cc', '-std=c11', '-O2', '-static', '-s', '-x', 'c', '-', '-o', w/'ilk'],
                   input=b'#include <unistd.h>\nint main(void){return write(1,"ISTEMCI200",10)!=10;}\n', check=True)
    deneyler = [('linux', linux), ('arm', arm), ('pc', pc)]
    if imaj:
        assert imaj.resolve().is_relative_to(Path('build').resolve()) and imaj.is_file()
        kok(w)
        deneyler.append(('linux_kvm', linux_kvm))
    for ad, deney in deneyler:
        if ad in ('arm', 'pc'):
            derle('build/codegen', src, w/'ilk.elf', arm=ad == 'arm')
            elf = {'ilk.elf': (w/'ilk.elf').read_bytes()}
        grup = []
        for i in range(3):
            if ad == 'linux':
                satir = linux(w)
            elif ad == 'linux_kvm':
                satir = linux_kvm(w, imaj)
            else:
                satir = deney(w/(ad+str(i)), elf)
            print(ad, satir, flush=True)
            grup.append(satir)
        # Komut yankısını çıkardığımız toplamı her açılış için ayrı hesapla.
        if ad != 'linux':
            n = {'arm': len(ARM), 'pc': len(PC), 'linux_kvm': 1}[ad]
            for tur in grup:
                tur.append(tur[n-1]+tur[n])
                if ad == 'pc':
                    tur.append(tur[2*n]+tur[2*n+1])
        print('ortanca', ad, [median(x) for x in zip(*grup, strict=True)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='ilk200-') as td:
        p = argparse.ArgumentParser()
        p.add_argument('--linux-imaj', type=Path, help='build altında yerel ARM64 Image ve statik BusyBox ile')
        olc(Path(td).resolve(), p.parse_args().linux_imaj)
