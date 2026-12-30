"""Küçük birimlerin bağımsız düzeninden 1 MiB sayfanın tamamını hesapla."""
from pathlib import Path
import os
from subprocess import run
from tempfile import TemporaryDirectory
from kapi import derle, d

BIRIM = {
    'yazi': '<p>'+'Güney yolundaki köylerden sabah haberleri geldi. '*4+'</p>',
    'kod': '<pre><code>'+'    eğer ilk &lt; son { yazdir_tam(ilk); }\n'*5+'</code></pre>',
    'dizin': '<section id="s"><h2>Başvuru</h2><p><a href="#s">Dizi işlemleri</a> '
             +'Örnekleri ve kullanım koşullarını inceleyin. '*3+'</p></section>',
}


def sayfa(s):
    birim = s.encode()
    adet, kalan = divmod(2**20, len(birim))
    sayfa = birim*adet + b' '*kalan
    o = d.Duzen(s)
    yazi = ''.join(c for c, _, _ in o.harf)
    assert yazi.endswith('\n') and len(sayfa) == 2**20
    toplam = [sum(map(ord, yazi[i:j])) for i, j in o.satirlar(67)] * adet
    ilk = [(len(toplam)-16)*k//127 for k in range(128)]
    return sayfa, [len(yazi)*adet, len(toplam), sum(sum(toplam[i:i+16]) for i in ilk)]


def olc(w, tekrar=3):
    ikili = derle(w, 'olc', ek=['-x', 'c', d.KOK/'saat.c'])
    komut = [ikili]
    if hasattr(os, 'sched_getaffinity'):
        cpu = sorted(os.sched_getaffinity(0))[-1]
        komut = ['taskset', '-c', str(cpu), ikili]
        print('HTML264 işlemci', cpu)
    for ad, s in BIRIM.items():
        veri, bekle = sayfa(s)
        sure = []
        for _ in range(tekrar):
            r = run(komut, input=veri, stdout=-1, timeout=6, check=True)
            sayilar = list(map(int, r.stdout.split()))
            assert len(sayilar) == 6 and sayilar[:3] == bekle, (ad, bekle, sayilar)
            sure.append(sayilar[3:])
        ac, sat, kay = (min(v) for v in zip(*sure))
        print(f'HTML264 {ad} {bekle} açma {min(a+b for a,b,_ in sure)/1e6:.3f} ms '
              f'ayrıştırma {ac/1e6:.3f} ms satır {sat/1e6:.3f} ms kaydırma {kay/128000:.3f} µs')
        assert min(sum(v) for v in sure) <= 5000*10**6


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='hiz264-') as td:
        olc(Path(td), 5)
