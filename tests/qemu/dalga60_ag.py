"""Yerel HTTP yanıtlarını gerçek indir ve masaüstü ELF'leri ile ölç."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from dalga43_tarayici import IP, Sayfalar, kos


class Okuyucu(Sayfalar):
    def do_GET(self):
        assert self.request_version == 'HTTP/1.1' and self.headers['Host']
        if self.path not in ('/tur', '/utf', '/ascii', '/yanlis', '/dev', '/akis'):
            return super().do_GET()
        self.server.ziyaretler.append(self.path)
        self.send_response(200)
        if self.path == '/dev':
            self.send_header('X-Test', 'a'*2050)
        if self.path == '/akis':
            self.send_header('Transfer-Encoding', 'chunked')
            self.end_headers()
            # Sonlandırıcı göndermeden toplam boy sınırını geç.
            try:
                for _ in range(17):
                    self.wfile.write(b'1000\r\n'+b'a'*4096+b'\r\n')
                self.server.dur.wait(15)
            except (ConnectionResetError, BrokenPipeError):
                pass
            self.close_connection = True
            return
        tur = {'/tur':'text/html;charset=windows-1254',
               '/utf':'text/html; charset=UTF-8', '/ascii':'text/html; charset="ASCII"',
               '/yanlis':'text/html;charset=US-ASCII'}.get(self.path, 'text/html')
        veri = b'<p>ASCII</p>' if self.path == '/ascii' else '<p>Türkçe</p>'.encode()
        self.send_header('Content-Type', tur)
        self.send_header('Content-Length', str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)


def http(c, git, satir, acik, web, yabanci, ornek):
    uyar = 'Desteklenmeyen tür veya karakter kodlaması'
    bozuk = 'HTTP yanıtı eksik veya bozuk'
    durumlar = [('utf', 3, 'Türkçe'), ('tur', 2, uyar), ('ascii', 3, 'ASCII'),
                ('yanlis', 2, uyar), ('dev', 2, bozuk), ('parcali', 3, 'Parcali gzip belge'),
                ('akis', 2, bozuk), ('bes/0', 3, 'Bes yonlendirme'),
                ('dongu/0', 2, 'Yönlendirme sınırı aşıldı')]
    for yol, i, bekle in durumlar:
        print('T2 HTTP', yol, flush=True)
        git(f'http://{IP}/{yol}')
        satir(i, bekle)
    assert acik.ziyaretler == (['/'+x[0] for x in durumlar[:-2]] +
                              [f'/{d}/{i}' for d in ('bes','dongu') for i in range(6)])
    print('T2 HTTP 9/9 OK', flush=True)


def https(c, git, satir, acik, web, yabanci, ornek):
    git('https://dalga39.test/utf')
    satir(3, 'Türkçe')
    git('https://yanlis.test/ascii')
    satir(2, 'Sertifika doğrulanamadı', on=0xf8c673)
    git('https://dalga39.test/ascii')
    satir(3, 'ASCII')
    git('https://dalga39.test:444/utf')
    _, ppm = satir(2, 'Sertifika doğrulanamadı', on=0xf8c673)
    satir(3, ' '*10)
    if ornek:
        with Image.open(ppm) as ekran:
            ekran.crop((80, 72, 640, 416)).save(ornek)
    assert not yabanci.ziyaretler and not acik.ziyaretler
    assert web.ziyaretler == ['/utf', '/ascii'], web.ziyaretler
    print('T2 TLS 4/4 OK', flush=True)


def masa(c, git, satir, acik, web, yabanci, ornek):
    satir(0, 'Geri   İleri    Ctrl+L Adres   Okuyucu', arka=0x285482)
    git('https://dalga39.test/utf')
    _, ppm = satir(3, 'Türkçe', on=0, arka=0xffffff, sure=30)
    if ornek:
        with Image.open(ppm) as ekran:
            ekran.crop((80, 72, 640, 416)).save(ornek)
    assert web.ziyaretler == ['/utf']
    print('T2 Okuyucu OK', flush=True)


def dene(derleyici, kip='hepsi', ornek=None):
    with TemporaryDirectory(dir='build', prefix='ag60-') as td:
        def sinama(*args):
            if kip in ('http', 'hepsi'):
                http(*args)
                args[3].ziyaretler.clear()
            if kip in ('tls', 'hepsi'):
                https(*args)
            if kip == 'masa':
                masa(*args)
        assert kip in ('http', 'tls', 'hepsi', 'masa')
        kos(Path(td).resolve(), derleyici, Path('test/kullanici/masaustu.kem'), ornek,
            sunucu_sinifi=Okuyucu, sinama=sinama, menu=b'okuyucu' if kip == 'masa' else b'tarayici')


if __name__ == '__main__':
    dene(*sys.argv[1:])
