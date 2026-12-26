"""Zamanlayıcının gerçek konuk kesmelerinden adres kaydettiğini doğrula."""

import argparse
from pathlib import Path
import subprocess
from time import monotonic

from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, wait_for
from profil_rapor import rapor_oku, say
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat, imajlar
from surec_kahin import SurecConsole


def dogrula(elf, rapor):
    adresler = rapor_oku(rapor)
    assert len(adresler) >= 3 and min(adresler) > 0, adresler
    sayim = say(elf, adresler)
    assert len(adresler) == sum(sayim.values())
    assert sayim['[sembolsuz]'] < len(adresler), sayim
    print('PROFIL OK', len(adresler), sayim.most_common(5), flush=True)


def x86(w):
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        c.run('profil oku', b'PROFIL 0\n')
        c.run('profil durdur', b'HATA profil zaten durdu\n')
        c.run('profil baslat')
        c.run('profil oku', b'HATA once profil durdur\n')
        tik = c.tik()
        wait_for(p, lambda: c.tik() - tik >= 5)
        c.run('profil durdur')
        rapor = []
        c.run('profil oku', rapor.append)
        dogrula(w/'k.elf', rapor[0])
        c.shutdown()


def arm(w, derleyici):
    imaj = derle(w, derleyici, Path('build/kem_os_comb.kem'))
    esp, veri, disk = (w / ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {})
    gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    seri = w/'profil.seri'
    argv = komut(['-display', 'none', '-kernel', str(imaj), '-monitor', 'none',
                  '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0',
                  '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio'])
    with seri.open('wb') as f, qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(ISTEM)
        c.komut('profil oku', b'PROFIL 0\n')
        c.komut('profil durdur', b'HATA profil zaten durdu\n')
        c.komut('profil baslat', b'')
        c.komut('profil oku', b'HATA once profil durdur\n')
        # Örnek sayısı geçen süreyle orantılıdır (dilim 10 ms). Sabit komut sayısı hızlı konakta tek dilime sığıyordu.
        i, son = 0, monotonic() + 0.5
        while i < 8 or monotonic() < son:
            c.komut(f'echo {i}', f'{i}\n'.encode())
            i += 1
        c.komut('profil durdur', b'')
        dogrula(w/'kem_os.elf', c.komut('profil oku'))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mimari', choices=('x86', 'arm'))
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici', type=Path)
    a = p.parse_args()
    if a.mimari == 'x86':
        x86(a.dizin.resolve())
    else:
        arm(a.dizin.resolve(), a.derleyici)
