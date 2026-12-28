"""Aynı girdiyi iki derleyiciye sırayla ver. Linux, GNU time ve depo kökü gerekir."""
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile

from olc136 import bellek

GIRDI = [
    (0, '--check', 'selfhost/codegen.kem'),
    (0, '--llvm', '--tahliye', 'selfhost/codegen.kem'),
    (1, '--check', 'test/ornekler/kem_os_x86_kabuk.kem'),
]


def olc(ikili, girdi, rapor):
    bellek()
    beklenen, *arg = girdi
    p = subprocess.run(['/usr/bin/time', '-q', '-f', '%U %S %e %M', '-o', rapor, ikili, *arg],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=240)
    if p.returncode != beklenen:
        raise ValueError((ikili, arg, p.returncode))
    kullanici, sistem, duvar, bellek_kib = map(float, rapor.read_text().split())
    return round(kullanici + sistem, 2), duvar, int(bellek_kib)


def karsilastir(oneri, tur=10):
    ikili = ['build/codegen', oneri]
    with tempfile.TemporaryDirectory(dir='build/oneri') as gecici:
        rapor = Path(gecici) / 'sure'
        print('sıra\tikili\tCPU (s)\tgeçen (s)\tRSS (KiB)')
        for girdi in GIRDI:
            print(' '.join(girdi[1:]), flush=True)
            sonuc = [[], []]
            # İlk çift ısınma. Daha sonra önce başlayan değişir.
            for i in range(tur + 1):
                for j in ([0, 1] if i % 2 == 0 else [1, 0]):
                    veri = olc(ikili[j], girdi, rapor)
                    print(i, ikili[j], *veri, sep='\t', flush=True)
                    if i:
                        sonuc[j].append(veri)
            for j in [0, 1]:
                print('ortanca', ikili[j], *map(median, zip(*sonuc[j])), sep='\t', flush=True)


if __name__ == '__main__':
    karsilastir(sys.argv[1])
