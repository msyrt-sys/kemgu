"""Bir Dalga 24 bozmasını ayrı Git çalışma ağacında QEMU'ya karşı sına."""
from dataclasses import dataclass
from pathlib import Path
import argparse
import re
import subprocess
from tempfile import TemporaryDirectory


KOK = Path(__file__).resolve().parents[2]
KABUK = 'test/ornekler/kem_os_x86_kabuk.kem'
SURUCULER = ('make', '-f', 'tests/drivers/Makefile.drivers')


@dataclass(frozen=True)
class Deney:
    dosya: str
    temiz: str
    bozuk: str
    komut: tuple[str, ...]
    kirmizi: str


DENEYLER = {
    'seri': Deney('drivers/usb/seri.kem', 'k.pid==24577', 'k.pid==24578',
                  (*SURUCULER, 'calistir_seri_qmp'), r'AssertionError:.*USB seri aygiti yok'),
    'fsck': Deney('drivers/fs/fat32_kontrol.kem', 'adet!=(boy+kb-1)/kb', 'adet<(boy+kb-1)/kb-1',
                  (*SURUCULER, 'calistir_fsck_qmp'), r'AssertionError:.*fsck /diskler/nvme0p3'),
    'disk': Deney('drivers/fs/fat32_sektor.kem', 'dizi_boyut(s.kayitlar) >= fat_sektor_butcesi(s.bpb)',
                  'dizi_boyut(s.kayitlar) >= 256', (*SURUCULER, 'calistir_disk_dolu'),
                  r'AssertionError:.*sektor onbellegi siniri'),
    'betik': Deney('test/ornekler/kem_os_betik.kem', 'eğer kod!=0 { ver tamam(a.hedef); }',
                   'eğer kod==0 { ver tamam(a.hedef); }',
                   ('make', 'calistir_bm_x86_boru'), r'AssertionError:.*akis.ks'),
    'duzenle': Deney('drivers/duzenle/islem.kem', 'ver du_kopyala(s,bas,son);',
                     'ver du_kopyala(s,bas,bas);', ('env', 'SUREC_TEKRAR=1', 'make', 'calistir_bm_x86_duzenle'),
                     r'du_ekran\(c,yol,satirlar,0,0,False,"  Kopyalandı"'),
    'top': Deney('runtime/mimari/x86_64/kem_surec_hw.kem',
                 'ver (kxs_cerceve_sayisi(yer) olarak tam64)*4096;',
                 'ver ((kxs_cerceve_sayisi(yer) olarak tam64)+1)*4096;',
                 (*SURUCULER, 'calistir_ps_qmp'), r'AssertionError: \{1:.*14725120'),
    'arm-betik': Deney('test/ornekler/kem_os_betik.kem',
                       'eğer kod!=0 { ver tamam(a.hedef); }', 'eğer kod==0 { ver tamam(a.hedef); }',
                       ('make', 'calistir_kem_os_arm_ag'), r'AssertionError:.*GIRDI/AKIS.KS'),
    'acilis': Deney('runtime/mimari/x86_64/kem_apic_hw.kem',
                    'kap_pit_bekle(bas+10)', 'kap_pit_bekle(bas+60)',
                    ('make', 'calistir_bm_x86_acilis_suresi'), r'ACILIS_KARAR .*kırmızı'),
}


def kos(deney, gunluk):
    with TemporaryDirectory(prefix='kemgu-dalga24-') as gecici:
        agac = Path(gecici) / 'repo'
        subprocess.run(['git', 'worktree', 'add', '--detach', agac, 'HEAD'], cwd=KOK, check=True)
        try:
            dosya = agac / deney.dosya
            metin = dosya.read_text(encoding='utf-8')
            assert metin.count(deney.temiz) == 1, deney.dosya
            dosya.write_text(metin.replace(deney.temiz, deney.bozuk), encoding='utf-8')
            bozma = subprocess.check_output(['grep', '-Fc', '--', deney.bozuk, dosya], text=True)
            assert int(bozma) == 1, (deney.dosya, bozma)
            with gunluk.open('w', encoding='utf-8') as f:
                sonuc = subprocess.run(
                    ['unshare', '-Urn', 'sh', '-c', 'ip link set lo up && exec "$@"', 'dalga24', *deney.komut],
                    cwd=agac, stdout=f, stderr=subprocess.STDOUT,
                )
            cikti = gunluk.read_text(encoding='utf-8', errors='replace')
            assert sonuc.returncode > 0 and re.search(deney.kirmizi, cikti), (sonuc.returncode, gunluk)
            print(f'Sabotaj uygulandı: {bozma.strip()}, kapı rc={sonuc.returncode}, günlük {gunluk}')
        finally:
            subprocess.run(['git', 'worktree', 'remove', '--force', agac], cwd=KOK, check=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('deney', choices=tuple(DENEYLER))
    p.add_argument('gunluk', type=Path)
    a = p.parse_args()
    kos(DENEYLER[a.deney], a.gunluk.resolve())
