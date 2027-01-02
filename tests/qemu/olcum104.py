"""Seri Enter → canlı PID → ilk başlık. İki süre de konak saatinden okunur."""
import gorunum139 as gor
from pathlib import Path
import shutil
import sys
from statistics import median
from tempfile import TemporaryDirectory
from time import monotonic_ns

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga43_arm import EK
from dalga43_profil import surec_sayfalari
from masa100 import ODAK, CEKIRDEK, boot, cekirdek_derle, derle, hucre, SurecConsole, SeriAkis
from oturum104 import Tablet
from kabuk100 import seri_komut
from smp_kahin import bellek, sayac
from surec_imaj import imajlar

KOMUT = b'baslat masaustu oturum'
ADET = 20


def olc(c, gonder, canli, bos, kapat):
    satirlar = []
    for i in range(ADET):
        gonder(KOMUT)
        once = bos()
        assert not canli()
        bas = monotonic_ns()
        gonder(b'\r')
        bekle('Yayımlanmış süreç', canli, aralik=.001, surec=c.p)
        pid = monotonic_ns()
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)
        pencere = monotonic_ns()
        adet = once-bos()
        assert adet > 0, adet
        kapat()
        assert not canli() and once == bos(), (i, once, bos())
        satir = ((pid-bas)/1e6, adet, (pencere-bas)/1e6)
        print('Örnek', i+1, *satir, flush=True)
        satirlar.append(satir)
    return satirlar


def arm(w, elf, *, cpu=None, gozle=None):
    img = Path('build/kem_os.img').resolve()
    ek = (*EK, '-no-reboot')
    if cpu is not None:
        ek += ('-smp', str(cpu))
    with kabuk_ac(w/'vm', img, True, dosyalar={'bin': elf}, ek=ek) as (s, q, _):
        if cpu is not None:
            assert len(q.call('query-cpus-fast')) == cpu
        # Fiziksel çerçeve havuzu ilk ELF ile kuruluyor.
        s.komut('baslat echo hazir', b'hazir\n')
        c = Tablet(w, s, q, img)
        assert c.bos() == 3584

        def canli():
            tablo = sayac(q, w, c.sim['ael_isler'])
            return tablo and any(bellek(q, w, tablo, 64))

        def gonder(b):
            if b == KOMUT:
                s.yaz(b)
                s.bekle(b)
            else:
                s.yaz(b'\n')

        def kapat():
            # Başlık süresi kaydedildi. İlk çizim sürerken Esc yollama.
            c.hazir()
            if gozle:
                gozle(c)
            c.vurus('esc')
            s.bekle(ISTEM)
            s.komut('sonuc', b'0\n')

        return olc(c, gonder, canli, c.bos, kapat)


def x86(w, elf, gozle=None):
    usb, nvme, sata = imajlar(w, elf)
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'none'), gop_coz=(1280, 800), smp=1) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        with ser.open('rb') as f:
            f.seek(0, 2)
            seri = SeriAkis(p, f)
            assert b'hazir\n[echo.elf' in seri_komut(seri, 'baslat echo hazir')

            def gonder(b):
                if b == KOMUT:
                    for i, tus in enumerate(b, 1):
                        seri.gonder(bytes([tus]))
                        seri.bekle(b'> '+b[:i], 5)
                else:
                    seri.gonder(b)

            def kapat():
                if gozle:
                    gozle(c)
                c.vurus('esc')
                b = seri.bekle(b'KABUK_HAZIR\n', 10)
                assert b' cikis=0]' in b, b

            satirlar = olc(c, gonder, lambda: any(surec_sayfalari(c)), c.bos_cerceve, kapat)
            c.expected = c.output()
            c.shutdown()
            return satirlar


def kos(derleyici):
    for ad, dene in (('aarch64', arm), ('x86_64', x86)):
        if not shutil.which('qemu-system-'+ad):
            print('ATLANDI (qemu-system-'+ad+' yok): olcum104')
            continue
        with TemporaryDirectory(dir='build', prefix='o104-') as td:
            w = Path(td).resolve()
            if dene == x86:
                cekirdek_derle(w, derleyici, CEKIRDEK)
            elf = w/'masaustu.elf'
            derle(derleyici, Path('test/kullanici/masaustu.kem'), elf, arm=dene == arm)
            echo = w/'echo.elf'
            derle(derleyici, Path('test/kullanici/echo.kem'), echo, arm=dene == arm)
            sonuc = dene(w, {p.name: p.read_bytes() for p in (elf, echo)})
            assert len(sonuc) == ADET
            for etiket, sutun in zip(('PID ms', 'çerçeve', 'ilk pencere ms'), zip(*sonuc)):
                print(ad, etiket, 'n', len(sutun), 'ortanca', median(sutun), 'en kötü', max(sutun))


if __name__ == '__main__':
    kos(sys.argv[1])
