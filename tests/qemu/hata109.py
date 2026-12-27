"""İmzalı canlı sistemin uygulamalarında baskı, silme, dolu disk ve kapanış."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from masa108 import seri
from masa100 import ALT, ODAK, hucre
from pxe107 import konuk
from surec_elf import derle
from yuk.masa108 import Masa, RESIM
from yuk.uzun107 import komut, dogrula, alan

BOY = (1024, 768)
ADLAR = ('Terminal 2', 'Dosyalar', 'Düzenle', 'Görüntüleyici', 'Ayarlar',
         'Hesap makinesi', 'Görev yöneticisi')


def hazirla(rd):
    derle('build/codegen', Path('tests/qemu/baski109.kem'), rd/'BIN/BASKI.ELF')


def bos(s):
    return alan(komut(s, 'sistem durum'), rb'^SAYFA bos kullanilan tepe (\d+) \d+ \d+$')[0]


def baski(m, c, i):
    s = m.s
    ad = ADLAR[i]
    komut(s, 'yaz koru once')
    komut(s, 'yaz gecici sil')
    if i == 3:
        # İlk satırı gerçek bir PNG olan dizinden görüntüleyiciyi aç.
        m.ac(1)
        m.tus(336)
        m.tus(28)
        m.denetle('Resim', RESIM, ad)
    else:
        m.ac(i)
        hucre(c, 88, 76, ad, arka=ODAK)
    once = bos(s)
    v = komut(s, 'baslat baski &')
    pid, = alan(v, rb'^pid=(\d+)$')
    if b'Baski hazir\n' not in v:
        dogrula(s.bekle(b'Baski hazir\n', sure=15))
    az = bos(s)
    assert once-az >= 1024, (ad, once, az)
    komut(s, 'sil gecici')
    if i == 3:
        komut(s, 'sil r.png')
        m.denetle('Kaynak silindi', RESIM, ad)
    komut(s, 'df /ram', b'DF /ram 8 1 7 4096\n')
    for j in range(7):
        komut(s, f'yaz f{j} dene')
    komut(s, 'df /ram', b'DF /ram 8 8 0 4096\n')
    hata = dogrula(s.komut('yaz fazla x'))
    assert b'HATA /ram cerceve siniri\n' in hata, hata
    if i == 2:
        m.yaz('kaybolmasin')
        m.tus(31, 2)
        m.yaz('not')
        m.tus(28)
        hucre(c, 88, 212, 'Yer açıp Ctrl+S ile kaydedin', arka=ALT)
        m.tus(62, 4)
        hucre(c, 88, 212, 'Kaydetmeden kapat? E/H', arka=ALT)
        m.yaz('h')
        hucre(c, 88, 100, 'kaybolmasin')
    komut(s, 'cat koru', b'\nonce\n')
    for j in range(7):
        komut(s, f'sil f{j}')
    if i == 2:
        m.tus(31, 2)
        hucre(c, 88, 212, 'Kaydedildi', arka=ALT)
        komut(s, 'cat not', b'\nkaybolmasin\n')
        komut(s, 'sil not')
    if i == 3:
        m.tus(62, 4)
        hucre(c, 88, 76, 'Dosyalar', arka=ODAK)
    m.kapat(ad)
    komut(s, f'oldur -SONLANDIR {pid}')
    komut(s, 'sil koru')
    komut(s, 'df /ram', b'DF /ram 8 0 8 4096\n')
    son = bos(s)
    assert son-az >= 1024, (ad, once, az, son)
    print(ad, 'boş çerçeve', once, az, son, flush=True)


def kos(w):
    c = SimpleNamespace(w=w, p=None)

    @contextmanager
    def ac(*args):
        with seri(*args) as (q, s):
            c.q = q
            yield q, s

    with konuk(w/'vm', kip=BOY, oturum_ac=ac, ekle=hazirla) as (s, _):
        komut(s, 'cd /ram')
        ilk = bos(s)
        komut(s, 'masaustu ac')
        dogrula(s.bekle(b'MASAUSTU HAZIR 1024x768\n', sure=45))
        komut(s, 'masa kayit ac', b'MASA KAYIT ACIK\n')
        m = Masa(s, *BOY)
        for i in range(len(ADLAR)):
            if i == 3:
                komut(s, 'cp /ev/bin/renk.png r.png')
            baski(m, c, i)
        komut(s, 'masa kayit kapat')
        komut(s, 'masaustu kapat')
        dogrula(s.bekle(sure=30))
        komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n')
        assert bos(s) == ilk


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='h109-') as td:
        kos(Path(td).resolve())
