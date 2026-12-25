"""Derlenebilen tekil bozmaları yalnız geçici imajlarda sınar."""
from dalga101 import fp, yigin

if __name__ == '__main__':
    for ad in ('arm', 'x86'):
        fp(ad, True)
        yigin(ad, True)
