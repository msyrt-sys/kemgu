"""Kesilen seri oturumu yeniden eşle. Yanıtı kaybolan komutu körlemesine tekrarlama."""
from contextlib import contextmanager, suppress
import json
import secrets
from time import monotonic, sleep

try:
    import termios
except ModuleNotFoundError:   # Windows: yalnız modül yüklenir
    termios = None

from masaustu_oyna import baglan as seri_ac
from yuk.kabul_turu import dogrula


class Kopma(Exception):
    """Kabuk yeniden eşlendi. Çağıran, yarım kalan işlemi uzlaştırır."""


class Hat:
    def __init__(self, yol, gunluk):
        self.yol = yol
        self.gunluk = gunluk
        self.kapsam = None
        self.kopma = 0

    def ac(self):
        kapsam = seri_ac(self.yol, self.gunluk)
        self.seri = kapsam.__enter__()
        self.kapsam = kapsam

    def kapat(self):
        if self.kapsam:
            with suppress(OSError, termios.error):
                self.kapsam.__exit__(None, None, None)
            self.kapsam = None

    def kaydet(self, olay):
        satir = json.dumps(dict(olay=olay, sayi=self.kopma, sn=monotonic()))
        print(satir, file=self.gunluk, flush=True)
        print(satir, flush=True)

    def yenile(self):
        self.kopma += 1
        self.kaydet('seri koptu')
        dogrula(bytes(self.seri.bekleyen))
        son = monotonic()+30
        im = 'h108'+secrets.token_hex(5)
        while monotonic() < son:
            self.kapat()
            sleep(.25)
            try:
                self.ac()
                # Yarım kalmış düzenleme satırını sil. Eski istemler onay sayılmaz.
                self.seri.gonder(b'\x15\r' + b'echo '+im.encode()+b'\r')
                dogrula(self.seri.bekle(b'\n'+im.encode()+b'\n', sure=5))
                dogrula(self.seri.bekle(sure=3))
                self.kaydet('seri bağlandı')
                return
            except (EOFError, OSError, termios.error):
                dogrula(bytes(self.seri.bekleyen))
        raise TimeoutError('Seri hat 30 saniyede eşlenmedi')

    def aktar(self, ad, *args, **kwargs):
        try:
            return getattr(self.seri, ad)(*args, **kwargs)
        except TimeoutError:
            raise
        except (OSError, EOFError, termios.error) as hata:
            self.yenile()
            raise Kopma from hata

    def komut(self, *args, **kwargs):
        return self.aktar('komut', *args, **kwargs)

    def bekle(self, *args, **kwargs):
        return self.aktar('bekle', *args, **kwargs)


@contextmanager
def baglan(yol, gunluk):
    hat = Hat(yol, gunluk)
    try:
        hat.ac()
        yield hat
    finally:
        hat.kapat()
