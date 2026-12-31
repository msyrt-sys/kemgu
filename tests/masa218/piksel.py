"""Üretim gövdelerini genel yüzey işlemleri ve kanal hesabıyla karşılaştır."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

D = Path(__file__).parent


def oku(p):
    return Path(p).read_text(encoding='utf-8')


def govde(s, ad):
    i = s.index('işlev '+ad+'(')
    return s[s.rfind('\n', 0, i)+1:s.index('\n}', i)+2]+'\n'


def kod():
    masa = oku('test/kullanici/masaustu.kem')
    sis = oku('runtime/kullanici/ortak/kem_sis.kem')
    s = oku('drivers/ekran/yuzey.kem').replace('genel ', '')
    s += sis[sis.index('çıplak işlev sis_metin_adres('):sis.index('çıplak işlev sis_metin(')]
    s += next(l for l in sis.splitlines() if 'işlev sis_alan(' in l)+'\n'
    s += ''.join(govde(masa, ad) for ad in ('term_sayi_koy', 'masa_kopyala', 'masa_doldur'))
    return s+govde(oku('drivers/ekran/yazi_gri.kem'), 'yazi_gri_renk').replace('genel ', '')


def dene(w, ad, s, rc):
    p = w/(ad+'.kem')
    p.write_text(s, encoding='utf-8', newline='')
    r = subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', p], capture_output=True, text=True, timeout=45)
    if rc:
        assert r.returncode == 1 and f'HATA[çalıştır] {p} exit={rc}\n' in r.stdout, r
    else:
        assert r.returncode == 0 and 'CHATGPT_DOGRULA OK' in r.stdout, r
    print(ad, 'çıkış', rc)


def boz(w, s, ad, eski, yeni, rc):
    assert s.count(eski) == 1, eski
    dene(w, ad, s.replace(eski, yeni), rc)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='piksel218-') as td:
        w = Path(td)
        s = kod()+oku(D/'piksel.kem.in')
        dene(w, 'piksel100000', s, 0)
        boz(w, s, 'kopya', 'sis_alan(oku,i+3)', 'sis_alan(oku,i+2)', 51)
        boz(w, s, 'dolgu', 'v=v|(v<<32)', 'v=v|(v<<31)', 52)
        boz(w, s, 'karisim', '+0x80008', '+0x70007', 53)
        ortulu = oku(D/'ortulu.kem.in')
        dene(w, 'ortulu', ortulu, 0)
        boz(w, ortulu, 'acik', 'm,2,100,100', 'm,2,120,100', 3)
