"""UEFI_KAYNAK ile dosya önbellekli kabuk üret. Girdi dosyaları salt okunur."""
import os
from pathlib import Path
import subprocess
import sys

KABUK = Path('test/ornekler/kem_os_x86_kabuk.kem')
RT = Path('runtime/mimari/x86_64')
HARNESS = 'test/bm_x86_uefi_harness.sh'


def bagla(w):
    w.mkdir(parents=True, exist_ok=True)
    tarif = Path(HARNESS).read_text(encoding='utf-8')
    satir, = [s for s in tarif.splitlines() if s.strip().startswith(KABUK.name+')')]
    ekler = satir.split('$RT ')[1].split('"')[0].split()
    s = ''.join(p.read_text(encoding='utf-8') for p in [*map(Path, ekler), KABUK])
    # Aynı birleşik birimde yalnız dosya çağrılarını bağla. Eski yollar
    # özel akış, devre dışı durum ve diğer dosya sistemleri için korunur.
    for once, sonra in [
        ('işlev kd_doldur(', 'işlev xfd_tek('),
        ('eşleş kd_gecici_kur(&değişken d)', 'xfd_kur(); eşleş kd_gecici_kur(&değişken d)'),
        ('eşleş ksv_yoldan_bilgi(b,y) {\n        hata(e) => {\n            eğer (kip&KSV_OLUSTUR)',
         'eşleş xfd_bilgi(b,y,kip) {\n        hata(e) => {\n            eğer (kip&KSV_OLUSTUR)'),
        ('eşleş kd_mutasyon_ham(d,y,islem) {', 'eşleş xfd_mutasyon(d,y,islem) {'),
        ('ver ksv_oku(b,a,c,d);', 'ver xfd_oku(b,a,c,d);'),
        ('ver ksv_dizin_oku(b,a,c,d);', 'ver xfd_dizin(b,a,c,d);'),
    ]:
        if s.count(once)!=1:
            raise ValueError(once)
        s = s.replace(once, sonra)
    kaynak = w/'dosya197.kem'
    kaynak.write_text(s+'\n'+(RT/'kem_dosya_hw.kem').read_text(encoding='utf-8'), encoding='utf-8', newline='')
    subprocess.run(['bash', HARNESS], check=True, env=dict(os.environ, UEFI_CALISMA_DIZINI=str(w),
                   UEFI_KAYNAK=str(kaynak), KEMGU_TAHLIYE='1', UEFI_YALNIZ_DERLE='1'))


if __name__ == '__main__':
    bagla(Path(sys.argv[1]))
