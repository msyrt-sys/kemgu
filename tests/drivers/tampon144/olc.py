"""Tek ön plan masaüstünde dört ayrı yük ve eşzamanlı indirme + kayıt."""
import gorunum139
import argparse
from hashlib import sha256
import os
from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic
from unittest.mock import patch

import bellek111
from bekle import bekle
from hazirla import degis
import iz
import omur105
from omur112 import goruntu
from sinir144 import denetle, noktalar

KOK = Path(__file__).parent
ADLAR = ('indirme', 'kayıt', 'terminal', 'bekleme', 'birlikte')


def hazirla(w, d, kaynak, hedef, *, arm):
    if kaynak.stem == 'masaustu':
        s = kaynak.read_text(encoding='utf-8')
        nokta = 'değişken olcum_alani: tam64=masa_olcum_alani(&m);'
        s = degis(s, nokta, nokta+'''
    değişken sonuc144: tam64=is144(&değişken m,oturumlar,is,erisim);
    eğer sonuc144!=0 {
        sis_metin("HATA144 "); olcu_rakam(sonuc144); sis_bayt_yaz(1,10);
        ver sonuc144;
    }''')
        veri = omur105.VERI
        yanit = b'HTTP/1.0 200 OK\r\nContent-Length: '+str(len(veri)).encode()+b'\r\n\r\n'+veri
        ozet = 0
        for b in yanit:
            ozet = (ozet*257+b) % 2147483647
        s += bellek111.BOLUM[0].split('işlev olcu_dur')[0]
        s += f'\nsabit YANIT144: tam64={len(yanit)};\nsabit OZET144: tam64={ozet};\n'
        s += (KOK/'is.kem.in').read_text(encoding='utf-8')
        kaynak = w/kaynak.name
        kaynak.write_text(s, encoding='utf-8', newline='')
    bellek111.derle(d, kaynak, hedef, arm=arm)


def kos(w, arm, adet, izli, taban):
    geldi, gonder = Event(), Event()
    kurulu = omur105.kurulu_imaj
    bolum = None

    def imaj(*args, **kw):
        nonlocal bolum
        esp, bolum = kurulu(*args, **kw)
        return esp, bolum

    class Istekler(list):
        # ag104.Yerel başlık tamamlanınca, yanıtı göndermeden önce kaydeder.
        def append(self, istek):
            super().append(istek)
            if len(self) == adet+2:
                geldi.set()
                if not gonder.wait(60):
                    raise TimeoutError('Disk işlemi beklenirken HTTP süresi doldu')

    cekirdek = omur105.cekirdek_derle
    yer = []

    def derle(w, d, kaynak):
        if izli:
            d = str(Path(iz.__file__).resolve())
        cekirdek(w, d, kaynak)
        if izli:
            yer.extend(iz.izle((w/'ham.ll').read_text(encoding='utf-8'))[1])

    asli = omur105.kapat

    def kapat(c, konum):
        asli(c, len(c.output()))

    def oturum(c, elf, http, *_):
        assert len(c.q.call('query-cpus-fast')) == 4
        assert not http.istek
        http.istek = Istekler()
        seri = w/'vm/seri' if arm else c.ser
        konum = 0 if arm else seri.read_bytes().rindex(b'KABUK_HAZIR\n')

        def satir(son):
            nonlocal konum
            def dene(b):
                if b'HATA144' in b and b'\n' not in b[b.index(b'HATA144'):]:
                    return False   # kodun kalanı yolda
                if any(x in b for x in (b'HATA144', b'PANIK', b'cikis=', b'FAULT ')):
                    raise AssertionError(b[-320:])
                return son in b
            b = bekle(str(son), lambda: seri.read_bytes()[konum:], dene, sure=120,
                      surec=c.p, bildirim=seri, ilerleme=len)
            konum += b.index(son)+len(son)

        def ornek():
            if arm:
                c.hazir()
            canli, cerceve, _, sahip = bekle('Durgun yığın', lambda: goruntu(c), surec=c.p)
            ad = 'kem_global_bolge' if arm else 'kabuk_tur_bolge'
            alan = [b for a, b in sahip.values() if a == ad]
            assert alan, ad
            return canli, cerceve, sum(alan)

        def sayac():
            if not yer:
                return ()
            return unpack(f'<{len(yer)}Q', c.mem(c.symbols['izler140'], 8*len(yer)))

        for tur, ad in enumerate(ADLAR):
            sure = 0
            if ad == 'birlikte':
                try:
                    bekle('Çocuk GET isteği', geldi.is_set, sure=30, surec=c.p)
                    c.vurus('d')
                    satir(b'KAYIT144\n')
                    print('ESZAMAN144 HTTP açıkken disk eşitlendi ve okundu')
                finally:
                    gonder.set()
            satirlar = []
            for n in noktalar(adet):
                if n:
                    bas = monotonic()
                    c.vurus('a' if n<=100 else 'b')
                satir(f'T144 {tur} {n}\n'.encode())
                if n:
                    sure += monotonic()-bas
                son = ornek()
                satirlar.append((n, *son))
                if not n:
                    ilk = son
                    once = sayac()
                    assert ornek() == ilk
                print('ORNEK144', ad, n, *son, round(sure, 3), flush=True)
            print('FARK144', ad, [(b-a)/adet for a,b in zip(ilk,son)], 'iş/s', round(adet/sure, 3))
            for yol, x, y in zip(yer, once, sayac()):
                if y!=x:
                    print('YOL144', ad, y-x, yol)
            denetle(ad, satirlar, adet, taban)
            c.vurus('c')
        satir(b'BITTI144\n')
        assert len(http.istek) == 2*(adet+1), len(http.istek)
        assert all(x.startswith(b'GET /a.txt ') for x in http.istek)
        omur105.hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=omur105.ODAK)

    with patch.object(omur105, 'derle', lambda *args, **kw: hazirla(w, *args, **kw)), \
         patch.object(omur105, 'cekirdek_derle', derle), \
         patch.object(omur105, 'kurulu_imaj', imaj), \
         patch.object(omur105, 'kapat', kapat):
        omur105.kos(w, 'build/codegen', arm, 0, 0, islem=oturum, smp=4)
    fat = omur105.veri_fat(w/'disk.img') if arm else omur105.Fat(bolum.read())
    for yol, beklenen in [('/indi.txt', omur105.VERI),
                          ('/den144.bin', bytes((31*i+adet)%256 for i in range(4096)))]:
        ozet = sha256(fat.get(yol)).hexdigest()
        assert ozet == sha256(beklenen).hexdigest(), (yol, ozet)
        print('FAT144', yol, ozet)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=['aarch64','x86_64'])
    ap.add_argument('--adet', type=int, choices=[100,500], default=100)
    ap.add_argument('--iz', action='store_true')
    ap.add_argument('--taban', action='store_true', help='Yalnız onarım öncesi ölçüm, eğim sınırı uygulanmaz')
    a = ap.parse_args()
    if a.iz:
        assert a.mimari=='x86_64'
        os.environ['KEMGU_TAHLIYE_ESIK'] = '65536'
        kimlik = sha256(Path('build/codegen').read_bytes()+Path(iz.__file__).read_bytes()).hexdigest()[:16]
        os.environ['KEMGU_CEKIRDEK_ONBELLEK_KOK'] = 'build/k140-'+kimlik
    with TemporaryDirectory(dir='build', prefix='t144-') as tmp:
        kos(Path(tmp).resolve(), a.mimari=='aarch64', a.adet, a.iz, a.taban)
    print('TAMPON144 OK', a.mimari, a.adet)
