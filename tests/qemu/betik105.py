"""İki mimaride aynı PSF, gerçek giriş, çocuk süreç ve FAT denetimleri."""
import gorunum139
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import sys

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from dalga43_arm import EK, veri_fat
from masa100 import (ACILIS, CEKIRDEK, Fat, ODAK, acilis_konsolu, baslat, boot,
                     cekirdek_derle, derle, hucre, imaj, kapat, kurulu_imaj, menu, tikla, veri_yukle)
from oturum104 import Tablet


def dosyalar(elf):
    # 900 satırdan sonra açık giriş borusunu bekle. Hızlı konuk da izleyiciden önce bitmesin.
    kaynak = {'a.ks': b'islev yazdir {\nyerel B=$1\necho dogru $B\ndon 0\n}\nayarla A=$1\neger kosul $A = iki\nyazdir $A\ndegilse\necho yanlis\nson\nkosul 2 = 3\n',
              'boz.ks': b'yaz /ev/boz.txt hayir\neger kosul 1 = 1\n'}
    for i, ad in enumerate(('bir', 'yuk', 'iki'), 1):
        kaynak[ad+'.ks'] = (f'yaz /ev/bas{i}.txt evet\n'.encode() + b'echo satir\n'*900
                            + f'echo hazir{i}\ncat\nyaz /ev/son{i}.txt hayir\n'.encode())
    return {'bin': kaynak, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}, '': {elf.name: elf.read_bytes()}}


def senaryo(c, dokun):
    def satir(s, x=104, y=128):
        hucre(c, x, y, s, satirlar=28, sure=30)

    c.input('calistir /ev/bin/a.ks iki')
    satir('dogru iki')
    satir('Çıkış 1')
    c.input('calistir /ev/bin/boz.ks')
    satir('Çıkış 2')
    if isinstance(c, Tablet):
        c.hazir()
    print('Argüman, koşul, kod ve bozuk plan OK')
    c.input('calistir /ev/bin/bir.ks')
    satir('hazir1')
    c.vurus('c', 'ctrl')
    satir('^C')
    menu(c, 'Terminal 2', 0)
    c.input('calistir /ev/bin/yuk.ks')
    satir('hazir2', 120, 160)
    c.vurus('tab', 'alt')
    hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
    c.input('cd /ev/bin')
    c.input('calistir iki.ks &')
    satir('hazir3')
    c.input('echo serbest')
    satir('serbest')
    c.vurus('f1', 'alt')
    for _ in range(6):
        c.vurus('down')
    c.vurus('ret')
    hucre(c, *gorunum139.baslik(3), 'Görev yöneticisi', arka=ODAK)
    hucre(c, *gorunum139.hucre(3, 11, 1), 'Süreç 3 ')
    dokun(c, 168, 277)
    hucre(c, *gorunum139.hucre(3, 5, 5), '>')
    c.vurus('delete')
    hucre(c, *gorunum139.kutu(1280, 800, 3), 'PID 6 sonlandırılsın mı?', on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
    c.vurus('esc')
    hucre(c, *gorunum139.hucre(3, 5, 5), '>')
    c.vurus('delete')
    hucre(c, *gorunum139.kutu(1280, 800, 3), 'PID 6 sonlandırılsın mı?', on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
    c.vurus('ret')
    hucre(c, *gorunum139.durum(3), 'Sonlandırma istendi', arka=gorunum139.ALT)
    hucre(c, *gorunum139.hucre(3, 11, 1), 'Süreç 2 ')
    c.vurus('f4', 'alt')
    hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
    satir('^C')
    c.vurus('tab', 'alt')
    hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=ODAK)
    c.vurus('c', 'ctrl')
    satir('^C', 120, 160)
    print('İki iş, iptal, izleyiciden durdurma ve Ctrl+C OK')


def disk_denetle(fat):
    fat.verify_info()
    adlar = {s.casefold() for s in fat.directory(fat.root)}
    assert 'boz.txt' not in adlar
    for i in range(1, 4):
        assert fat.get(f'/bas{i}.txt') == b'evet'
        assert f'son{i}.txt' not in adlar
    print('Kapalı FAT, üç başlangıç ve sıfır son kaydı OK')


def arm(w, veri):
    img = Path('build/kem_os.img').resolve()
    veri['bin'].update(veri.pop(''))
    with kabuk_ac(w/'vm', img, True, dosyalar=veri, ek=(*EK, '-no-reboot')) as (s, q, _):
        c = Tablet(w, s, q, img)
        s.yaz(b'baslat masaustu oturum\n')
        hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
        c.hazir()
        senaryo(c, Tablet.tikla)
        c.vurus('esc')
        s.bekle(ISTEM)
        s.komut('sonuc', b'0\n')
        assert c.bos() == 3584
    disk_denetle(veri_fat(w/'vm/disk.img'))


def x86(w, veri):
    nvme, bolum = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32*2048)
    veri_yukle(w, bolum, veri)
    with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')},
              gop_coz=(1280, 800)) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        senaryo(c, tikla)
        kapat(c, konum)
        c.shutdown()
    disk_denetle(Fat(bolum.read()))


if __name__ == '__main__':
    for ad, kos in [('aarch64', arm), ('x86_64', x86)]:
        if sys.argv[2:] and ad not in sys.argv[2:]:
            continue
        if not shutil.which('qemu-system-'+ad):
            print('ATLANDI (qemu-system-'+ad+' yok): betik105')
            continue
        with TemporaryDirectory(dir='build', prefix='b105-') as tmp:
            w = Path(tmp).resolve()
            elf = w/'masaustu.elf'
            if kos == x86:
                cekirdek_derle(w, sys.argv[1], CEKIRDEK)
            derle(sys.argv[1], Path('test/kullanici/masaustu.kem'), elf, arm=kos == arm)
            kos(w, dosyalar(elf))
