"""Her değişikliği ayrı kaynak kopyasında, aynı konak kapısıyla sına."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from denetle import MASA, govde, oku

# İlk üç değişiklik derlenir. Kalanları çağrı ve atama denetimi ayırt eder.
BOZMALAR = (
    ('alan', 'belge_yeni(eski.numara,eski.katla)', 'belge_yeni(yanlış,eski.katla)',
     'Şablon pencere tercihini unuttu'),
    ('ileti', '"Yer açıp Ctrl+S ile kaydedin"', '"Kaydedildi"', 'Disk dolu iletisi'),
    ('onay', '(t.tur==MENU_DUZENLE ve t.belge.t.kirli) veya', 'yanlış veya', 'Onaysız kapanış'),
    ('eksik', 'belge_duzenle_ac(t,yol,is,doğru);', '',
     'Eksik veya ortak işlevi atlayan yol belge_duzenle_ac'),
    ('yeni', 'işlev belge_bos()', 'işlev yeni_yol() -> MasaBelge { ver belge_bos(); }\nişlev belge_bos()',
     'Eksik veya ortak işlevi atlayan yol belge_bos'),
    ('komut', 'kag_esit(s,"masaustu kapat") { cikis_istegi=doğru; }',
     'kag_esit(s,"masaustu kapat") { ver 0; }', 'Onaysız kapanış veya eksik çıkış yolu'),
)


def ana():
    s = oku(MASA)
    with TemporaryDirectory(dir='build', prefix='boz166-') as dizin:
        kurucu = govde(s, 'belge_bos')
        kopya = kurucu.replace('belge_bos()', 'yeni_yol()')
        for ad, once, sonra, ileti in (*BOZMALAR, (
                'kopya', kurucu, kurucu+'\n'+kopya, 'Eksik veya ortak işlevi atlayan yol MasaBelge {')):
            if s.count(once) != 1:
                raise ValueError(f'{ad} tekil değil')
            p = Path(dizin)/(ad+'.kem')
            p.write_text(s.replace(once, sonra), encoding='utf-8', newline='')
            r = subprocess.run([sys.executable, '-B', '-X', 'utf8', 'tests/yol166/denetle.py',
                                '--kaynak', str(p)], encoding='utf-8', stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=60)
            if r.returncode != 1 or ileti not in r.stdout:
                raise RuntimeError(f'{ad} beklenen hatayı vermedi, rc={r.returncode}\n{r.stdout}')
            print(f'{ad} rc={r.returncode} · {ileti}')


if __name__ == '__main__':
    ana()
