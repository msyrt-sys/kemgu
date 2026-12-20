"""Geçici FAT diskleri ve seri soketle gerçek kabuk komutlarını sınar."""
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys

KOK = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(KOK / yol) for yol in ('tests/drivers/uart', 'tests/qemu', 'tools')]
from dalga36_seri_qemu import bekle, qmp_baglan, HAZIR
from dalga36_pty_qemu import uefi_komutu, usb_hazirla
from calisma_dizini import calisma_dizini
from dalga43_surec import CEKIRDEK, cekirdek_derle
from ag_arm_derle import derle
from dalga12_fat import Fat
from defter import dogrula
from arm_blok_kahin import disk_yap


@contextmanager
def kabuk(w, ad, komut, istem, fdler=()):
    soket = w / (ad + '.sock')
    with (w / (ad + '.log')).open('wb') as log, (w / (ad + '.err')).open('wb') as hata:
        p = subprocess.Popen([*komut, '-no-reboot', '-serial', f'unix:{soket},server=on,wait=on'],
                             stdout=hata, stderr=hata, pass_fds=fdler)
        try:
            with qmp_baglan(soket, p) as bag:
                bekle(bag, log, istem, 90)

                def calistir(s, beklenen, sure=30, hazir=None, *, dur=False):
                    bag.sendall(s.encode() + (b'\r' if istem == HAZIR else b'\n'))
                    if hazir is not None:
                        bekle(bag, log, b'GIZLI dinliyor ', 12)
                        hazir.set()
                    cikti = bekle(bag, log, beklenen.encode() if dur else istem, sure)
                    assert beklenen.encode() in cikti, (s, cikti[-300:])
                    print(ad, s[:40], beklenen, flush=True)
                    return cikti
                yield calistir
        finally:
            p.terminate()
            p.wait(timeout=10)


def x86(w, disk, cpu):
    return ['qemu-system-x86_64', *uefi_komutu(w), '-cpu', cpu, '-device', 'qemu-xhci,id=x',
            '-drive', f'file={disk},if=none,id=boot,format=raw',
            '-device', 'usb-storage,bus=x.0,drive=boot,bootindex=1']


def arm(imaj, disk, cpu):
    return ['qemu-system-aarch64', '-accel', 'tcg', '-M', 'virt,gic-version=2', '-cpu', cpu,
            '-display', 'none', '-kernel', imaj, '-global', 'virtio-mmio.force-legacy=false',
            '-drive', f'file={disk},format=raw,if=none,id=d0', '-device', 'virtio-blk-device,drive=d0']


def rastgele(w, imaj):
    yok = 'GIZLI kaynak yok, anahtar uretilmedi'
    for i, (cpu, sonuc) in enumerate([('max,+rdseed', 'GIZLI RDSEED'), ('max,-rdseed,+rdrand', 'GIZLI RDRAND'), ('max,-rdrand,-rdseed', yok)]):
        esp, disk = usb_hazirla(w, {})
        with kabuk(w, f'x{i}', x86(w, esp.disk, cpu) + ['-nic', 'none'], HAZIR) as calistir:
            calistir('gizli rastgele rapor', sonuc)
            if i == 0:
                calistir('gizli dinle 6600', 'gizli sec otp/psk a/b')
                calistir('gizli defter uret 0', 'defter boyu')
                calistir('bagla --yazilabilir usb0p2', 'KABUK_HAZIR')
                calistir('gizli defter uret 1', 'KGDEFTER1 /diskler/usb0p2', 120)
                calistir('gizli defter uret 1', 'GIZLI dizin zaten var')
                calistir('gizli sec otp a', 'GIZLI secildi otp a')
                calistir('gizli dinle 65536', 'GIZLI port')
                calistir('gizli dinle -1', 'GIZLI port')
                calistir('gizli gonder 0.0.0.0 6600 yok', 'GIZLI adres')
                calistir('gizli durum', 'GIZLI kalan AB BA 524288 524288')
                calistir('gizli sec gecersiz', 'gizli sec otp/psk a/b')
                calistir('gizli durum', 'gizli sec otp/psk a/b')
            if i == 2:
                calistir('gizli defter uret 1', yok)
        if i == 0:
            fat = Fat(disk.read())
            dogrula(fat.get('/gizli/A.kgd'), fat.get('/gizli/B.kgd'), 1)
            fat.verify_info()
            print('USB KGDEFTER1 1 MiB OK', flush=True)
    for i, (cpu, sonuc) in enumerate([('cortex-a72', yok), ('cortex-a72', 'GIZLI virtio-rng'),
                                        ('max', 'GIZLI RNDR')]):
        komut = arm(imaj, disk_yap(w, 'gpt'), cpu) + ['-nic', 'none']
        if i == 1:
            komut += ['-device', 'virtio-rng-device']
        with kabuk(w, f'a{i}', komut, b'kemgu> ') as calistir:
            calistir('gizli rastgele rapor', sonuc)


if __name__ == '__main__':
    with calisma_dizini(prefix='gizli66-') as tmp:
        w = Path(tmp)
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        imaj = derle(w / 'arm', Path(sys.argv[1]), Path('build/kem_os_comb.kem'))
        rastgele(w, imaj)
