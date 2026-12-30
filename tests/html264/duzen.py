"""Linux kâhini. python3 -B tests/html264/duzen.py --yaz ile tabloyu kur."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

KOK = Path('tests/html264')
KITAP = Path('belgeler/kitaplik')
TABLO = KOK / 'duzen.tsv'
EL = {
    'gazete': '<title>Sabah</title><h1>Şehir</h1><p>Bugün <b>kar</b> yağdı.</p>',
    'baslik': '<h1>Bir</h1><h2>İki</h2><h3>Üç</h3><h4>Dört</h4><h5>Beş</h5><h6>Altı</h6>',
    'pazar': '<ul><li>Maydanoz</li><li>Üzüm</li><li>Çay</li></ul>',
    'tarif': '<ol><li>Suyu kaynat</li><li>Demle<ul><li>Beş dakika</li></ul></li><li>Süz</li></ol>',
    'sefer': '<table><tr><th>Durak</th><th>Saat</th></tr><tr><td>Gar</td><td>09.15</td></tr></table>',
    'puan': '<table><tr><td></td><td>İlk</td><td></td></tr><tr><td>A</td><td>0</td><td>1</td></tr></table>',
    'ornek': '<pre><code>işlev f() {\n    yazdir(&quot;ışık&quot;);\n}\n</code></pre>',
    'log': '<pre>Bir\tiki\n\n   Üç\n' + 'x '*48 + '</pre>',
    'dizin': '<nav><a href="fft.html">Tayf</a> <a href="dizi.html#ilk">İlk</a></nav>',
    'sozluk': '<a href="#s">Sona</a><p>giriş</p><h2 id="s">Sözlük</h2><a href="#yok">Eksik</a>',
    'bilet': '<p>Gidiş<br>Dönüş<br><br>Toplam 45 &euro;</p>',
    'harf': '<p>Çığ &amp; İğde &#x27; &#351; &lt; &gt; &nbsp; ☕</p>',
    'stil': '<style>p{color:red}</style><!-- atla --><p><em>Vurgu</em> ve <strong>kalın</strong></p>',
    'mesaj': '<p>   Bildirim  \n  Kutunuzda    yeni bir ileti var.  </p><p>Son.</p>',
    'bag': "<A title='a>b' HREF='dosya.html?a=1&amp;b=2'><i>Tıkla</i></A>",
    'uzun': '<p>' + 'ğ'*101 + ' son</p>',
    'belge': '<h2 id="giris">Giriş</h2><p>Hedefi bul</p><a href="#son">Sona git</a>'
             + ''.join(f'<p>{i}. bölüm</p>' for i in range(60))
             + '<h2 id="son">Bitiş</h2><a href="fft.html#ornek-1">Tayf</a>',
    'sonuc': '<table><tr><th>Ad</th><th>İmza</th></tr><tr><td>İlk</td><td><code>a[0]</code></td></tr></table>',
    'bulten': '<header>Posta</header><form hidden><label>gizli</label></form><footer>Arşiv</footer>',
    'yardim': '<p>Bir <a href="#a">çok uzun bir bağlantı ' + 'a '*30 + '</a> bitti.</p><div id="a">A</div>',
}


def sayfalar():
    assert len(EL) == 20
    for ad, s in EL.items():
        yield ad+'.html', s
    for p in sorted(KITAP.glob('*.html')):
        yield 'kitap/'+p.name, p.read_text(encoding='utf-8')


class Duzen(HTMLParser):
    def __init__(self, s):
        super().__init__()
        self.harf, self.bag, self.capa, self.liste, self.yigin = [], [], [], [], []
        self.odak = -1
        self.hucre = 0
        self.ara = False
        self.baslik = ''
        self.feed(s)
        self.close()

    def ekle(self, s):
        t = self.yigin
        h = next((int(a[1]) for a in t if re.fullmatch('h[1-6]', a)), 0)
        b = 8*h + 64*('pre' in t) + 4*('pre' in t or 'code' in t)
        b += 2*bool({'em', 'i'} & set(t)) + bool({'strong', 'b', 'th'} & set(t))
        self.harf.extend((c, b, self.odak) for c in s)

    def satir(self):
        self.ara = False
        if self.harf and self.harf[-1][0] != '\n':
            self.ekle('\n')

    def handle_starttag(self, tag, attrs):
        if tag in ('link', 'meta', 'input'):
            return
        if tag == 'br':
            self.ara = False
            self.ekle('\n')
            return
        if tag in BLOK:
            self.satir()
        d = dict(attrs)
        if d.get('id'):
            self.capa.append((d['id'], len(self.harf)))
        if tag == 'a' and d.get('href'):
            self.odak = len(self.bag)
            self.bag.append(d['href'])
        if tag in ('ol', 'ul'):
            self.liste.append(int(tag == 'ol'))
        if tag == 'li':
            n = self.liste[-1]
            self.ekle('  '*(len(self.liste)-1)+(f'{n}. ' if n else '• '))
            if n:
                self.liste[-1] += 1
        if tag == 'tr':
            self.hucre = 0
        if tag in ('th', 'td'):
            self.ara = False
            if self.hucre:
                self.ekle(' | ')
            self.hucre += 1
        self.yigin.append(tag)

    def handle_endtag(self, tag):
        if tag in BLOK:
            self.satir()
        if tag == 'a':
            self.odak = -1
        if tag in ('ul', 'ol'):
            self.liste.pop()
        assert self.yigin.pop() == tag, tag

    def handle_data(self, data):
        if 'title' in self.yigin:
            self.baslik += data
        elif not {'script', 'style', 'form'} & set(self.yigin):
            if 'pre' in self.yigin:
                self.ekle(data.replace('\t', '    '))
            else:
                for s in re.findall(r'[ \r\n\t]+|[^ \r\n\t]+', data):
                    if s[0] in ' \n\r\t':
                        self.ara = True
                    else:
                        if self.ara and self.harf and self.harf[-1][0] != '\n':
                            self.ekle(' ')
                        self.ara = False
                        self.ekle(s)

    def satirlar(self, en):
        for m in re.finditer(r'[^\n]*\n|[^\n]+$', ''.join(c for c, _, _ in self.harf)):
            i, son = m.start(), m.end()-int(m[0].endswith('\n'))
            while son-i > en:
                kes = next((j for j in range(i+en, i, -1)
                            if self.harf[j][0] == ' ' and not self.harf[j][1] & 64), None)
                yield i, kes or i+en
                i = kes+1 if kes else i+en
            if i < son or m[0].endswith('\n'):
                yield i, son

    def dokum(self):
        yield self.baslik
        yield from self.bag
        for ad, i in self.capa:
            yield f'{ad} {i}'
        for c, bicim, bag in self.harf:
            yield f'{ord(c)} {bicim} {bag}'
        for en in EN:
            for i, j in self.satirlar(en):
                yield f'{i} {j}'


EN = (31, 79)
BLOK = 'h1 h2 h3 h4 h5 h6 header nav main footer article section div p li ul ol pre table tr'.split()


def tablo():
    yield 'sayfa\tbayt\tharf\tbağ\tçapa\t31 sütun\t79 sütun\tdüzen SHA256'
    for ad, s in sayfalar():
        d = Duzen(s)
        ozet = sha256('\n'.join(d.dokum()).encode()).hexdigest()
        yield '\t'.join(map(str, (ad, len(s.encode()), len(d.harf), len(d.bag), len(d.capa),
                                  *(len(list(d.satirlar(en))) for en in EN), ozet)))


def denetle(yaz=False):
    veri = '\n'.join(tablo())+'\n'
    if yaz:
        TABLO.write_text(veri, encoding='utf-8', newline='')
    assert TABLO.read_text(encoding='utf-8') == veri, 'Beklenen düzen değişti'
    print('HTML264 Linux', len(veri.splitlines())-1, 'sayfa')


if __name__ == '__main__':
    denetle(sys.argv[1:] == ['--yaz'])
