"""Parçalı isteklerin yanıtlarını tabanla bayt bayt veya kayıtlı özetle karşılaştır."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
HTTP = Path('drivers/ag/http.kem')
TABAN = '99e128891'
OZET = '8fd8a33b948035ad6b10a0c74ab9b6d47a0767939ca1ac25a9e26b68c25c0a7d'
SAYI = 100000


def kaynak(http):
    sun = Path('test/kullanici/sunucu.kem').read_text(encoding='utf-8')

    def govde(ad):
        i = sun.index('işlev '+ad+'(')
        return sun[i:sun.index('\n}', i)+2]+'\n'

    kod = http+'\n'+sun[sun.index('sabit HS_HTTP_PORT'):sun.index('işlev hs_kapat')]
    kod += govde('hs_yanit_tur').split('    değişken metot:')[0]+'}\n'
    for ad in ('hs_yanit', 'hs_aralik_yanit', 'hs_put_ad', 'hs_cgi_ad'):
        kod += govde(ad)
    oku = govde('hs_iste')
    for a, b, adet in [
        ('cgi: metin)', 'cgi: metin,b: Dizi<tam8>)', 1),
        ('sis_bayt_al(', 'oku249(b,', 7),
        ('sis_bayt_koy(', 'koy249(b,', 2),
        ('sis_dize(s.tampon+bas)', 'metin_baytlardan(b,bas olarak tam32,(i-bas) olarak tam32)', 1),
    ]:
        assert oku.count(a) == adet, a
        oku = oku.replace(a, b)
    return kod+oku+(D/'eslik.kem.in').read_text(encoding='utf-8')


def ornekler():
    r = Random(249)
    alan = [b'Connection: close', b'cONNECTION: keep-alive, CLOSE', b'Connection: x,',
            b'Content-Length: 0', b'Content-Length: 1', b'Transfer-Encoding: chunked',
            b'Content-Encoding: gzip', b'Range: bytes=13-27', b'Range: bytes=1200-',
            b'If-Modified-Since: Thu, 01 Jan 2026 00:00:00 GMT', b'If-None-Match: *',
            b'Accept-Encoding: gzip;q=0', b'Host: ikinci', b'If-Range: a', b'X: \xff']
    for i in range(SAYI):
        ad = r.choice([b'sayfa.html', b'%73ayfa.html', b'a/b', b'a//b', b'a.', b'%C3%BC', b'%2F', b'%'])
        if i % 3:
            ad = b'sayfa.html'
        istek = b'GET /'+ad+b'?i='+str(r.getrandbits(32)).encode()+b' HTTP/1.1'
        if i % 11 == 0:
            istek = b'PUT'+istek[3:]
        satir = [istek, b'Host:\tornek.test ']+r.choices(alan, k=r.randrange(4))
        b = bytearray(b'\r\n'.join(satir)+b'\r\n\r\n')
        if i % 10 == 0:
            b = bytearray(r.randbytes(r.randrange(96))+b'\r\n\r\n')
        elif i % 10 == 1:
            del b[r.randrange(len(b)):]
        elif i % 10 < 6:
            for _ in range(r.randrange(1, 5)):
                b[r.randrange(len(b))] = r.randrange(256)
        ilk, ikinci = sorted(r.sample(range(len(b)+1), 2)) if b else (0, 0)
        yield bytes([len(b), ilk, ikinci])+b


def calistir(w, kod, veri):
    src, ir, exe = w/'es.kem', w/'es.ll', w/'es'
    src.write_text(kod, encoding='utf-8', newline='')
    exe.unlink(missing_ok=True)
    subprocess.run(['build/kemgu', '--check', src], check=True)
    with ir.open('wb') as f:
        subprocess.run(['build/kemgu', '--llvm', '--tahliye', src], stdout=f, check=True)
    subprocess.run(['clang', '-O2', ir, 'build/kdl_runtime.o', '-o', exe], check=True)
    return subprocess.check_output([exe], input=veri, timeout=20)


def denetle(w, taban=False):
    veri = b''.join(ornekler())
    sonuc = calistir(w, kaynak(HTTP.read_text(encoding='utf-8')), veri)
    satir = sonuc.split(b'\1')
    assert len(satir) == SAYI+1 and not satir[-1]
    say = Counter(s[:12] for s in satir[:-1])
    print('HTTP249', say, sha256(sonuc).hexdigest())
    if taban:
        eski = subprocess.check_output(['git', 'show', f'{TABAN}:{HTTP}'], encoding='utf-8')
        ilk = calistir(w, kaynak(eski), veri)
        assert ilk == sonuc, next((i for i, (a, b) in enumerate(zip(ilk.split(b'\1'), satir)) if a != b), None)
        print('Eski ve yeni yanıtlar aynı', len(sonuc))
    assert sha256(sonuc).hexdigest() == OZET
    # Yalnız yeni ayrıştırıcıda kapanış bitini boz. Aynı boyda farklı
    # yanıtları bile ayırt etmek için tam başlıkların tamamını karşılaştır.
    kod = kaynak(HTTP.read_text(encoding='utf-8'))
    assert kod.count('s.kapat=h.kapat;') == 1
    bozuk = calistir(w, kod.replace('s.kapat=h.kapat;', 's.kapat=yanlış;'), veri)
    assert bozuk.count(b'\1') == SAYI and sha256(bozuk).hexdigest() != OZET
    print('Tek taraflı kapanış bozması', sum(a != b for a, b in zip(satir, bozuk.split(b'\1'))))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='e249-') as td:
        denetle(Path(td), '--taban' in sys.argv)
