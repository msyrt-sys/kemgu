"""İki gerçek kabukta aynı komutlar. Mimari farklar yalnız belirtilen alanlarda."""
from calendar import Calendar
from hashlib import md5, sha256
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import RTC, boot
from dalga43_arm import veri_fat
from dalga32_kilavuz_indeks import konular
from dalga43_surec import CEKIRDEK, cekirdek_derle
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from smp_kahin import sayac, semboller
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole

VERI = b'ilk\nson\n'
KAYNAK = (b'hata_durdur\nayarla SIRA=$1\nislev renk {\nyerel SIRA=$1\n'
          b'echo $SIRA\ndon 7\necho devam\n}\n')
AY = '2026-07\n Pzt Sal Çar Per Cum Cmt Paz\n'+'\n'.join(
    ''.join('    ' if i == 0 else '[14]' if i == 14 else f' {i:02} ' for i in hafta)
    for hafta in Calendar().monthdayscalendar(2026, 7))

# Birinci işten önce boru kurma. ELF çocukları PID sırasını ilerletir.
OTURUM = [
    ('kimlik', 'kok 0 0'), ('isler', ''), ('ps', ''),
    ('baslat hesap uzun surekli &', 'pid=1'),
    ('oldur -DURDUR 1', '[1] durdu'),
    ('isler', '[1] hesap durdu pid=1'), ('ps', '1 durdu hesap N'),
    ('arka 1', ''), ('arka 1', 'HATA is durmuyor'),
    ('oldur -DURDUR 1', '[1] durdu'), ('oldur -SURDUR 1', ''),
    ('sonlandir %1', ''), ('isler', '[1] hesap sonlandi pid=1'),
    ('onplan %1', '[hesap pid=1 SONLANDIRILDI: sonlandir (kullanici)]'),
    ('echo $?', '143'), ('on 1', 'HATA is bulunamadi'), ('bekle 1', 'HATA pid bulunamadi'),
    ('isler', ''), ('baslat hesap uzun surekli &', 'pid=2'), ('oldur -SONLANDIR 2', ''),
    ('bekle %2', '[hesap pid=2 SONLANDIRILDI: sonlandir (kullanici)]'),
    ('sonuc', '143'), ('oldur -DURDUR 2', 'HATA pid bulunamadi'),
    ('baslat hesap uzun surekli &', 'pid=3'), ('oldur -DURDUR 3', '[3] durdu'),
    ('arka 3', ''), ('sonlandir %3', ''),
    ('onplan %3', '[hesap pid=3 SONLANDIRILDI: sonlandir (kullanici)]'),
    ('cd /ev', ''), ('pwd', '/ev'), ('mkdir /ev/yeni', ''),
    ('echo "a | b"', 'a | b'), ("echo 'a > b'", 'a > b'),
    ('echo ilk > /ev/son', ''), ('echo son >> /ev/son', ''),
    ('cat /ev/son', 'ilk\nson'), ('wc -w < /ev/son', '2'),
    ('echo bir iki uc | wc -w', '3'), ('echo tek | wc -w > /ev/say', ''),
    ('cat /ev/say', '1'), ('kopyala /ev/son /ev/iki', ''),
    ('tasi /ev/iki /ev/yeni/iki', ''), ('cat /ev/yeni/iki', 'ilk\nson'),
    ('sonuc', '0'), ('takma yankila=echo $2 $1 $#', ''),
    ('yankila bir iki', 'iki bir 2'), ('takma', 'yankila=echo $2 $1 $#'),
    ('takma takma=echo', 'HATA takma ad=komut'), ('echo $?', '1'),
    ('kaynak /ev/veri/tan.ks mavi', ''), ('echo $SIRA', 'mavi'),
    ('renk sari', 'sari'), ('echo $?', '7'), ('echo $SIRA', 'mavi'),
    ('don 9', 'HATA don yalniz islev icinde'), ('yerel S=1', 'HATA yerel yalniz islev icinde'),
    ('hata_durdur', 'HATA hata_durdur betik icinde argumansiz'),
    ('ozet sha256 /ev/son', sha256(VERI).hexdigest()+'  /ev/son'),
    ('ozet md5 /ev/son', md5(VERI).hexdigest()+'  /ev/son'),
    ('base64 kodla /ev/son /ev/kod', ''), ('base64 coz /ev/kod /ev/geri', ''),
    ('cat /ev/geri', 'ilk\nson'), ('base64 kodla /ev/son /ev/son', 'HATA kaynak ve hedef ayni'),
    ('tarih -I', '2026-07-14'), ('takvim 7 2026', AY),
    ('takvim 13 2026', 'HATA takvim ay/yil araligi'),
    ('oku AD < /ev/son', ''), ('echo $AD', 'ilk'),
    ('oku 4AD < /ev/son', 'HATA oku degisken adi'),
    ('disa SEC=b', ''), ('echo $SEC', 'b'),
    ('durum $SEC { a|b) echo secilen; *) echo yok; }', 'secilen'),
    ('durum z { a) echo yanlis; }', ''),
    ('wc /ev/yok 2> /ev/hata', ''), ('echo $?', '2'), ('cat /ev/hata', 'HATA wc dosya'),
    ('wc /ev/yok > /ev/hata2 2>&1', ''), ('cat /ev/hata2', 'HATA wc dosya'),
    ('echo normal 2> /ev/bos', 'normal'), ('oku AD < /ev/bos', 'HATA oku girdi sonu'),
    ('yardim pwd', 'pwd çalışma dizinini gösterir.'),
    ('yardim bilinmeyen102', 'HATA yardim konusu bulunamadi'),
    ('kilavuz konular', '\n'.join(ad+' '+baslik for ad, baslik, _ in konular())),
    ('klavye tr-f', ''), ('duzen tr-q', ''), ('duzen x', 'HATA duzen tr-q|tr-f|us'), ('temizle', '')
]


def oturum(komut, uzanti):
    satirlar = []
    for s, hedef in OTURUM:
        b = komut(s)
        print(s, b, flush=True)
        if s in ('isler', 'ps', 'onplan %1', 'bekle %2', 'onplan %3') and hedef:
            assert b.count(b'hesap.'+uzanti) == 1, (s, b)
            b = b.replace(b'hesap.'+uzanti, b'hesap')
        if s == 'ps' and hedef:
            # İki gerçek ELF aynı sayıda zaman dilimi kullanmak zorunda değildir.
            assert re.fullmatch(rb'1 durdu hesap [0-9]+\n', b), b
            b = b.rsplit(b' ', 1)[0]+b' N\n'
        assert b == ((hedef+'\n').encode() if hedef else b''), (s, b, hedef)
        satirlar.append(b.splitlines(keepends=True))
    return satirlar


def arm_elfleri(w, derleyici):
    programlar = {}
    for ad in ('echo', 'wc', 'hesap'):
        elf = w/f'arm-{ad}.elf'
        derle(derleyici, Path(f'test/kullanici/{ad}.kem'), elf, arm=True)
        programlar[ad+'.elf'] = elf.read_bytes()
    return programlar


def arm(w, imaj, n, programlar):
    disk = {'bin': programlar, 'veri': {'tan.ks': KAYNAK}}
    ek = ('-smp', str(n), '-no-reboot', '-rtc', f'base={RTC.isoformat()},clock=vm')
    with kabuk_ac(w, imaj, dosyalar=disk, ek=ek) as (c, q, _):
        sim = semboller(imaj.with_suffix('.elf'))
        assert len(q.call('query-cpus-fast')) == sayac(q, w, sim['kas_adet']) == n
        sonuc = oturum(c.komut, b'elf')
    fat = veri_fat(w/'disk.img')
    fat.verify_info()
    assert fat.get('/son') == fat.get('/yeni/iki') == b'ilk\nson\n'
    assert fat.get('/geri') == VERI
    assert fat.get('/hata') == fat.get('/hata2') == b'HATA wc dosya\n'
    assert fat.get('/bos') == b''
    assert fat.get('/say') == b'1\n' and 'iki' not in fat.directory(fat.root)
    return sonuc


def x86(w, programlar, n):
    usb, nvme, sata = imajlar(w, programlar, dosyalar={'tan.ks': KAYNAK})
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'none'), smp=n) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        assert len(q.call('query-cpus-fast')) == sayac(q, w, semboller(w/'k.elf')['smp_cevrimici'], 4) == n
        with ser.open('rb') as f:
            f.seek(0, 2)
            seri = SeriAkis(p, f)

            def gonder(s):
                ham = seri_komut(seri, s)
                assert ham.startswith(b'\n') and ham.endswith(b'KABUK_HAZIR\n'), (s, ham)
                veri = ham[1:-len(b'KABUK_HAZIR\n')]
                # SMP'de ek işlemci duraklama bildirimini istemden sonra yayımlayabilir.
                if s.startswith('oldur -DURDUR ') and not veri:
                    veri = seri.bekle(f'[{s.split()[-1]}] durdu\n'.encode(), 10)
                return veri

            sonuc = oturum(gonder, b'elf')
        c.expected = c.output()
        c.shutdown()
    return sonuc


def kos(w, derleyici):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    programlar = {}
    for ad in ('echo', 'wc', 'hesap'):
        elf = w/f'{ad}.elf'
        derle(derleyici, Path(f'test/kullanici/{ad}.kem'), elf)
        programlar[elf.name] = elf.read_bytes()
    arm_programlar = arm_elfleri(w, derleyici)
    for n in (2, 4):
        a = arm(w/f'arm{n}', Path('build/kem_os.img').resolve(), n, arm_programlar)
        x = x86(w, programlar, n)
        assert a == x and len(x) == len(OTURUM)
        print(n, 'CPU', len(x), 'komut', sum(map(len, x)), 'satır ARM64/x86 OK')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='k102-') as td:
        kos(Path(td).resolve(), sys.argv[1])
