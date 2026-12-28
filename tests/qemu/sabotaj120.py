"""Aynı seri sözleşmesini sağlam ve hasarlı kayıtlarla sına."""
from hashlib import sha256

from kosucu.masa120 import IC, ciz, karar, saglama


def dene(veri):
    satirlar = veri.splitlines()
    konum = {s.split()[2]: i for i, s in enumerate(satirlar) if s.startswith(b'M120 ')}

    def boz(ad, degisim):
        i = konum[ad]
        kopya = satirlar.copy()
        alan = kopya[i].split()
        # Taşıma kusuru olmadan içerik kusurunu dene.
        ham = b' '.join(alan[:2]+degisim(alan[2:-1]))
        kopya[i] = ham+b' '+saglama(ham)
        return b'\n'.join(kopya)

    def kontrol(ad, v, beklenen):
        rc, neden = karar(v)
        assert rc == beklenen, (ad, rc, neden)
        print(ad, ('GEÇTİ', 'KIRMIZI', 'ÖLÇÜLMEDİ')[rc], neden)

    kontrol('karma', boz(b'png', lambda a: [a[0], b'0'*64]), 1)
    kontrol('pencere sırası', boz(b'odak', lambda a: [b'tasi', satirlar[konum[b'tasi']].split()[3]]), 1)
    yanlis = sha256(ciz('çig', IC)).hexdigest().encode()
    kontrol('Türkçe', boz(b'turkce', lambda a: [a[0], yanlis]), 1)
    kontrol('yazma', boz(b'SON', lambda a: a[:2]+[b'1']+a[3:]), 1)
    i = konum[b'png']
    kontrol('satır kaybı', b'\n'.join(satirlar[:i]+satirlar[i+1:]), 2)
    kontrol('CRLF', b'\r\n'.join(satirlar), 0)
    kontrol('çift satır', b'\n'.join(satirlar[:i+1]+satirlar[i:]), 2)
    kontrol('sağlama', veri.replace(b' png ', b' xng ', 1), 2)
    kontrol('yarım', b'\n'.join(satirlar[:konum[b'SON']]), 2)
