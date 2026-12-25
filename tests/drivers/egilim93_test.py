"""Canlı yığın, ısınma, belirsizlik ve ters yönlü çerçeve denetimi."""
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from egilim93 import degerlendir


def kayit():
    return [dict(tur=i, oturum='deney', gecen_sn=i*60, konuk_ms=i*60000, pid=1,
                 cpu_us=5000*i, acik_fd=2, soket=0, tcp_yuva=0, bos_cerceve=65536,
                 cekirdek_heap=2**21+min(i, 60)*8192, kullanici_heap=2**20)
            for i in range(1, 481)]


class Egilim(unittest.TestCase):
    def test_isinma(self):
        sonuc = degerlendir(kayit(), 480)
        self.assertEqual((sonuc['durum'], sonuc['ornek']), ('BÜYÜME GÖRÜLMEDİ', 420))
        for alan in sonuc['dakikada'].values():
            self.assertEqual((alan['alt'], alan['ust']), (0, 0))

    def test_kucuk_sizinti(self):
        # python3 -c 'print(64*60*8)' → 30.720 bayt. Kararı CLI üzerinden sına.
        for ad in ('cekirdek_heap', 'kullanici_heap'):
            with tempfile.TemporaryDirectory() as d:
                yol = Path(d)/'sizinti.jsonl'
                with yol.open('w', encoding='utf-8') as f:
                    for k in kayit():
                        k[ad] += 64*k['tur']
                        print(json.dumps(k), file=f)
                p = subprocess.run([sys.executable, '-B', '-X', 'utf8', 'tools/yuk/egilim93.py', yol],
                                   capture_output=True, encoding='utf-8')
                self.assertEqual(p.returncode, 1, p.stderr)
                sonuc = json.loads(p.stdout)
                self.assertEqual(sonuc['durum'], 'KIRMIZI')
                self.assertEqual(sonuc['dakikada'][ad]['egim'], 64)
                print(ad, '64 bayt/dk', sonuc['durum'])

    def test_duyarlik(self):
        veri = kayit()
        r = random.Random(93)
        for k in veri:
            k['cekirdek_heap'] += r.randrange(2**20)
        self.assertEqual(degerlendir(veri, 480)['durum'], 'ÖLÇÜM YETERSİZ')
        self.assertEqual(degerlendir(veri[:60], 60)['durum'], 'ÖLÇÜM YETERSİZ')

    def test_sayaclar(self):
        for ad in ('bos_cerceve', 'acik_fd', 'soket', 'tcp_yuva'):
            veri = kayit()
            for k in veri:
                k[ad] += (-1 if ad == 'bos_cerceve' else 1)*k['tur']
            self.assertEqual(degerlendir(veri, 480)['dakikada'][ad]['karar'], 'KIRMIZI')

    def test_gecici_bolge(self):
        veri = kayit()
        for k in veri:
            k.update(cekirdek_qmp=1000+k['tur'], tur_blok=k['tur'], cekirdek_net=1000)
        self.assertEqual(degerlendir(veri, 480)['dakikada']['cekirdek_net']['egim'], 0)
        veri[-1]['tur_blok'] = 0
        with self.assertRaises(ValueError):
            degerlendir(veri, 480)

    @unittest.skipIf(sys.platform == 'win32', 'Seri konsol termios gerektirir')
    def test_devam(self):
        from seri93 import sira
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d)
            sirasiyla = []

            def kos(ad, f):
                sirasiyla.append(ad)
                for i, satir in enumerate(kayit()):
                    if i == 13 and len(sirasiyla) == 2:
                        raise InterruptedError
                    print(json.dumps(satir), file=f)
                return {'durum': 'YEŞİL'}

            with self.assertRaises(InterruptedError):
                list(sira(yol, 480, kos))
            self.assertEqual(list(sira(yol, 480, kos)), ['BÜYÜME GÖRÜLMEDİ']*2)
            self.assertEqual(sirasiyla, ['masa', 'hizmet', 'hizmet'])
            self.assertEqual(len(list(yol.glob('*.kismi'))), 1)

    def test_eksik(self):
        veri = kayit()
        del veri[77]['kullanici_heap']
        self.assertEqual(degerlendir(veri, 480)['durum'], 'ÖLÇÜM YETERSİZ')
        veri[77]['kullanici_heap'] = -1
        with self.assertRaises(ValueError):
            degerlendir(veri, 480)
        with self.assertRaises(ValueError):
            degerlendir(kayit()[1:], 480)


if __name__ == '__main__':
    unittest.main()
