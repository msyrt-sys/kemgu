"""H5. /ev FAT bölümünde gerçek okuyucuların hata, çıkış ve kaynak denetimi."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip
import re
import shutil
import struct
import tarfile
import zipfile
import zlib

if __name__ == '__main__' and not (shutil.which('qemu-system-x86_64') and Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists()):
    print('ATLANDI (QEMU veya OVMF yok): bozuk86')
    raise SystemExit(0)

from bekle import bekle
from dalga29_bmp_kahin import bmp
from dalga36_pty_qemu import uefi_komutu
from dalga42_masaustu_kahin import duvar_ornekleri
from dalga58_pxe import derle
from dalga75 import Bellek
from masa_soket import oturum
from omur86 import olc, denetle
from surec_elf import derle as elf
from surec_imaj import usb_hazirla


def degistir(b, i, veri):
    assert 0 <= i <= len(b)-len(veri) and b[i:i+len(veri)] != veri
    return b[:i]+veri+b[i+len(veri):]


def ornekler():
    # Biçim, okuyucu, sağlam örnek, kesik, imza ve boyut. Sıfır bayt ortak.
    g = 'calistir /ev/bin/goster.elf'
    (_, png, _), (_, jpg, _), _ = duvar_ornekleri()
    buyuk = degistir(png, 16, b'\x7f\xff\xff\xff')
    buyuk = degistir(buyuk, 29, struct.pack('>I', zlib.crc32(buyuk[12:29])))
    yield 'png', g, png, png[:24], b'X'+png[1:], buyuk
    yield 'jpg', g, jpg, jpg[:77], b'X'+jpg[1:], degistir(jpg, jpg.index(b'\xff\xc0')+7, b'\xff\xff')
    gif = bytes.fromhex('47494638396101000100800000000000ffffff2c00000000010001000002024401003b')
    yield 'gif', g, gif, gif[:25], b'X'+gif[1:], degistir(gif, 6, b'\xff\xff')
    b = bmp(2, 2, 24, False)
    yield 'bmp', g, b, b[:-1], b'X'+b[1:], degistir(b, 18, b'\xff\xff\xff\x7f')

    # İki sıfır bayt, tek sessiz PCM çerçevesi. Konukta ses aygıtı yok.
    w = struct.pack('<4sI8sIHHIIHH4sIh', b'RIFF', 38, b'WAVEfmt ', 16, 1, 1, 8000, 16000, 2, 16, b'data', 2, 0)
    yield 'wav', 'cal', w, w[:-1], b'X'+w[1:], degistir(w, 40, b'\xff'*4)

    for ad, kip in [('txt', '--metin'), ('html', '--html')]:
        yazi = 'Çığ \ufffd\n'.encode()
        if ad == 'html':
            yazi = b'<p>'+yazi+b'</p>'
        yield ad, g+' '+kip, yazi, yazi+b'\xe2\x82', b'\0'+yazi, b'a'*65537
    yield 'csv', 'calistir /ev/bin/tablo.elf', b'a,b\n1,2\n', b'a,"b', b'a"b,c\n', b'a'*65537
    yield 'cfg', 'ayarlar denetle', b'klavye=tr-q\n', b'klavye=tr-', b'!ayar\n', b'a'*1025
    ot = b'KEMOT41\n0\n/ev\n/ev\n/ev\n/ev\n'
    yield 'dat', 'ayarlar denetle', ot, ot[:-1], b'X'+ot[1:], ot[:-4]+b'a'*1025+b'\n'

    a = 'arsiv liste'
    buf = BytesIO()
    with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as t:
        u = tarfile.TarInfo('a.txt')
        u.size = 2
        t.addfile(u, BytesIO(b'ok'))
    tar = buf.getvalue()[:2048]
    b = degistir(tar, 124, b'77777777777\0')
    b = degistir(b, 148, b' '*8)
    b = degistir(b, 148, b'%06o\0 ' % sum(b[:512]))
    yield 'tar', a, tar, tar[:1536], degistir(tar, 257, b'X'), b
    for ad, komut, veri in [('tar.gz', a, tar), ('gz', 'gzip_ac', b'ok')]:
        gz = gzip.compress(veri, mtime=0)
        yield ad, komut, gz, gz[:-1], b'X'+gz[1:], gz[:-4]+b'\xff'*4
    buf = BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr(zipfile.ZipInfo('a.txt'), b'ok')
    b = buf.getvalue()
    yield 'zip', a, b, b[:-1], b'X'+b[1:], degistir(b, b.index(b'PK\x01\x02')+24, b'\xff'*4)


def goruntu(s, m, komut, tuslar=("q",)):
    # Çıkış tuşundan önce uygulama olay beklemeye geçmeli (KXS_TUS_BEKLIYOR).
    def bekliyor():
        tablo = m.oku(m.adres['kdl_dilim_tablo'], 272*8)
        return any(struct.unpack_from('<Q', tablo, i+160)[0] == 7 for i in range(0, len(tablo), 272))
    s.gonder(komut.encode()+b'\r')
    bekle(komut, bekliyor, sure=15)
    m.q.call('send-key', {'keys': [{'type': 'qcode', 'data': k} for k in tuslar]})
    return s.bekle(sure=15)


def cikti(veri):
    # Seri düzenleyici ANSI ile giriş satırını tekrarlar. İlk LF'den
    # itibaren yanıtın tamamını, boş satırları da koruyarak karşılaştır.
    _, ayrac, yanit = veri.partition(b'\n')
    assert ayrac and yanit.endswith(b'KABUK_HAZIR\n'), veri[-240:]
    return yanit.removesuffix(b'KABUK_HAZIR\n').decode('utf-8')


def sinama(s, m, ad, cmd, kod, mesaj):
    iyi = ad.startswith('iyi.')
    if iyi and 'goster.elf' in cmd:
        veri = goruntu(s, m, cmd)
    else:
        veri = s.komut(cmd, sure=15)
    gelen = cikti(veri)
    if cmd.startswith('calistir '):
        elf = Path(cmd.split()[1]).name
        es = re.search(r'\['+re.escape(elf)+r' pid=[1-9]\d* cikis='+str(kod)+r'\]\n\Z', gelen)
        assert es, (ad, gelen[-240:])
        gelen = gelen[:es.start()]
    assert gelen == mesaj, (ad, gelen[-240:], mesaj)
    assert cikti(s.komut('echo $?')) == f'{kod}\n', ad
    if ad == 'iyi.gz':
        assert cikti(s.komut('cat /ev/veri/iyi')) == 'ok\n'
    o = olc(s, m)
    print('H5', ad, kod, o.net, o.kalici, o.bos, o.fd, flush=True)
    return o


def beklentiler():
    satirlar = Path('docs/drivers/codex86_bozuk.tsv').read_text(encoding='utf-8').splitlines()
    tablo = {}
    for satir in satirlar[1:]:
        ad, kod, *iletiler = satir.split('\t')
        assert ad not in tablo and kod in ('1', '2') and len(iletiler) == 4 and all(iletiler)
        tablo[ad] = int(kod), iletiler
    return tablo


@contextmanager
def ev_oturumu(w, programlar, dosyalar):
    usb = usb_hazirla(w, programlar, ic_acilis=True, dosyalar=dosyalar)
    cmd = uefi_komutu(w, '512M')+['-drive', f'file={usb[0].disk},if=none,id=d0,format=raw',
        '-device', 'ide-hd,drive=d0,bus=ide.0,bootindex=1', '-device', 'qemu-xhci,id=x',
        '-device', 'usb-kbd,bus=x.0', '-nic', 'none', '-no-reboot']
    cmd[cmd.index('-vga')+1] = 'std'
    with oturum(w, cmd, False) as (q, s):
        q.call('cont')
        s.bekle(sure=120)
        m = Bellek(w, q)
        assert b'\n/ev\n' in s.komut('pwd')
        yield s, m


def calistir(w):
    programlar = {ad+'.elf': (w/(ad+'.elf')).read_bytes() for ad in ('goster', 'tablo')}
    dosyalar = {}
    komutlar = {}
    for uzanti, komut, iyi, kesik, imza, boy in ornekler():
        for tur, veri in zip(('iyi', 'kesik', 'bos', 'imza', 'boy'), (iyi, kesik, b'', imza, boy)):
            ad = tur+'.'+uzanti
            dosyalar[ad] = veri
            komutlar[ad] = komut+' /ev/veri/'+ad
    with ev_oturumu(w, programlar, dosyalar) as (s, m):
        tablo = beklentiler()
        # Sağlam WAV çözüldükten sonra aygıtsız konuğun donanım hatası beklenir.
        saglam = {'wav': 'HATA AC97 bulunamadi\n', 'csv': 'a | b\n1 | 2\n',
                  'cfg': 'AYAR GECERLI\n', 'dat': 'AYAR GECERLI\n',
                  **dict.fromkeys(('tar', 'zip', 'tar.gz'), 'dosya 2 a.txt\n')}
        assert len(komutlar) == 5*len(tablo) == 70
        # İlk süreçte açılan sabit çekirdek tablolarını ölçümden önce hazırla.
        sinama(s, m, 'iyi.csv', komutlar['iyi.csv'], 0, saglam['csv'])
        taban = olc(s, m)
        for uzanti, (kod, iletiler) in tablo.items():
            ad = 'iyi.'+uzanti
            o = sinama(s, m, ad, komutlar[ad], int(uzanti == 'wav'), saglam.get(uzanti, ''))
            denetle(ad, taban, o)
            for tur, ileti in zip(('kesik', 'bos', 'imza', 'boy'), iletiler):
                ad = tur+'.'+uzanti
                o = sinama(s, m, ad, komutlar[ad], kod, ileti+'\n')
                denetle(ad, taban, o)
        assert cikti(s.komut('echo canli')) == 'canli\n'
        print('H5 /ev 14 sağlam örnek, 56 ret, kaynak farkı sıfır')


def derleme(w):
    with ThreadPoolExecutor(3) as havuz:
        isler = [havuz.submit(derle, w, 'codegen')]
        for ad in ('goster', 'tablo'):
            isler.append(havuz.submit(elf, 'build/codegen', Path('test/kullanici')/(ad+'.kem'), w/(ad+'.elf')))
        for sonuc in isler:
            sonuc.result()


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='dosya86-') as tmp:
        w = Path(tmp).resolve()
        derleme(w)
        calistir(w)
