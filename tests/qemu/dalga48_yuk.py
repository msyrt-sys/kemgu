"""Mevcut QEMU kapılarını iki konak CPU'sunda sürekli TCG yüküyle ölçer."""
import argparse
import csv
import os
from contextlib import ExitStack
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from time import monotonic

from cpu_cekisme import cpu_mesgul


HEDEFLER = {
    'http': ('Makefile', 'calistir_bm_x86_http', 'NIC', ('HTTP NVMe ve AHCI',)),
    'alarm': ('tests/drivers/Makefile.drivers', 'dalga45-saat-alarm', 'dalga43-saat-alarm',
              ('DALGA45 SAAT hda', 'DALGA45 SAAT ac97')),
}


def yuk_konuklari(yonetim, sabitle, dizin, adet):
    # Sıfırlama vektöründe JMP $ çalışır. Konukta ağ, disk ve seri aygıt yoktur.
    bios = dizin / 'yuk.bin'
    kod = bytearray(65536)
    kod[-16:-14] = bytes((0xeb, 0xfe))
    bios.write_bytes(kod)
    gunluk = yonetim.enter_context((dizin / 'yuk.log').open('wb'))
    komut = [*sabitle, 'qemu-system-x86_64', '-machine', 'pc,accel=tcg',
             '-m', '16M', '-bios', str(bios), '-nodefaults', '-nic', 'none',
             '-display', 'none', '-monitor', 'none', '-serial', 'none', '-no-reboot']
    surecler = []
    for _ in range(adet):
        surec = subprocess.Popen(komut, stdout=gunluk, stderr=subprocess.STDOUT)
        yonetim.callback(durdur, surec)
        surecler.append(surec)
    return surecler


def durdur(surec):
    if surec.poll() is None:
        surec.kill()
    surec.wait()


def derleyici_sonuclari(cikti, ad, isaretler):
    ayirac = rf'^{re.escape(ad)} turu build/(kemgu|codegen) \(rc=(\d+)\)$'
    basliklar = list(re.finditer(ayirac, cikti, re.M))
    sonuc = {}
    for i, baslik in enumerate(basliklar):
        son = basliklar[i + 1].start() if i + 1 < len(basliklar) else len(cikti)
        satirlar = cikti[baslik.end():son].splitlines()
        tam = all(sum(s.startswith(i) for s in satirlar) == 1 for i in isaretler)
        sonuc[baslik[1]] = int(baslik[2]) or int(not tam)
    return tuple(sonuc.get(d, 'eksik') for d in ('kemgu', 'codegen'))


def kapi_kos(komut, ortam, log, cpular):
    tamamlanan = None
    with log.open('wb') as gunluk:
        def calistir(_):
            nonlocal tamamlanan
            tamamlanan = subprocess.run(komut, env=ortam, stdout=gunluk, stderr=subprocess.STDOUT)

        bas = monotonic()
        # Yük yüzdesi, testten önce ve sonra alınan sayaçların farkıdır.
        oran = cpu_mesgul(cpular, uyku=calistir)
        sure = monotonic() - bas
    return tamamlanan.returncode, sure, oran


def kos(hedef, cpular, turlar, adet, kok):
    sabitle = ['taskset', '-c', ','.join(map(str, sorted(cpular)))]
    ortam = {**os.environ, 'KEMGU_TAM_TAKIM': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
    kok.mkdir(parents=True, exist_ok=True)
    dizin = Path(tempfile.mkdtemp(prefix=f'{hedef}-', dir=kok))
    if hedef == 'arm':
        from dalga48_arm_kilit import imajlari_kur

        kapi, calistirici = 'calistir_arm_smp_asiri', 'ARM SMP'
        isaretler = ('ARM bekleme CNTVCT=',)
        imajlar = imajlari_kur(dizin)
        komut = [*sabitle, sys.executable, '-B', 'tests/qemu/dalga48_arm_kilit.py', *imajlar]
    else:
        makefile, kapi, calistirici, isaretler = HEDEFLER[hedef]
        # -j1 iki CPU'ya sabitli make'i sınırlar, NIC'in yerleşik C/self çiftini korur.
        komut = [*sabitle, 'make', '-f', makefile, '-j1', '--output-sync=target', kapi]
    print(f'{kapi}, CPU {sorted(cpular)}, {adet} yük konuğu, kayıt {dizin}', flush=True)
    hata = 0
    with ExitStack() as yonetim:
        surecler = yuk_konuklari(yonetim, sabitle, dizin, adet)
        tablo = yonetim.enter_context((dizin / 'turlar.tsv').open('w', encoding='utf-8', newline=''))
        yaz = csv.writer(tablo, delimiter='\t')
        yaz.writerow(('tur', 'make_rc', 'kemgu_rc', 'codegen_rc', 'sure_sn', 'cpu_mesgul', 'yuk_durumu'))
        for tur in range(1, turlar + 1):
            log = dizin / f'{tur:03}.log'
            rc, sure, oran = kapi_kos(komut, ortam, log, cpular)
            cikti = log.read_text(encoding='utf-8', errors='replace')
            sonuclar = derleyici_sonuclari(cikti, calistirici, isaretler)
            tam = sonuclar == (0, 0)
            yuk = all(s.poll() is None for s in surecler) and oran >= 0.9
            hata += int(rc != 0 or not tam or not yuk)
            yaz.writerow((tur, rc, *sonuclar, f'{sure:.3f}', f'{oran:.3f}', int(yuk)))
            tablo.flush()
            print(f'{hedef} {tur}/{turlar}: rc={rc}, C/self={sonuclar}, CPU={oran:.1%}, '
                  f'yük={int(yuk)}, {sure:.1f} sn', flush=True)
            if not yuk:
                print(f'Yük doğrulanamadı. Tamamlanan tur {tur}/{turlar}.', flush=True)
                return 1
    print(f'{hedef}: {hata}/{turlar} başarısız', flush=True)
    return int(hata != 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('hedef', choices=(*HEDEFLER, 'arm'))
    ap.add_argument('--tur', type=int, required=True)
    ap.add_argument('--cpu', type=int, nargs=2, required=True, metavar=('CPU1', 'CPU2'))
    ap.add_argument('--konuk', type=int, default=2)
    args = ap.parse_args()
    cpular = set(args.cpu)
    if len(cpular) != 2 or not cpular <= os.sched_getaffinity(0):
        ap.error('İki farklı ve kullanılabilir CPU gerekli')
    if args.tur < 1 or args.konuk < 2:
        ap.error('En az bir tur ve iki yük konuğu gerekli')
    raise SystemExit(kos(args.hedef, cpular, args.tur, args.konuk, Path('build/dalga48/yuk')))
