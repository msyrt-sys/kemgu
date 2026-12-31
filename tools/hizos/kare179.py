"""Üründeki RAM izi, taşıma ve sunum döngüsünü sahte GOP ile çalıştır."""
from pathlib import Path
from runpy import run_path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def oku(yol):
    return Path(yol).read_text(encoding='utf-8')


def parca(s, bas, son):
    i = s.index(bas)
    return s[i:s.index(son, i)]


def dene():
    m = oku('test/kullanici/masaustu.kem')
    sis = oku('runtime/kullanici/ortak/kem_sis.kem')
    kod = oku('drivers/ekran/yuzey.kem').replace('genel ', '') + '\n'
    kod += parca(sis, 'çıplak işlev sis_metin_adres(', 'çıplak işlev sis_metin(')
    kod += next(s for s in sis.splitlines() if 'işlev sis_alan(' in s) + '\n'
    kod += parca(m, 'çıplak işlev term_sayi_koy(', 'işlev term_parca(')
    kod += parca(m, 'işlev masa_alt(', 'işlev masa_ust(')
    kod += parca(m, 'sabit MASA_IZ_BAS:', 'çıplak işlev masa_iz_al(')
    kod += parca(m, 'çıplak işlev masa_iz_tasi(', '\n}')+'\n}\n'
    kod += oku('tests/drivers/hiz179/kare.kem.in')
    with TemporaryDirectory(dir='build', prefix='k179-') as yer:
        yol = Path(yer)/'kare.kem'
        yol.write_text(kod, encoding='utf-8', newline='')
        subprocess.run([shutil.which("bash") or "bash", 'otomasyon/chatgpt/dogrula.sh', yol], check=True)
        b = oku('runtime/mimari/x86_64/kem_ekran_bga.kem')
        kod = parca(b, 'kullan drivers::ekran::psf', 'çıplak işlev dispi_yaz')
        kod += parca(b, 'çıplak işlev lfb_px(', '// PCI')
        kod += parca(b, 'işlev ekran_glif(', '// ---- AYNA')
        kod += parca(sis, 'çıplak işlev sis_metin_adres(', 'çıplak işlev sis_metin(')
        kod += next(s for s in sis.splitlines() if 'işlev sis_alan(' in s) + '\n'
        yol = Path(yer)/'konsol.kem'
        yol.write_text(kod+oku('tests/drivers/hiz179/konsol.kem.in'), encoding='utf-8', newline='')
        subprocess.run([shutil.which("bash") or "bash", 'otomasyon/chatgpt/dogrula.sh', yol], check=True)
        # Var olan zil kâhinini bağımsız 179 çağrısında da çalıştır.
        run_path('tests/drivers/hiz176/kapi.py')['tablet'](
            Path(yer), oku('runtime/mimari/arm64/kem_vfs_hw.kem'))
    print('2048 olayda tüm pikseller ve üç konsol çizimi eşit')


if __name__ == '__main__':
    dene()
