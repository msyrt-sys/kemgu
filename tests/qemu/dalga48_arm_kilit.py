"""Aynı ARM bilet kilidi kâhinini sabit yükte, tekrar vermeden iki imajda koşar."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import sys
import traceback

from arm_deney_derle import deney_derle
from arm_kilit_kahin import dene
from qemu_arm import hizlandirici


DERLEYICILER = ('build/kemgu', 'build/codegen')


def imajlari_kur(kok):
    imajlar = []
    for derleyici in DERLEYICILER:
        w = kok / Path(derleyici).name
        w.mkdir()
        imajlar.append(deney_derle(w, 'arm_kilit_konuk.kem', derleyici=Path(derleyici)))
    return imajlar


def kos(imajlar):
    cpular = os.sched_getaffinity(0)
    if len(cpular) != 2 or hizlandirici() != 'kvm':
        raise RuntimeError('ARM SMP yük turu için iki sabit konak CPU ve KVM gerekli')
    sonuc = 0
    for derleyici, imaj in zip(DERLEYICILER, imajlar, strict=True):
        rc = 0
        gunluk = StringIO()
        with redirect_stdout(gunluk), redirect_stderr(gunluk):
            try:
                dene(imaj, 'kvm', 3, 8, cpular, tani=True)
            except AssertionError:
                traceback.print_exc()
                rc = 1
                sonuc = 1
        print(f'ARM SMP turu {derleyici} (rc={rc})', flush=True)
        print(gunluk.getvalue(), end='', flush=True)
    return sonuc


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('İki ARM imajı gerekli: C ve self')
    raise SystemExit(kos(tuple(map(Path, sys.argv[1:]))))
