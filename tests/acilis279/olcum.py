"""Tek vCPU ile kabuk, ELF ve ilk kare. Ön derleme ölçüm süresine girmez."""
from argparse import ArgumentParser, SUPPRESS
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from boyut import incele
from olc import ARM, PC, eklenti, hazirla, olc, tablo


def ayrintili(arm):
    plan = 'drivers.elf.elf64.elf64_plan'
    if arm:
        return f'{ARM} ael_plan {plan} ael_yukle'
    return PC.replace('bd_usb_diskleri',
                      'bd_sabit_bul bd_nvme_sur bd_ahci_sur bh_hublari_kur bd_usb_diskleri'
                      ).replace('kxs_hazirla', f'ks_elf_plan {plan} kxs_hazirla ks_elf_aktar')


def simgeler(w, adlar):
    # Aynı addaki yerel simgeleri de topla. Toplam ve evre sırası olc.oku içinde doğrulanır.
    say = {}
    for satir in (w/'iz').read_text(encoding='ascii').splitlines():
        if satir.startswith('#'):
            _, i, n = satir.split()
            ad = adlar[int(i)]
            say[ad] = say.get(ad, 0)+int(n)
    return say


def olcum(arm, iz, say):
    isler = {k: n-b for k, (n, _, b, _) in iz.items() if k != 'firmware'}
    kabuk = 'av_kabuk' if arm else 'kabuk'
    ciz = 'av_elf_ekran' if arm else 'ksv_gop_satir'
    adlar = list(isler)
    return {'kabuk': sum(isler[k] for k in adlar[:adlar.index(kabuk)]),
            'etkin': sum(isler.values()), 'ilk_kare': isler['elf.masa_yurut'],
            ciz: say.get(ciz, 0), 'elf64': say.get('drivers.elf.elf64.elf64_plan', 0)}


def calistir(w, arm, sade, dok):
    c = Path('build/kem_os.elf').resolve() if arm else w/'k.elf'
    m = w/'masaustu.elf'
    evre = ayrintili(arm) if dok and not sade else None
    iz = olc(w, arm, c, m, evreler=evre, sade=sade, ayrinti=dok)
    _, adlar = tablo(w, arm, c, m)
    say = simgeler(w, adlar)
    deger = olcum(arm, iz, say)
    print('Etkin komut', deger)
    if dok:
        for yol in (c, m):
            print(yol.name, 'dosya, PT_LOAD, bellek', incele(yol)[:3])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = ArgumentParser(description=__doc__)
    p.add_argument('mimari', choices=['arm', 'pc'])
    p.add_argument('--sade', action='store_true', help='İsteğe bağlı aygıtları çıkar')
    p.add_argument('--dok', action='store_true', help='Alt evreleri ve boyutları yaz')
    p.add_argument('--hazir', type=Path, help=SUPPRESS)
    a = p.parse_args()
    arm = a.mimari == 'arm'
    if a.hazir:
        if Path("build").resolve() not in a.hazir.resolve().parents:
            p.error("Ölçüm dizini build altında olmalı")
        calistir(a.hazir, arm, a.sade, a.dok)
    else:
        with TemporaryDirectory(dir='build', prefix='a279-') as td:
            w = Path(td).resolve()
            eklenti(w)
            hazirla(w, arm)
            subprocess.run([sys.executable, '-B', '-u', '-X', 'utf8', __file__,
                            *sys.argv[1:], '--hazir', w], check=True, timeout=30)
