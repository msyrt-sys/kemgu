"""İmzalı canlı sistemin uygulamalarında baskı, silme, dolu disk ve kapanış."""
import gorunum139
from contextlib import contextmanager
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from dalga36_pty_qemu import uefi_komutu
from dalga73_pxe import derle as cekirdek
from masa108 import Masa139, seri
from ovmf_gop_kipi import gop_kipi
from surec_imaj import kurulu_esp, usb_hazirla
from masa100 import ALT, ODAK, hucre
from pxe107 import konuk
from surec_elf import derle
from yuk.masa108 import RESIM
from yuk.uzun107 import komut, dogrula

BOY = (1024, 768)
ADLAR = ('Terminal 2', 'Dosyalar', 'Düzenle', 'Görüntüleyici', 'Ayarlar',
         'Hesap makinesi', 'Görev yöneticisi', 'Metin tarayıcı', 'Okuyucu',
         'Resim galerisi', 'Dosya arama', 'Saat', 'Müzik', 'Masaüstü Yardım',
         'Günlükler', 'Arşiv yöneticisi', 'Sistem Bilgisi', 'Takvim',
         'Güncelleme geçmişi', 'LLVM IR')
MENU = ('terminal dosyalar duzenle goruntuleyici ayarlar hesapla izleyici '
        'tarayici okuyucu galeri arama saat muzik yardim gunluk').split()


def hazirla(rd):
    (rd/'AYARLAR/MENU').write_text('\n'.join(MENU)+'\n', encoding='ascii')
    # İki boş 512 baytlık son kayıt, geçerli bir boş tar arşivi oluşturur.
    (rd/'BIN/A.TAR').write_bytes(bytes(1024))
    derle('build/codegen', Path('tests/qemu/baski109.kem'), rd/'BIN/BASKI.ELF')


def bos(s):
    v = komut(s, 'sistem durum')
    deger, = re.findall(rb'^SAYFA bos kullanilan tepe (\d+) \d+ \d+$', v, re.M)
    return int(deger)


def baski(m, c, i):
    s = m.s
    ad = ADLAR[i]
    # Altı ortak uygulama iskeletli pencere kullanır. Diğer başlıklar
    # küçük pencere düzenindedir, saat ve takvim sağ alta sabitlenir.
    ortak = i in (0, 1, 2, 3, 4, 6)
    x, y = gorunum139.baslik(2, *BOY) if ortak else gorunum139.yalin(2, baslik=True)
    _, sol, ust, _, boy = gorunum139.pencere(*BOY, 2)
    alt = ust+boy-24
    if i in (3, 15):
        # Başka bir dosya oluşturmadan önce tek satırı seç.
        m.ac(1)
        m.tus(336)
        m.tus(28)
        x, y = 104, 84
        if i == 3:
            x, y = gorunum139.baslik(3, *BOY)
            m.denetle('Resim', RESIM, ad)
    elif i == 18:
        m.ac(4)
        m.tus(59)
        satir = ust+64+12*16
        hucre(c, sol+8, satir, ad)
        m.fare(sol+28, satir+6)
        x, y = 104, 84
    elif i == 19:
        m.ac(2)
        m.yaz('işlev main() -> tam32 { ver 2; }')
        m.tus(31, 2)
        m.yaz('/ram/a.kem')
        m.tus(28)
        hucre(c, sol+8, alt, 'Kaydedildi', arka=ALT)
        m.tus(65, 1)
        x, y = 104, 84
    elif i == 16:
        m.fare(BOY[0]-98, BOY[1]-12)
        m.tus(28)
    elif i == 17:
        m.fare(BOY[0]-42, BOY[1]-12)
        x, y = BOY[0]-272, BOY[1]-204
    else:
        m.ac(i)
        if i == 11:
            x, y = BOY[0]-456, BOY[1]-268
    hucre(c, x, y, ad, arka=ODAK if ortak else gorunum139.PNC_ODAK)
    komut(s, 'yaz koru once')
    komut(s, 'yaz gecici sil')
    # Çekirdek biten derleyicinin temizlenmiş tek alanını sonraki aynı boy sürece saklar
    # (`uefi_hazir_birak`). Baskı onu alacağından boş sayıyı önceki turdan karşılaştır.
    once = c.bosta if i == 19 else bos(s)
    v = komut(s, '/ev/bin/baski.elf &')
    pid, = map(int, re.findall(rb'^pid=(\d+)$', v, re.M))
    if b'Baski hazir\n' not in v:
        dogrula(s.bekle(b'Baski hazir\n', sure=15))
    az = bos(s)
    assert once-az >= 1024, (ad, once, az)
    komut(s, 'sil gecici')
    if i == 3:
        komut(s, 'sil r.png')
        m.denetle('Kaynak silindi', RESIM, ad)
    if i == 15:
        komut(s, 'sil a.tar')
    if i == 19:
        komut(s, 'sil a.kem')
    sayfa = 4096 if i >= 18 else 8
    komut(s, 'df /ram', f'DF /ram {sayfa} 1 {sayfa-1} 4096\n'.encode())
    adet = 16 if i >= 18 else 7
    for j in range(adet):
        if i >= 18:
            komut(s, f'cp /ev/veri/{256-int(j == 15)}.bin f{j}')
        else:
            komut(s, f'yaz f{j} dene')
    komut(s, 'df /ram', f'DF /ram {sayfa} {sayfa} 0 4096\n'.encode())
    hata = dogrula(s.komut('yaz fazla x'))
    assert b'HATA /ram cerceve siniri\n' in hata, hata
    if i == 2:
        m.yaz('kaybolmasin')
        m.tus(31, 2)
        m.yaz('not')
        m.tus(28)
        kx, ky = gorunum139.kutu(*BOY)
        hucre(c, kx, ky, 'Belge kaydedilemedi.', arka=gorunum139.HATA, on=gorunum139.HATA_ON)
        hucre(c, kx, ky+36, 'Yer açıp Ctrl+S ile kaydedin', arka=gorunum139.HATA, on=gorunum139.HATA_ON)
        m.tus(28)
        m.tus(62, 4)
        hucre(c, kx, ky, 'Kaydetmeden kapat? E/H', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
        m.yaz('h')
        hucre(c, sol+64, ust+64, 'kaybolmasin')
    komut(s, 'cat koru', b'\nonce\n')
    for j in range(adet):
        komut(s, f'sil f{j}')
    if i == 2:
        m.tus(31, 2)
        m.yaz('not')   # Başarısız ilk kayıt adı benimsemez, yeniden sorulur.
        m.tus(28)
        hucre(c, sol+8, alt, 'Kaydedildi', arka=ALT)
        komut(s, 'cat not', b'\nkaybolmasin\n')
        komut(s, 'sil not')
    if i in (18, 19):
        m.tus(62, 4)
        hucre(c, *gorunum139.baslik(2, *BOY), 'Ayarlar' if i == 18 else 'Düzenle', arka=ODAK)
    if i in (3, 15):
        m.tus(62, 4)
        hucre(c, *gorunum139.baslik(2, *BOY), 'Dosyalar', arka=ODAK)
    m.kapat(ad)
    komut(s, f'oldur -SONLANDIR {pid}')
    komut(s, 'sil koru')
    komut(s, 'df /ram', f'DF /ram {sayfa} 0 {sayfa} 4096\n'.encode())
    son = bos(s)
    assert son-az >= 1024, (ad, once, az, son)
    c.bosta = son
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
        m = Masa139(s, *BOY)
        for i in range(18):
            if i == 3:
                komut(s, 'cp /ev/bin/renk.png r.png')
            if i == 15:
                komut(s, 'cp /ev/bin/a.tar a.tar')
            baski(m, c, i)
        komut(s, 'masa kayit kapat')
        komut(s, 'masaustu kapat')
        dogrula(s.bekle(sure=30))
        komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n')
        assert bos(s) == ilk


def kurulu(w):
    # Geçmiş için kurulu ESP ve LLVM penceresi için konuk derleyicisi gerekir.
    w.mkdir()
    cekirdek(w, 'codegen')
    programlar = {}
    for ad, kaynak in [('kemgu', 'test/kullanici/kemgu.kem'),
                        ('masaustu', 'test/kullanici/masaustu.kem'),
                        ('baski', 'tests/qemu/baski109.kem')]:
        hedef = w/(ad+'.elf')
        derle('build/codegen', Path(kaynak), hedef)
        programlar[hedef.name] = hedef.read_bytes()
    esp, _ = usb_hazirla(w, programlar, masaustu=programlar['masaustu.elf'],
                         dosyalar={f'{n}.bin': bytes(n*4096) for n in (255, 256)})
    kurulu_esp(esp)
    cmd = uefi_komutu(w, '512M')+['-nic', 'none', '-device', 'qemu-xhci,id=x',
        '-drive', f'file={esp.disk},format=raw,if=none,id=u,snapshot=on',
        '-device', 'usb-storage,bus=x.0,drive=u,bootindex=1', '-no-reboot']
    cmd[cmd.index('-vga')+1] = 'std'
    gop_kipi(w/'vars.fd', BOY)
    with seri(w, cmd, True) as (q, s):
        c = SimpleNamespace(w=w, q=q, p=None)
        q.call('cont')
        assert s.bekle(sure=120).count(b'KEMGU EFI GIRIS') == 1
        hucre(c, 32, 32, 'İlk açılış', arka=gorunum139.PNC_ODAK, on=gorunum139.BEYAZ)
        q.call('send-key', {'keys': [{'type': 'qcode', 'data': 'esc'}]})
        dogrula(s.bekle(b'MASAUSTU HAZIR 1024x768\n', sure=30))
        komut(s, 'cd /ram')
        komut(s, 'masa kayit ac', b'MASA KAYIT ACIK\n')
        m = Masa139(s, *BOY)
        baski(m, c, 18)
        baski(m, c, 19)
        komut(s, 'masa kayit kapat')
        komut(s, 'masaustu kapat')
        dogrula(s.bekle(sure=30))
        komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='h109-') as td:
        kos(Path(td).resolve())
        kurulu(Path(td).resolve()/'kurulu')
