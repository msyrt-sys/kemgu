"""Yönetici oturumundaki mevcut masa kayıt protokolüyle EL0'a olay gönder."""
from masa_olay import fare, tus, yanit
from seri_akis import SeriAkis

KOD = {'esc': 1, 'backspace': 14, 'ret': 28, 'tab': 15, 'f1': 59, 'f4': 62,
       'home': 327, 'up': 328, 'left': 331, 'right': 333, 'down': 336, 'delete': 339,
       'spc': 57}
for bas, sira in ((2, '1234567890*-'), (16, 'qwertyuıopğü'), (30, 'asdfghjklşi'),
                  (44, 'zxcvbnmöç.')):
    KOD.update((ch, i) for i, ch in enumerate(sira, bas))
KOD.update({' ': 57, 'İ': 40, '/': 8, ':': 53, '-': 13, '\n': 28, 'i': 40})


class SeriMasa(SeriAkis):
    def komut(self, komut, sure=20):
        self.gonder(komut.encode()+b'\r')
        return self.bekle(b'KABUK_HAZIR\n', sure)

    def ac(self):
        yanit(self, 'masa kayit ac', b'MASA KAYIT ACIK')

    def kapat(self):
        yanit(self, 'masa kayit kapat', b'MASA KAYIT KAPALI')
        self.komut('masaustu kapat')
        self.bekle(b'KABUK_HAZIR\n', 20)

    def input(self, metin):
        for ch in metin+'\n':
            tus(self, KOD[ch.lower() if ch.isascii() else ch], harf=ord(ch) if ch != '\n' else 0)

    def vurus(self, ad, *ek):
        mod = sum({'shift': 1, 'ctrl': 2, 'alt': 4}[m] for m in ek if m)
        ch = '+' if ad == '4' and mod == 1 else ad
        tus(self, KOD[ad], mod, harf=ord(ch) if len(ch) == 1 and mod <= 1 else 0)

    def tikla(self, x, y):
        for bas in (0, 1, 0):
            fare(self, x, y, bas)
