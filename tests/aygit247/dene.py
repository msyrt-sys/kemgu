"""Kısa kapı, Git geçmişine ve harici imaja ihtiyaç duymaz."""
from time import monotonic

from evre import olc, olcum, denetle
import iz
import boz
import dosya
import halka
import rastgele


def calistir():
    bas = monotonic()
    boz.say.clear()
    boz.yoklama()
    iz.calistir()
    boz.say.update(iz.BOZMA)
    for ad in olc.AYGIT:
        oku, yaz = olcum(ad)
        for r in (oku, yaz):
            boz.evre_boz(r, denetle)
            print(*r)
    halka.calistir()
    rastgele.calistir()
    dosya.calistir()
    print('Reddedilen bozmalar', dict(boz.say))
    print(f'AYGIT247 OK 8 aktarım, 2 FAT32, 100000 + 1000 istek, {sum(boz.say.values())} bozma, {monotonic()-bas:.2f} sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Python doğrulamaları kapalı')
    calistir()
