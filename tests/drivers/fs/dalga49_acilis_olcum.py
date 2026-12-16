"""Temiz ve kirli kapanıştan sonra açılışta dosya sistemi denetimini ölç."""
import argparse
import csv
from pathlib import Path
import shutil
from statistics import median
from time import monotonic_ns

from bekle import bekle, seri_oku
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga49_fsck_acilis import fikstur
from dalga49_kesinti import yama


def dene(girdi, sablon, kip):
    w, esp, nvme, sata, _ = girdi
    with sablon.open('rb') as f, esp.disk.open('r+b') as g:
        shutil.copyfileobj(f, g)
    bas = []
    with boot(w, esp, nvme, sata, baslatma=lambda: bas.append(monotonic_ns()),
              ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        _, son = bekle('ilk kabuk istemi', lambda: (seri_oku(seri), monotonic_ns()),
                           lambda c: b'KABUK_HAZIR\n' in c[0], aralik=.005, sure=45, surec=p)
        c = acilis_konsolu(w, q, p, seri)
        durum = int.from_bytes(c.mem(c.symbols['kd_acilis_fsck'], 4), 'little')
        assert durum == int(kip == 'onar'), (seri, durum, kip)
        konuk = c.sayi('ks_acilis_ms')
        assert konuk > 0, seri
        q.call('quit')
        assert p.wait(timeout=10) == 0
    return konuk, (son - bas[0]) / 1e6


def kos(w, ad, cift):
    w.mkdir()
    kaynak = w / CEKIRDEK.name
    s = CEKIRDEK.read_text(encoding='utf-8')
    kaynak.write_text(yama(s, '        kd_esp_onceki_durum(&değişken d);\n', '')
                       .replace('kd_ev_bagla(&değişken d,doğru)', 'kd_ev_bagla(&değişken d,yanlış)'),
                       encoding='utf-8')
    cekirdekler = {'temel': kaynak, 'denetim': CEKIRDEK}
    kollar = {}
    for kip, yol in cekirdekler.items():
        kok = w / kip
        cekirdek_derle(kok, f'build/{ad}', yol)
        for yap in ('temiz', 'onar'):
            sekil = fikstur(kok, yap)
            sablon = kok / f'{yap}.img'
            shutil.copyfile(sekil[1].disk, sablon)
            kollar[kip, yap] = sekil, sablon

    temiz = 0.0
    with (w / 'sonuc.csv').open('w', encoding='utf-8', newline='') as f:
        csv_yaz = csv.writer(f, lineterminator='\n')
        csv_yaz.writerow(('kapanis', 'cift', 'temel_konuk_ms', 'denetim_konuk_ms',
                         'temel_host_ms', 'denetim_host_ms', 'konuk_fark_yuzde'))
        for yap in ('temiz', 'onar'):
            oranlar, gecikmeler = [], []
            for i in range(cift):
                olcum = {}
                for kip in (('temel', 'denetim') if i % 2 == 0 else ('denetim', 'temel')):
                    sekil, sablon = kollar[kip, yap]
                    olcum[kip] = dene(sekil, sablon, yap if kip == 'denetim' else 'temiz')
                temel, th = olcum['temel']
                denetim, dh = olcum['denetim']
                oran = (denetim / temel - 1) * 100
                oranlar.append(oran)
                gecikmeler.append(denetim - temel)
                csv_yaz.writerow((yap, i + 1, temel, denetim, f'{th:.3f}', f'{dh:.3f}', f'{oran:.3f}'))
                f.flush()
            etki = median(oranlar)
            print(f'FSCK açılış {ad} {yap}: {cift} çift, medyan fark {etki:.3f}%, {median(gecikmeler):+.1f} ms',
                  flush=True)
            if yap == 'temiz':
                temiz = etki
    return temiz


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--cift', type=int, default=9)
    a = p.parse_args()
    w = a.dizin.resolve()
    if not w.is_relative_to(Path('build').resolve()) or a.cift < 3:
        p.error('build/ altında en az üç çift gerekli')
    temiz = {ad: kos(w / ad, ad, a.cift) for ad in ('kemgu', 'codegen')}
    assert all(etki <= 1 for etki in temiz.values()), temiz
