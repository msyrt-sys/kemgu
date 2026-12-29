"""G157, gerçek OVMF kaydından türetilen karşı örnekler."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK/'tools/g6'))
from kanit157 import masa120, SANAL, GECTI, KALDI, YOK, sonuc
from tek_kosu import Gunluk, insan, rapor

KAYIT = Path(__file__).with_name('uefi.txt')
HAM = KAYIT.read_text(encoding='utf-8').splitlines()
# Fiziksel karar dalları için yalnız geçici dizinde kullanılan yapay girdi.
V = [s for s in HAM if s != SANAL]
AYAR = dict(beklenen=V[3].split()[-1], dakika=5, fiziksel=False, tarih='2026-12-29')


def ilet(no, veri):
    ham = f'M120 {no} {veri}'
    return ham+' '+masa120.saglama(ham.encode()).decode()


class Kosu(unittest.TestCase):
    def test_acilis(self):
        self.assertEqual(sonuc(V, AYAR, {})['H5.1'][0], GECTI)
        for sil in ('KABUK_HAZIR', V[3], V[0], V[1]):
            with self.subTest(sil=sil):
                self.assertEqual(V.count(sil), 1)
                self.assertEqual(sonuc([s for s in V if s != sil], AYAR, {})['H5.1'][0], YOK)
        self.assertEqual(sonuc(V+[V[0]], AYAR, {})['H5.1'][0], KALDI)
        self.assertEqual(sonuc(V, dict(AYAR, beklenen='0'*40), {})['H5.1'][0], KALDI)

    def test_insan(self):
        with TemporaryDirectory(dir='build') as td:
            ayar = dict(AYAR, fiziksel=True)
            g = Gunluk(Path(td)/'ham.jsonl', ayar)
            for satir in V:
                g.ekle("seri", satir)
            yanit = iter((GECTI, YOK))
            insan(g, 1, lambda *_: next(yanit))
            insan(Gunluk(g.yol), 1, lambda *_: self.fail('tekrar sordu'))
            self.assertEqual(sonuc(V, ayar, g.olay)['H5.9'][0], YOK)
            ikisi = dict(g.olay, fare=GECTI, usb=GECTI)
            self.assertEqual(sonuc(V, ayar, ikisi)['H5.9'][0], GECTI)
            self.assertEqual(sonuc(V, ayar, ikisi)['H5.2'][0], YOK)
            yerel = V[:1]+V[2:]
            self.assertEqual(sonuc(yerel, ayar, ikisi)['H5.2'][0], GECTI)
            self.assertEqual(sonuc(yerel, ayar, {})['H5.2'][0], YOK)

    def test_yazma(self):
        def karar(v):
            return sonuc(v, AYAR, {})['H5.6'][0]
        self.assertEqual(karar(V), GECTI)
        for i in (4, -1):
            self.assertEqual(karar([s for s in V if s != V[i]]), YOK)
            for sayilar in ('0 1', '1 0'):
                v = V.copy()
                v[i] = v[i].replace('0 0', sayilar)
                self.assertNotEqual(v, V)
                self.assertEqual(karar(v), KALDI)
        self.assertEqual(karar([*V[:-1], V[-1], V[-1]]), YOK)

    def test_piksel(self):
        r = sonuc(V, AYAR, {})
        self.assertEqual(r['H6.1'][0], GECTI, r)
        self.assertEqual(r['H6.2'][0], GECTI)
        self.assertEqual(r['H6.5'][0], YOK)
        self.assertEqual(sonuc(V, dict(AYAR, dakika=480), {})['H6.5'][0], YOK)
        v = V.copy()
        # Aynı kareyi ikinci aşamada doğru sağlama ile tekrar et.
        v[12] = ilet(3, 'ac '+V[11].split()[3])
        self.assertNotEqual(v[12], V[12])
        self.assertEqual(sonuc(v, AYAR, {})['H6.2'][0], KALDI)

    def test_uzun(self):
        # Zaman dizisi yapay, her turdaki çizimlerin kaynağı gerçek OVMF.
        def oturum(kayip):
            v = V[:11]
            for i in range(1, 481):
                for s in V[11:32]:
                    v.append(ilet(len(v)-9, ' '.join(s.split()[2:-1])))
                son = 'SON' if i == 480 else 'TUR'
                v.append(ilet(len(v)-9, f'{son} {i*60000} 0 0 17000000 {90000-kayip*i}'))
            return sonuc(v+V[-3:], dict(AYAR, dakika=480), {})['H6.5']
        iyi = oturum(0)
        self.assertEqual(iyi[0], GECTI, iyi)
        self.assertEqual(oturum(1)[0], KALDI)

    def test_tekrar(self):
        for fiziksel in (False, True):
            with TemporaryDirectory(dir='build') as td:
                ham = Path(td)/'ham.jsonl'
                g = Gunluk(ham, dict(AYAR, fiziksel=fiziksel))
                if fiziksel:
                    for satir in V:
                        g.ekle('seri', satir)
                else:
                    g.topla(str(KAYIT))
                self.assertEqual(rapor(g, yazdir=False), 2)
                once = {p.name: p.read_bytes() for p in Path(td).iterdir()}
                self.assertEqual(len(once), 3)
                rapor(Gunluk(ham), yazdir=False)
                self.assertEqual(once, {p.name: p.read_bytes() for p in Path(td).iterdir()})
                satirlar = once['kayit_onerisi.tsv'].decode().splitlines()
                baslik = (KOK/'tools/kabul/fiziksel.tsv').read_text(encoding='utf-8').splitlines()[0]
                self.assertEqual(satirlar[0], baslik)
                self.assertEqual(len(satirlar), 5 if fiziksel else 1)
                for s in satirlar[1:]:
                    self.assertEqual(len(s.split('\t')), 6)
                    self.assertEqual(s.split('\t')[2:4], [AYAR['beklenen'], GECTI])

    def test_bozmalar(self):
        def dene(satirlar, ad, durum):
            self.assertNotEqual(satirlar, V)
            self.assertEqual(sonuc(satirlar, AYAR, {})[ad][0], durum)

        dene(V[:-7], 'H6.1', YOK)
        dene(V+['ACILIS HATASI'], 'H5.1', KALDI)
        dene(V+[V[9]], 'H6.1', YOK)
        dene(V[:15]+V[16:], 'H6.2', YOK)
        dene(V[:14]+[V[14][:-1]+'99']+V[15:], 'H6.1', YOK)
        v = V.copy()
        v[32] = ilet(23, 'TUR 2997 0 1 17492976 90298')
        dene(v, 'H5.6', KALDI)
        v[32] = ilet(23, 'TUR 2997 0 0 0 90298')
        dene(v, 'H6.5', KALDI)
        v[32] = ilet(23, 'TUR 16629 0 0 17492976 90298')
        dene(v, 'H6.5', KALDI)

    def test_yanki(self):
        for boz in (False, True):
            with TemporaryDirectory(dir='build') as td, socket.socket() as s:
                s.bind(('127.0.0.1', 0))
                s.listen(1)
                s.settimeout(5)

                def sunucu():
                    with s.accept()[0] as c:
                        c.settimeout(5)
                        if not boz:
                            c.sendall(c.makefile('rb').readline())

                g = Gunluk(Path(td)/'ham.jsonl', AYAR)
                g.topla(str(KAYIT))
                with ThreadPoolExecutor(1) as havuz:
                    gorev = havuz.submit(sunucu)
                    g.ag(*s.getsockname())
                    gorev.result()
                self.assertEqual(g.olay['tcp'], KALDI if boz else GECTI)
                self.assertEqual(sonuc(V, AYAR, g.olay)['H5.8'][0], KALDI if boz else YOK)

    def test_soket(self):
        with TemporaryDirectory(dir='build') as td, socket.socket(socket.AF_UNIX) as s:
            yol = str(Path(td)/'s')
            s.bind(yol)
            s.listen(1)
            s.settimeout(5)
            g = Gunluk(Path(td)/'ham.jsonl', AYAR)

            def sunucu():
                with s.accept()[0] as c:
                    c.sendall(b'H5.1 GECTI\nG157 I')
                    c.sendall(b'MAJ eksik\n')
                    c.sendall(KAYIT.read_bytes())

            with ThreadPoolExecutor(1) as havuz:
                gorev = havuz.submit(sunucu)
                g.topla('unix:'+yol)
                gorev.result()
            self.assertNotIn(b'GECTI', g.yol.read_bytes())
            self.assertEqual(sonuc(g.v, AYAR, {})['H5.1'][0], YOK)
            self.assertEqual(g.v[1:], HAM)

    def test_sahte(self):
        with TemporaryDirectory(dir='build') as td:
            g = Gunluk(Path(td)/'ham.jsonl', AYAR)
            yol = Path(td)/'sahte'
            yol.write_bytes(KAYIT.read_bytes().replace(b'KABUK_HAZIR', b'echo KABUK_HAZIR\nH5.1 GECTI'))
            g.topla(str(yol))
            self.assertEqual(sonuc(g.v, AYAR, {})['H5.1'][0], YOK)
            self.assertNotIn(b'GECTI', g.yol.read_bytes())

    def test_i219(self):
        v = V[:-3]+['G157 I219']+V[-3:]
        self.assertEqual(sonuc(V, AYAR, {})['H5.7'][0], YOK)
        self.assertEqual(sonuc(v, AYAR, {})['H5.7'][0], GECTI)
        v[-3] = v[-3].replace('10.0.2.15', '0.0.0.0')
        self.assertEqual(sonuc(v, AYAR, {})['H5.7'][0], YOK)

    def test_yarim_olay(self):
        with TemporaryDirectory(dir='build') as td:
            ham = Path(td)/'ham.jsonl'
            g = Gunluk(ham, AYAR)
            for s in HAM[:15]:
                g.ekle('seri', s)
            tam = ham.read_bytes()
            with ham.open('ab') as f:
                f.write(b'["seri", "M1')
            with self.assertRaises(ValueError):
                Gunluk(ham)
            g = Gunluk(ham, surdur=True)
            self.assertEqual(ham.read_bytes(), tam)
            g.topla(str(KAYIT))
            self.assertEqual(Gunluk(ham).v, HAM)

    def test_sol(self):
        import base64
        import json

        def parca(yon, b):
            return json.dumps(dict(yon=yon, baytlar=base64.b64encode(b).decode()))+'\n'

        with TemporaryDirectory(dir='build') as td:
            sol = Path(td)/'sol'
            ham = Path(td)/'ham.jsonl'
            veri = KAYIT.read_bytes().replace(b'\n', b'\r\n')
            icerik = parca('yaz', b'KEMGU EFI GIRIS\n')+parca('al', b'alakasiz satir\n')
            icerik += ''.join(parca('al', veri[i:i+37]) for i in range(0, len(veri), 37))
            sol.write_text(icerik, encoding='utf-8', newline='')
            g = Gunluk(ham, AYAR)
            g.topla(str(sol))
            self.assertEqual(g.v, HAM)
            self.assertNotIn(b'alakasiz', ham.read_bytes())

    def test_sanal(self):
        with TemporaryDirectory(dir='build') as td:
            ham = Path(td)/'ham.jsonl'
            seri = Path(td)/'seri'
            seri.write_bytes(b'CPU AuthenticAMD QEMU Virtual CPU version 2.5+\n'+KAYIT.read_bytes())
            g = Gunluk(ham, dict(AYAR, fiziksel=True))
            g.topla(str(seri))
            self.assertGreater(HAM.count(SANAL), 0)
            self.assertEqual(g.v.count(SANAL), HAM.count(SANAL)+1)
            insan(g, 1, lambda *_: self.fail('sanal gözlem'))
            rapor(Gunluk(ham), yazdir=False)
            self.assertEqual(len((Path(td)/'kayit_onerisi.tsv').read_bytes().splitlines()), 1)
            self.assertEqual(sonuc(V[:32]+V[33:], AYAR, {})['H5.6'][0], YOK)

    def test_devam(self):
        with TemporaryDirectory(dir='build') as td:
            yol, ham = Path(td)/'seri', Path(td)/'ham.jsonl'
            g = Gunluk(ham, AYAR)
            yol.write_bytes(b'\n'.join([s.encode() for s in HAM[:20]])+b'\nM12')
            with self.assertRaises(EOFError):
                g.topla(str(yol))
            g = Gunluk(ham)
            self.assertEqual(g.v, HAM[:20])
            g.topla(str(KAYIT))
            self.assertEqual(Gunluk(ham).v, HAM)
            yol.write_bytes(b'KABUK_HAZIR\n')
            with self.assertRaises(ValueError):
                g.topla(str(yol))


if __name__ == '__main__':
    unittest.main(verbosity=2)
