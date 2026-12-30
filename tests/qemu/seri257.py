"""QEMU seri soketinde kabuğun her yeniden çizimini onay olarak kullan."""
from select import select
import socket

from bekle import bekle, konuk_izle


class YankiliHat:
    def __init__(self, hat, surec, komut):
        self.hat, self.surec = hat, surec
        # Kopma sonrası Hat.seri değişir. Eski tamponu izleme.
        konuk_izle(surec, komut, lambda _: len(hat.seri.bekleyen))

    @property
    def seri(self):
        return self.hat.seri

    @property
    def kopma(self):
        return self.hat.kopma

    def bekle(self, isaret=b'KABUK_HAZIR\n', sure=60):
        def oku():
            try:
                # Kısa select zaman aşımı tampondaki parçalı işareti korur.
                return self.hat.bekle(isaret, sure=min(.2, sure))
            except TimeoutError:
                return None

        return bekle(f'UART {isaret!r}', oku, surec=self.surec, aralik=0, sure=sure,
                     tavan=sure if sure > 60 else None)

    def komut(self, metin, sure=60):
        if not metin or not metin.isprintable():
            raise ValueError('Tek bir görünür komut satırı gerekli')
        veri = bytearray()
        onek = b'\r\x1b[2K> '
        # Sokette önceden bulunan cevap Python tamponunda başlamış
        # olabilir. Özetleri tüketmeden ikisini tek akış olarak denetle.
        fd = self.seri.fd
        if select([fd], [], [], 0)[0]:
            with socket.fromfd(fd, socket.AF_UNIX, socket.SOCK_STREAM) as bag:
                kuyruk = bag.recv(8 * 1024 * 1024, socket.MSG_PEEK)
            if onek in self.seri.bekleyen + kuyruk:
                raise AssertionError('Gönderimden önce sokette beklenmeyen komut yankısı')
        for harf in metin:
            # Bir önceki istem, arka plan çıktısı veya tek bir aynı harf
            # onay değildir. Enter kayıp bir komutu çalıştırmamalı.
            if b'\r\x1b[2K> ' in self.seri.bekleyen:
                raise AssertionError('Gönderimden önce beklenmeyen komut yankısı')
            kod = harf.encode()
            self.hat.aktar('gonder', kod)
            onek += kod
            veri.extend(self.bekle(onek, min(5, sure)))
        self.hat.aktar('gonder', b'\r')
        # İlk pencerenin özetleri yankıdan önce gelebilir. Tüm akışı koru.
        return bytes(veri) + self.bekle(sure=sure)
