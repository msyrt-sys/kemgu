"""Tırnaklı özel simgeleri hem iç komutta hem gerçek yönlendirmede sına."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def seri_komut(seri, satir, isaret=b''):
    ham = satir.encode()
    for i, b in enumerate(ham, 1):
        seri.gonder(bytes([b]))
        seri.bekle(b'> '+ham[:i], 5)
    seri.gonder(b'\r')
    # Kapanışta komutun ve biten sürecin ayrı istemleri olabilir.
    ilk = seri.bekle(isaret, 20) if isaret else b''
    return ilk+seri.bekle(b'KABUK_HAZIR\n', 20)


def tablo(seri):
    def dene(s, beklenen):
        sonuc = seri_komut(seri, s)
        assert sonuc == ('\n'+beklenen+'KABUK_HAZIR\n').encode(), (s, sonuc)

    dene('echo once', 'once\n')
    n = 0
    for tirnak in ('"', "'"):
        for simge in ('->', '>', '>>', '<', '|', '2>', '2>&1', '||', '&&', ';'):
            icerik = 'a '+simge+' b'
            komut = 'echo '+tirnak+icerik+tirnak
            dene(komut, icerik+'\n')
            dene(komut+' > /ram/son', '')
            dene('cat /ram/son', icerik+'\n')
            n += 1
    dene('echo son >> /ram/son', '')
    dene('cat /ram/son', 'a ; b\nson\n')
    print('Tırnak × simge OK', n, flush=True)


def kos(w, derleyici, kaynak=CEKIRDEK):
    cekirdek_derle(w, derleyici, kaynak)
    derle(derleyici, Path('test/kullanici/echo.kem'), w/'echo.elf')
    usb, nvme, sata = imajlar(w, {'echo.elf': (w/'echo.elf').read_bytes()})
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        with ser.open('rb') as f:
            f.seek(0, 2)
            tablo(SeriAkis(p, f))
        c.expected = c.output()
        c.shutdown()


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='k100-') as tmp:
        kos(Path(tmp).resolve(), sys.argv[1])
