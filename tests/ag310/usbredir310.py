"""usbredir üzerinden tek CDC ECM aygıtı: süzgeci uygular, istenen uçta aktarım hatası üretir."""
import socket
import struct
import threading
import time

from ag_es import ES_IP, ES_MAC, KONUK_IP, EthernetEs

MAC = bytes.fromhex('0254001703a0')
GIRIS, CIKIS, BILDIRIM = 0x82, 0x02, 0x81
IOERROR, STALL = 3, 4


def tanim(tur, *veri):
    return bytes([2+len(veri), tur, *veri])


def dizge(s):
    b = s.encode('utf-16-le')
    return bytes([2+len(b), 3])+b


AYGIT = struct.pack('<BBHBBBBHHHBBBB', 18, 1, 0x200, 2, 0, 0, 64, 0x0525, 0xa4a1, 0x100, 0, 0, 1, 1)
GOVDE = b''.join((
    tanim(4, 0, 0, 1, 2, 6, 0, 0), tanim(36, 0, 16, 1), tanim(36, 6, 0, 1),
    tanim(36, 15, 1, 0, 0, 0, 0, 1514 & 255, 1514 >> 8, 0, 0, 0), tanim(5, BILDIRIM, 3, 16, 0, 5),
    tanim(4, 1, 0, 0, 10, 0, 0, 0), tanim(4, 1, 1, 2, 10, 0, 0, 0),
    tanim(5, CIKIS, 2, 0, 2, 0), tanim(5, GIRIS, 2, 0, 2, 0)))
YAPI = struct.pack('<BBHBBBBB', 9, 2, 9+len(GOVDE), 2, 1, 0, 0x80, 50)+GOVDE


class EcmAygit(threading.Thread):
    def __init__(self, yol):
        super().__init__(daemon=True)
        self.dinle = socket.socket(socket.AF_UNIX)
        self.dinle.bind(str(yol))
        self.dinle.listen(1)
        self.kilit = threading.RLock()
        self.suzgec = 0
        self.suzgecler = []
        self.kurulum = 0
        self.alinan = []
        self.kuyruk = []
        self.bekleyen = []
        self.ariza = {}
        self.durmus = {}
        self.ariza_sayisi = 0
        self.alt = 0
        self.dinliyor = False
        self.hata = None
        self.bitti = False
        self.es = EthernetEs.__new__(EthernetEs)
        self.es.ip, self.es.mac, self.es.yanki_portu = ES_IP, ES_MAC, 9000

    # --- hat yönü: konuğa çerçeve. Aygıt süzgeci çoklu yayını ayrıca ister. ---
    def gonder(self, ham):
        with self.kilit:
            hedef = ham[:6]
            bit = 8 if hedef == b'\xff'*6 else 2 if hedef[0] & 1 else 4
            if self.suzgec & bit and (hedef[0] & 1 or hedef == MAC):
                self.kuyruk.append(ham)
                self.besle()

    def boz(self, uc, durum, adet=1):
        """Sıradaki `adet` aktarım bu durumla biter. STALL, CLEAR_FEATURE ya da sıfırlamaya dek sürer."""
        with self.kilit:
            self.ariza[uc] = [durum, adet]
            if uc == BILDIRIM and self.dinliyor:
                self.ariza_bak(uc)
                self.dinliyor = False
                self.yolla(17, 0, bytes([durum, uc]))
            self.besle()

    def ariza_bak(self, uc):
        if uc in self.durmus:
            return self.durmus[uc]
        if uc not in self.ariza:
            return 0
        durum = self.ariza[uc][0]
        self.ariza[uc][1] -= 1
        if not self.ariza[uc][1]:
            del self.ariza[uc]
        self.ariza_sayisi += 1
        if durum == STALL:
            self.durmus[uc] = STALL
        return durum

    def besle(self):
        while self.bekleyen:
            durum = self.ariza_bak(GIRIS) if GIRIS in self.ariza or GIRIS in self.durmus else 0
            if not durum and not self.kuyruk:
                return
            kimlik, boy = self.bekleyen.pop(0)
            veri = b'' if durum else self.kuyruk.pop(0)
            assert len(veri) <= boy
            self.yolla(101, kimlik, struct.pack('<BBHIH', GIRIS, durum, len(veri), 0, 0)+veri)

    # --- usbredir 0.7 ---
    def yolla(self, tur, kimlik, veri):
        # El sıkışmadan sonra iletiler 64 bit kimlik taşır.
        self.hat.sendall(struct.pack('<IIQ' if tur else '<III', tur, len(veri), kimlik)+veri)

    def tam(self, n):
        b = b''
        while len(b) < n:
            p = self.hat.recv(n-len(b))
            if not p:
                raise EOFError
            b += p
        return b

    def uclar(self):
        tur, aralik, arayuz, boy = [255]*32, [0]*32, [0]*32, [0]*32
        for adres, t, i, mps in ((0, 0, 0, 64), (0x80, 0, 0, 64), (BILDIRIM, 3, 0, 16)):
            k = (adres & 0x80) >> 3 | adres & 15
            tur[k], arayuz[k], boy[k], aralik[k] = t, i, mps, 5 if t == 3 else 0
        if self.alt:
            for adres in (CIKIS, GIRIS):
                k = (adres & 0x80) >> 3 | adres & 15
                tur[k], arayuz[k], boy[k] = 2, 1, 512
        self.yolla(5, 0, bytes(tur+aralik+arayuz)+struct.pack('<32H', *boy))
        bos = bytes(30)
        self.yolla(4, 0, struct.pack('<I', 2)+bytes([0, 1])+bos+bytes([2, 10])+bos+bytes([6, 0])+bos+bytes(32))

    def sifirla(self):
        self.alt = 0
        self.suzgec = 0
        self.durmus.clear()
        self.bekleyen.clear()
        self.kuyruk.clear()
        self.dinliyor = False

    def denetim(self, kimlik, veri):
        uc, istek, tur, _, deger, indeks, boy = struct.unpack_from('<BBBBHHH', veri)
        cevap, durum = b'', 0
        if (tur, istek) == (0x80, 6):
            cevap = {0x100: AYGIT, 0x200: YAPI, 0x300: bytes([4, 3, 9, 4]),
                     0x301: dizge(MAC.hex().upper())}.get(deger, b'')[:boy]
            durum = 0 if cevap else STALL
        elif (tur, istek) == (0x21, 0x43):
            self.suzgec = deger
            self.suzgecler.append(deger)
        elif (tur, istek, deger) == (2, 1, 0):
            self.durmus.pop(indeks, None)
        elif (tur & 0x60) == 0x20 or istek not in (0, 1, 3):
            durum = STALL
        self.yolla(100, kimlik, struct.pack('<BBBBHHH', uc, istek, tur, durum, deger, indeks,
                                            len(cevap) if tur & 0x80 else 0 if durum else boy)+cevap)

    def paket(self, tur, kimlik, veri):
        if tur == 3:
            self.sifirla()
            self.uclar()
        elif tur == 6:
            self.kurulum += 1
            self.uclar()
            self.yolla(8, kimlik, bytes([0, veri[0]]))
        elif tur == 9:
            if veri[0] == 1:
                self.alt = veri[1]
            self.uclar()
            self.yolla(11, kimlik, bytes([0, veri[0], veri[1]]))
        elif tur == 15:
            durum = self.ariza_bak(BILDIRIM)
            self.dinliyor = not durum
            self.yolla(17, kimlik, bytes([durum, BILDIRIM]))
            if not durum:
                bagli = bytes([0xa1, 0, 1, 0, 0, 0, 0, 0])
                self.yolla(103, 0, struct.pack('<BBH', BILDIRIM, 0, 8)+bagli)
        elif tur == 16:
            self.dinliyor = False
            self.yolla(17, kimlik, bytes([0, BILDIRIM]))
        elif tur == 21:
            self.bekleyen = [b for b in self.bekleyen if b[0] != kimlik]
            self.yolla(101, kimlik, struct.pack('<BBHIH', GIRIS, 1, 0, 0, 0))
        elif tur == 100:
            self.denetim(kimlik, veri)
        elif tur == 101:
            uc, _, boy, _, _ = struct.unpack_from('<BBHIH', veri)
            if uc & 0x80:
                self.bekleyen.append((kimlik, boy))
                self.besle()
                return
            durum = self.ariza_bak(uc)
            self.yolla(101, kimlik, struct.pack('<BBHIH', uc, durum, 0 if durum else boy, 0, 0))
            ham = veri[10:]
            if durum or not ham:
                return
            self.alinan.append((time.monotonic(), ham))
            cevap = self.es.yanit(ham+bytes(max(0, 60-len(ham))))
            if cevap:
                self.gonder(cevap)
        elif tur not in (0, 22, 23, 24):
            raise ValueError(f'usbredir {tur}')

    def run(self):
        try:
            self.hat, _ = self.dinle.accept()
            self.yolla(0, 0, b'kemgu ag310'.ljust(64, b'\0')+struct.pack('<I', 1 << 1 | 1 << 4 | 1 << 5 | 1 << 6))
            self.uclar()
            self.yolla(1, 0, struct.pack('<BBBBHHH', 2, 2, 0, 0, 0x0525, 0xa4a1, 0x100))
            bicim = '<III'
            while True:
                tur, boy, kimlik = struct.unpack(bicim, self.tam(struct.calcsize(bicim)))
                bicim = '<IIQ'
                veri = self.tam(boy)
                with self.kilit:
                    self.paket(tur, kimlik, veri)
        except (EOFError, ConnectionError, BrokenPipeError):
            self.bitti = True
        except Exception as e:
            self.hata = e

    def sayi(self, sec, bas=0.0):
        with self.kilit:
            return sum(t >= bas and sec(h) for t, h in self.alinan)


KONUK = KONUK_IP
