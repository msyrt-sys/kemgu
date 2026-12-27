"""Sekiz pencereyi aynı QMP izinde, gölge kapalı ve açık ölç."""
import argparse
from pathlib import Path
import statistics

from dalga12_kahin import boot
from dalga42_masaustu_kahin import cizim_kos
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w, derleyici, kaynak):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    kod = kaynak.read_text(encoding='utf-8')
    kurulum = 'm.denetimler=denetimler; m.duvar=oturum;'
    assert kod.count(kurulum) == 1
    # surec_elf mimariye özgü parçaları kaynak dosyasının adıyla eşler.
    golgeli = w / 'golgeli' / 'masaustu.kem'
    golgeli.parent.mkdir(exist_ok=True)
    golgeli.write_text(kod.replace(kurulum, kurulum + ' m.golge=tam_ekran ve değil oturum;'), encoding='utf-8')
    elfler = {}
    for acik, yol in ((False, kaynak), (True, golgeli)):
        elf = w / ('acik.elf' if acik else 'kapali.elf')
        derle(derleyici, yol, elf)
        elfler[acik] = elf.read_bytes()
    assert elfler[True] != elfler[False], 'İki etki kipi aynı ELF dosyasını kullanıyor'
    for i in range(3):
        for acik in (False, True):
            konuk = w / f'{i+1}-{acik}'
            konuk.mkdir()
            (konuk/'esp').symlink_to(w/'esp', target_is_directory=True)
            (konuk/'k.elf').symlink_to(w/'k.elf')
            usb, nvme, sata = imajlar(konuk, {'masaustu.elf': elfler[acik]})
            with boot(konuk, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
                      ag_aygitlari=('-nic', 'none')) as (q, p, ser):
                c = SurecConsole(konuk, q, p, ser)
                kareler = cizim_kos(c, konuk/'ornek.ppm', golge=acik)
                c.shutdown()
            print(f'ETKI OLCUM {i+1} {acik} {statistics.median(kareler):.3f} {max(kareler):.3f}',
                  flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, default=Path('test/kullanici/masaustu.kem'))
    a = p.parse_args()
    a.calisma.mkdir(exist_ok=True, parents=True)
    kos(a.calisma.resolve(), a.derleyici, a.kaynak)
