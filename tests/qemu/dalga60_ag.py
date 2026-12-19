"""Yerel HTTP yanıtlarını gerçek indir ve masaüstü ELF'leri ile ölç."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw
from bekle import bekle
from psf_kahin import screendump, glif_ciz, font_yukle
from dalga42_masaustu_kahin import tus_vur
from dalga43_masaustu import tikla
from dalga43_tarayici import IP, Sayfalar, kos


class Okuyucu(Sayfalar):
    def do_GET(self):
        assert self.request_version == 'HTTP/1.1' and self.headers['Host']
        if self.path in ('/oku', '/sinir', '/etiket', '/tam'):
            self.server.ziyaretler.append(self.path)
            html = ('<style>body{padding:8px;background-color:#eff6ff;color:navy}'
                    'h1{background-color:#16335b;color:white;padding:6px}'
                    'p{margin:8px 0}</style><h1>KEMGU</h1><p>Okuyucu deneyi</p>'
                    '<p><a href="./ascii">Sonraki sayfa</a></p>'
                    '<ul><li>HTML ve CSS</li><li>Türkçe metin</li></ul>' +
                    ''.join(f'<p>Belge satırı {i:02}</p>' for i in range(20)))
            if self.path == '/tam':
                html = ('<p>' + 'a'*39)*96 + 'b'*64
                assert len(html) == 4096 and html.count('<') == 96
            if self.path == '/sinir':
                html = 'x'*4097
            if self.path == '/etiket':
                html = '<br>'*97
            veri = html.encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=UTF-8')
            self.send_header('Content-Length', str(len(veri)))
            self.end_headers()
            self.wfile.write(veri)
            return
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


def belge_resmi(kay):
    im = Image.new('RGB', (536, 272), '#eff6ff')
    ImageDraw.Draw(im).rectangle((8, 8, 527, 52), '#16335b')
    font = font_yukle()

    def yaz(metin, x, y, renk, buyuk=False, bag=False):
        for i, harf in enumerate(metin):
            if harf == ' ' and not bag:
                continue
            maske = [0]*128
            glif_ciz(maske, 8, 16, font, 0, 0, ord(harf), 1, 0)
            olcek = 2 if buyuk else 1
            for j in range(16*olcek):
                for k in range(8*olcek):
                    off = j//olcek*8
                    if (maske[off+k//olcek] or (buyuk and k and maske[off+(k-1)//olcek])
                            or (bag and j == 15)):
                        if y+j < im.height:
                            im.putpixel((x+8*i*olcek+k, y+j), renk)

    yaz('KEMGU', 14, 14, (255, 255, 255), buyuk=True)
    lacivert = (0, 0, 128)
    yaz('Okuyucu deneyi', 8, 61, lacivert)
    yaz('Sonraki sayfa', 8, 85, (0, 0, 255), bag=True)
    yaz('• HTML ve CSS', 8, 109, lacivert)
    yaz('• Türkçe metin', 8, 125, lacivert)
    for i in range(6):
        yaz(f'Belge satırı {i:02}', 8, 149+24*i, lacivert)
    return im.crop((0, kay, 536, kay+256))


def masa(c, git, satir, acik, web, yabanci, ornek):
    satir(0, 'Geri   İleri    Ctrl+L Adres   Okuyucu', arka=0x285482)
    git('https://dalga39.test/utf')
    satir(3, 'Türkçe', on=0, arka=0xffffff)
    git('https://dalga39.test/oku')
    def ilk(kay=0):
        hedef = belge_resmi(kay).tobytes()
        def kare():
            g, h, px = screendump(c.q.f, c.w/'okuyucu.ppm', c.q.response)
            im = Image.frombytes('RGB', (g, h), px)
            alan = im.crop((88, 148, 624, 404)).tobytes()
            if alan == hedef:
                return im
            i = next(i for i, (a, b) in enumerate(zip(alan, hedef)) if a != b)//3
            return i%536, i//536, alan[3*i:3*i+3], hedef[3*i:3*i+3]
        return bekle('Okuyucu tam kare', kare, lambda r: isinstance(r, Image.Image),
                     sure=25, aralik=.1, surec=c.p)
    ekran = ilk()
    if ornek:
        ekran.crop((80, 72, 640, 416)).save(ornek)
    tus_vur(c, 'down')
    ilk(16)
    tus_vur(c, 'up')
    ilk()
    tikla(c, 156, 240)
    satir(1, 'https://dalga39.test/ascii')
    satir(3, 'ASCII', on=0, arka=0xffffff)
    tikla(c, 100, 106)
    ilk()
    tus_vur(c, 'right', 'alt')
    satir(3, 'ASCII', on=0, arka=0xffffff)
    git('https://dalga39.test/tam')
    satir(3, 'a'*39, on=0, arka=0xffffff, sure=25)
    git('https://dalga39.test/sinir')
    satir(2, 'Okuyucu sayfa sınırı aşıldı')
    git('https://dalga39.test/etiket')
    satir(2, 'Okuyucu yerleşim sınırı aşıldı')
    git('https://dalga39.test:444/oku')
    satir(2, 'Sertifika doğrulanamadı', on=0xf8c673)
    assert web.ziyaretler == ['/utf', '/oku', '/ascii', '/oku', '/ascii', '/tam', '/sinir', '/etiket']
    assert not yabanci.ziyaretler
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
