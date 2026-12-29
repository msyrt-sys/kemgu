"""G157, gerçek OVMF kaydından türetilen karşı örnekler."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK/'tools/g6'))
from kanit157 import masa120, GECTI, KALDI, YOK, sonuc
from tek_kosu import Gunluk, insan, rapor

KAYIT = Path(__file__).with_name('uefi.txt')
V = KAYIT.read_text(encoding='utf-8').splitlines()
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
            g.topla(str(KAYIT))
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

    def test_devam(self):
        with TemporaryDirectory(dir='build') as td:
            yol, ham = Path(td)/'seri', Path(td)/'ham.jsonl'
            g = Gunluk(ham, AYAR)
            yol.write_bytes(b'\n'.join([s.encode() for s in V[:20]])+b'\nM12')
            with self.assertRaises(EOFError):
                g.topla(str(yol))
            g = Gunluk(ham)
            self.assertEqual(g.v, V[:20])
            g.topla(str(KAYIT))
            self.assertEqual(Gunluk(ham).v, V)
            yol.write_bytes(b'KABUK_HAZIR\n')
            with self.assertRaises(ValueError):
                g.topla(str(yol))


if __name__ == '__main__':
    unittest.main(verbosity=2)
