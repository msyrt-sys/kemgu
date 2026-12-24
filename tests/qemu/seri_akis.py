"""QEMU stdio girişine komut yaz, UART çıkışını kayıpsız dosyadan tüket."""
import time


class SeriAkis:
    def __init__(self, surec, cikti):
        self.surec = surec
        self.cikti = cikti
        self.kalan = b''

    def gonder(self, veri):
        self.surec.stdin.write(veri)
        self.surec.stdin.flush()

    def bekle(self, isaret, sure=60):
        son = time.monotonic() + sure
        veri = bytearray(self.kalan)
        while isaret not in veri:
            if len(veri) > 1024**2 or time.monotonic() >= son:
                raise AssertionError((isaret, veri[-1000:]))
            parca = self.cikti.read(8192)
            if parca:
                veri.extend(parca)
            elif self.surec.poll() is not None:
                raise AssertionError(('UART kapandı', isaret, veri[-1000:]))
            else:
                time.sleep(.002)
        on, self.kalan = bytes(veri).split(isaret, 1)
        return on + isaret
