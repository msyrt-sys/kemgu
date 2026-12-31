"""QEMU stdio girişine komut yaz, UART çıkışını kayıpsız dosyadan tüket."""
from bekle import bekle


class SeriAkis:
    def __init__(self, surec, cikti):
        self.surec = surec
        self.cikti = cikti
        self.kalan = b''

    def gonder(self, veri):
        self.surec.stdin.write(veri)
        self.surec.stdin.flush()

    def bekle(self, isaret, sure=60):
        veri = bytearray(self.kalan)

        def oku():
            if isaret not in veri:
                parca = self.cikti.read(8192)
                if parca:
                    veri.extend(parca)
                elif self.surec.poll() is not None:
                    raise AssertionError(('UART kapandı', isaret, veri[-1000:]))
            if len(veri) > 1024**2 and isaret not in veri:
                raise AssertionError((isaret, veri[-1000:]))
            return veri

        # Yalnız okunan yeni baytlar ilerlemedir. Uzun komutun dış tavanı sabit.
        tavan = sure if sure > 60 or not getattr(self.surec, 'kemgu_iz', None) else None
        bekle(f'UART {isaret!r}', oku, lambda v: isaret in v, sure=sure, aralik=.002,
              surec=self.surec, ilerleme=len, tavan=tavan)
        on, self.kalan = bytes(veri).split(isaret, 1)
        return on + isaret
