"""Ölçüm kabuğunun gerçek pay ve çıkış kodunu küçük bir tarifle doğrula."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tools/kosucu'))
from kabul import TOPLAM, agirliklar, havuz_kur, istek, kapasite, kullanilan, pay_al
from bellek import tablo_oku


class Kaynak(unittest.TestCase):
    def test_tablo(self):
        plan, bellek = agirliklar(), tablo_oku()
        for ad in ('arm_http111', 'arm_oturum104', 'arm_smp', 'bm_x86_acilis_suresi'):
            ad = 'calistir_' + ad
            self.assertEqual(istek(ad, plan, bellek), (TOPLAM, bellek[ad] + 1024))
        self.assertLess(istek('calistir_bm_x86_tcp_kayip', plan, bellek)[0],
                        istek('calistir_asan_denetim', plan, bellek)[0])
        self.assertEqual(kapasite(16384, 8), 6144)
        # Sabit sekiz iş yedeğiyle en büyük matris sığmıyor.
        en_buyuk = max(istek(k, plan, bellek)[1] for k in plan.keys() | bellek.keys())
        self.assertEqual(en_buyuk, 12288 + 1024)
        self.assertLessEqual(en_buyuk, kapasite(16384, 0))

    def test_bozuk(self):
        with TemporaryDirectory() as td:
            p = Path(td) / 'agirlik'
            for veri in ('', 'a 1 1 1\na 2 2 2', 'a 13 1 2', 'b 0 1 1', 'c 1 -1 2', 'd 1 0 nan'):
                p.write_text(veri.replace(' ', '\t'), encoding='utf-8', newline='')
                with self.subTest(veri=veri), self.assertRaises(ValueError):
                    agirliklar(p)

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux ölçüm kabuğu')
    def test_kabuk(self):
        with TemporaryDirectory(dir='build') as td:
            havuz = havuz_kur(Path(td).resolve() / 'havuz', 6144)
            log = havuz / 'zaman'
            env = dict(os.environ, KEMGU_BELLEK_HAVUZU=str(havuz), KEMGU_AGIRLIK182='1',
                       KEMGU_BELLEK_AYRILAN_HEDEF='', KEMGU_ZAMAN_DOSYASI=str(log))
            for ad in ('calistir_arm_smp', 'kurulum_komutlari', 'masa141_ekran'):
                sonuc = subprocess.run(['bash', 'test/zaman_kabuk.sh', ad, '-c',
                                         'cat "$KEMGU_BELLEK_HAVUZU"/*.pay; exit 17'],
                                        env=env, capture_output=True, text=True, timeout=5)
                self.assertEqual(sonuc.returncode, 17, sonuc.stderr)
                self.assertEqual(int(sonuc.stdout.split()[1]), agirliklar()[ad][0])
                self.assertEqual(kullanilan(havuz), (0, 0))
            self.assertEqual([s.split('\t')[3] for s in log.read_text().splitlines()], ['17'] * 3)

    @unittest.skipUnless(os.name == 'posix', 'flock gerekli')
    def test_pay(self):
        with TemporaryDirectory() as td:
            havuz = havuz_kur(Path(td) / 'havuz', 16)
            with pay_al(havuz, 9, 7), pay_al(havuz, 6, 4):
                self.assertEqual(kullanilan(havuz), (15, 11))
                # Bir boyutun bitmesi yeterli. Beklemeyi ilk redden sonra kes.
                with patch('kabul.sleep', side_effect=TimeoutError):
                    for mib, pay in ((1, 2), (2, 1), (0, TOPLAM)):
                        with self.assertRaises(TimeoutError), pay_al(havuz, mib, pay):
                            self.fail('kota aşıldı')
            with pay_al(havuz, 0, TOPLAM):
                self.assertEqual(kullanilan(havuz), (0, TOPLAM))
