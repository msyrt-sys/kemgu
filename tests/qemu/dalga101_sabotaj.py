"""Derlenebilen tekil bozmaları yalnız geçici imajlarda sınar."""
from dalga101 import fp, yigin, omur, kanal

if __name__ == '__main__':
    for ad in ('arm', 'x86'):
        fp(ad, True)
        yigin(ad, True)
        omur(ad, 100, True)
        kanal(ad, 2, 2, sabotaj=True)
        kanal(ad, 2, 2, sabotaj='maske')
