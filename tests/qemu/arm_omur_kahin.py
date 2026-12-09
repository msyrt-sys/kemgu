"""ARM EL0 ve FAT32 yaşam döngülerinde çerçeve ve canlı heap'i ölç."""
import argparse
from pathlib import Path
import re

from arm_deney_derle import deney_derle
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from qemu_arm import hizlandirici
from smp_kahin import sayac, semboller
from surec_imaj import dosyali_fat


def kos(w, img, dosya, turlar):
    w.mkdir()
    hiz = hizlandirici()
    sim = semboller(img.with_suffix('.elf'))
    disk = None
    if dosya:
        fat, disk = w/'veri.fat', w/'disk.img'
        dosyali_fat(fat, {})
        gpt(disk, [(fat, 0, DATA)])
    with makine(w, img, Path('build/kem_user.elf'), 2, hiz, 3 if hiz == 'kvm' else 2,
                disk=disk, nic=False) as (q, p, seri):
        kayit = bekle('ARM kaynak sayımları', seri.read_bytes,
                      lambda b: re.search(rb'ARM OMUR (?:SON|HATA) \d+ \d+ \d+\r?\n|PANIK:[^\n]+\n', b),
                      sure=180, surec=p)
        q.call('stop')
        adet = sayac(q, w, sim['ao_sayac'])
        n = sayac(q, w, sim['kaf_yonetim'])
        bos = sayac(q, w, n+136)
        aktif = sayac(q, w, sim['kap_etkin'])
        sayim = [tuple(map(int, r)) for r in re.findall(rb'ARM OMUR (?:BAS|ARA|SON|HATA) (\d+) (\d+) (\d+)', kayit)]
        assert len(sayim) >= 2, kayit[-400:]
        once, sonra = sayim[0], sayim[-1]
        print(f'ARM OMUR {hiz} {adet} tur {once} -> {sonra}, QMP çerçeve={bos} etkin={aktif}', flush=True)
        assert sonra[1:] == (bos, aktif) and bos > 0 and aktif == 0
    if disk and b'ARM OMUR SON ' in kayit:
        _, lba, _ = host_liste(disk)[0]
        fat = host_fat(disk, lba)
        assert 'OMUR.BIN' not in fat.directory(fat.root)
    assert adet == turlar and b'ARM OMUR SON ' in kayit, kayit[-400:]
    assert once == sonra, (once, sonra)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', choices=('kemgu', 'codegen'))
    p.add_argument('--is-yuku', choices=('surec', 'dosya'), default='surec')
    p.add_argument('--turlar', type=int, default=1000)
    a = p.parse_args()
    if not 1 <= a.turlar <= 1000:
        p.error('--turlar 1–1000 olmalı')
    dosya = a.is_yuku == 'dosya'
    secim = 'doğru' if dosya else 'yanlış'
    yapilandirma = f'sabit AO_DOSYA: mantıksal = {secim};\nsabit AO_TUR: tam64 = {a.turlar};'
    with calisma_dizini(prefix='arm-omur-') as tmp:
        w = Path(tmp)
        for ad in (a.derleyici,) if a.derleyici else ('kemgu', 'codegen'):
            kok = w/ad
            kok.mkdir()
            img = deney_derle(kok, 'arm_omur_konuk.kem', yapilandirma, derleyici=Path('build')/ad)
            kos(kok/'qemu-run', img, dosya, a.turlar)
