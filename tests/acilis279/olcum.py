"""Tek vCPU ile kabuk, ELF ve ilk kare. Ön derleme ölçüm süresine girmez."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory

from boyut import incele
from olc import ARM, PC, eklenti, hazirla, olc
from parca import sinama


def ayrintili(arm):
    plan = 'drivers.elf.elf64.elf64_plan'
    if arm:
        return f'{ARM} ael_plan {plan} ael_yukle'
    return PC.replace('bd_usb_diskleri',
                      'bd_sabit_bul bd_nvme_sur bd_ahci_sur bh_hublari_kur bd_usb_diskleri'
                      ).replace('kxs_hazirla', f'ks_elf_plan {plan} kxs_hazirla ks_elf_aktar')


def olcum(arm, iz, say):
    isler = {k: n-b for k, (n, _, b, _) in iz.items() if k != 'firmware'}
    kabuk = 'av_kabuk' if arm else 'kabuk'
    ciz = 'av_elf_ekran' if arm else 'ksv_gop_satir'
    adlar = list(isler)
    sonuc = {'kabuk': sum(isler[k] for k in adlar[:adlar.index(kabuk)]),
            'etkin': sum(isler.values()), 'ilk_kare': isler['elf.masa_yurut'],
            ciz: say.get(ciz, 0), 'elf64': say.get('drivers.elf.elf64.elf64_plan', 0)}
    if arm:
        sonuc['fat_plan'] = say.get('drivers.fs.fat32_sektor.fat_sektor_aralik_plani', 0)
        sonuc['bayt_sifir'] = say.get('drivers.ortak.bayt.bayt_sifir_doldur', 0)
    return sonuc


def kontrol(deger, tavan):
    assert deger.keys() == tavan.keys()
    for ad, sinir in tavan.items():
        if not 0 < deger[ad] <= sinir:
            raise ValueError(ad, deger[ad], sinir)


def dene(arm, deger):
    # Tavanlar taban ve üç turdaki TCG bloklarından. Disk yoklaması toplamda değişebilir.
    tavan = (dict(kabuk=5_000_000, etkin=32_500_000, ilk_kare=11_700_000,
                  av_elf_ekran=900_000, elf64=1000, fat_plan=650_000,
                  bayt_sifir=680_000) if arm else
             dict(kabuk=20_000_000, etkin=56_000_000, ilk_kare=18_800_000,
                  ksv_gop_satir=2_000_000, elf64=1000))
    kontrol(deger, tavan)
    for ad, sinir in tavan.items():
        for bozuk in (0, sinir+1):
            try:
                kontrol({**deger, ad: bozuk}, tavan)
            except ValueError as e:
                assert e.args == (ad, bozuk, sinir)
            else:
                raise AssertionError((ad, bozuk))
    print('ACILIS279 OK', 'ARM64' if arm else 'x86_64', 2*len(tavan), 'bozma reddedildi')


def calistir(w, arm, c, m, sade, dok):
    evre = ayrintili(arm) if dok and not sade else None
    say = {}
    iz = olc(w, arm, c, m, evreler=evre, sade=sade, ayrinti=dok, say=say)
    deger = olcum(arm, iz, say)
    print('Etkin komut', deger)
    if not sade:
        dene(arm, deger)
        if arm:
            sinama(w, c, m)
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
    a = p.parse_args()
    arm = a.mimari == 'arm'
    with TemporaryDirectory(dir='build', prefix='a279-') as td:
        w = Path(td).resolve()
        eklenti(w)
        c, m = hazirla(w, arm)
        calistir(w, arm, c, m, a.sade, a.dok)
