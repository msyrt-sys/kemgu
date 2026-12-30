"""Her bozma için ayrı kaynak ve kesin çıkış."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz

D = Path(__file__).resolve().parent
HTTP = Path('drivers/ag/http.kem')


def denetle(w):
    kod = HTTP.read_text(encoding='utf-8')+'\n'+(D/'sinir.kem.in').read_text(encoding='utf-8')
    boz(w, 'sinir', kod, [
        ('bosluk', 'ara=doğru;', 'ara=yanlış;', 11),
        ('hedef', 'metin_kes(s,4,n-13)', 'metin_kes(s,4,n-14)', 12),
        ('kirp', 'c!=9 ve c!=32 {\n            eğer c<32', 'c!=32 {\n            eğer c<32', 13),
        ('ikinci', 'veya metin_uzunluk(h.sunucu)>0', '', 14),
        ('yuksek', 'sade=yanlış;', 'sade=doğru;', 15),
        ('denetim', 'c<32 veya c==127 { ver yanlış;', 'c<32 { ver yanlış;', 16),
        ('boy', 'i==14 ve http_es', 'i==15 ve http_es', 17),
        ('ek', 'r=metin_birlestir(r,ek);', '', 18),
        ('son', 'metin_kes(hedef,1,son-1)', 'metin_kes(hedef,1,son)', 19),
        ('bilesen', 'i==bas ve i<n ve c!=63 { ver hata("bos yol bileseni"); }\n            eğer i-bas', 'yanlış { ver hata("bos yol bileseni"); }\n            eğer i-bas', 20),
        ('nokta', 'bit==46 veya bit==32', 'bit==32', 21),
        ('yasak', 'http_dosya_yasak(c)', 'yanlış', 22),
        ('kodlu', 'c==37 veya c>=128', 'c>=128', 23),
        ('tam', 'i-bas>255', 'i-bas>=255', 24),
        ('uzun', 'i-bas>255', 'i-bas>256', 25),
        ('acik', 'kapat: mantıksal=h.kapat', 'kapat: mantıksal=doğru', 26),
        ('kapat', 'h.kapat=kapat;', 'h.kapat=yanlış;', 27),
        ('virgul', 'iyi=bitti;', 'iyi=doğru;', 28),
        ('arada', 'eğer bitti { iyi=yanlış; }', 'eğer bitti { iyi=doğru; }', 29),
        ('butce', 've c!=9) veya c==127 { ver yanlış;', 've c!=9) veya c==127 { h.bayt=n; ver yanlış;', 30),
        ('tarih', 'http_iki(a.dakika)', 'http_iki(a.saat)', 31),
        ('yetkili', 'yetkili=metin_kes(s,baslik,i-baslik)', 'yetkili=ad', 32),
        ('hedef_bayt', 'c<=32 veya c>=127 { ver hata("istek hedefi")', 'c<32 veya c>=127 { ver hata("istek hedefi")', 33),
        ('noktalama', 'c>=94 ve c<=96', 'c>=94 ve c<=95', 34),
        ('en_buyuk', 'port>65535 { ver hata("sunucu portu")', 'port>=65535 { ver hata("sunucu portu")', 35),
        ('tasma', 'port>65535 { ver hata("sunucu portu")', 'port>65536 { ver hata("sunucu portu")', 36),
        ('bos_port', 'port==0 { ver hata("sunucu portu")', 'port<0 { ver hata("sunucu portu")', 37),
        ('uzanti', 'i>=n-5 ve http_bayt', 'i>n-5 ve http_bayt', 39),
        ('dort_harf', 'i<0 veya i<n-5', 'i<0 veya i<=n-5', 38),
        ('noktasiz', 'http_bayt(yol,i)!=46', 'http_bayt(yol,i)!=120 ve http_bayt(yol,i)!=46', 39),
        ('katla', 'http_es_aralik(s,0,i,"host",doğru)', 'http_es_aralik(s,0,i,"host",yanlış)', 13),
    ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='b249-') as td:
        denetle(Path(td))
