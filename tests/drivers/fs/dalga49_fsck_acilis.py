"""Açılış günlüğünde açık ve temiz kapanışlar için FAT32 /ev denetimi."""
import gorunum139
import argparse
from pathlib import Path
import shutil
from dataclasses import replace

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import SECTOR
from dalga12_kahin import boot, fsck
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import uygulama_hucre
from dalga47_rapor import imaj_hazirla
from fsck_qmp import imaj
from surec_kahin import SurecConsole
from tani_esp import tani_esp


def fikstur(kok, kip, *, masa=None):
    ad = kip if masa is None else kip + '-masa'
    w, esp, nvme, sata = imaj_hazirla(kok, ad, tani=True, masaustu=masa)
    onceki = b'TEMIZ' if kip == 'temiz' else b'ACIK'
    govde = b'\nKAPANIS ' + onceki + b'\n'
    gunluk = f'KEMGU 1 0 {len(govde)}\n'.encode() + govde
    esp_veri = tani_esp(esp.read(), gunluk=gunluk)
    kaynak = imaj(w, 'capraz' if kip == 'salt' else 'sahipsiz')
    with esp.disk.open('r+b') as f, kaynak.open('rb') as g:
        f.seek(esp.start * SECTOR)
        f.write(esp_veri)
        shutil.copyfileobj(g, f)
    veri = replace(esp, no=2, start=esp.start + esp.count)
    return w, esp, nvme, sata, veri


def dene(kok, kip):
    w, esp, nvme, sata, veri = fikstur(kok, kip)
    once = veri.read()
    with boot(w, esp, nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        cikti = seri.read_bytes()
        if kip == 'onar':
            c.run('yaz /ev/yeni.txt denetim')
        elif kip == 'salt':
            assert b'FSCK /ev salt okunur: capraz zincir veya dongu\n' in cikti, seri
            c.run('yaz /ev/yeni.txt denetim', b'HATA bolum salt okunur\n')
        c.shutdown()
    kalici = icerik(Fat(esp.read()), 'efi/kemgu/gunluk.txt')
    bek = b'TEMIZ' if kip == 'temiz' else b'KIRLI'
    assert b'ONCEKI_KAPANIS ' + bek + b'\n' in kalici
    if kip == 'temiz':
        assert b'FSCK /ev' not in kalici
    if kip == 'onar':
        assert b'FSCK /ev onarilan 3\n' in kalici
        fsck(w, veri, 'acilis-onarim')
        assert Fat(veri.read()).get('/yeni.txt') == b'denetim'
    elif kip == 'salt':
        assert veri.read() == once
    print(f'Açılış fsck {kip} geçti', flush=True)


def bildirim_dene(kok, masa, kip):
    w, esp, nvme, sata, _ = fikstur(kok, kip, masa=masa)
    bek = 'Disk denetimi tamamlandı' if kip == 'onar' else 'Disk salt okunur bağlandı'
    with boot(w, esp, nvme, sata, klavye='ps2', gop_coz=(1280, 800),
              ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        _, ornek = uygulama_hucre(c, 1032, 744, bek, arka=gorunum139.ALT)
        (w / 'bildirim.ppm').write_bytes(ornek.read_bytes())
        q.call('quit')
        assert p.wait(timeout=5) == 0
    print(f'Açılış fsck {kip} masaüstü bildirimi geçti', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('kok', type=Path)
    ap.add_argument('--masa', type=Path)
    args = ap.parse_args()
    w = args.kok.resolve()
    assert w.is_relative_to(Path('build').resolve())
    for kip in ('temiz', 'onar', 'salt'):
        dene(w, kip)
    if args.masa:
        for kip in ('onar', 'salt'):
            bildirim_dene(w, args.masa.read_bytes(), kip)
