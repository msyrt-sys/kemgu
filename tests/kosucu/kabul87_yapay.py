"""Örnekleme gürültüsü, ısınma ve yeniden açılış için bağımsız günlükler."""
import random
import unittest

from kabul_egilim import karar


def gunluk(sizinti=0, n=1440):
    r = random.Random(87)
    return [dict(tur=i, gecen_sn=60*i, konuk_ms=60000*i, oturum='a', cpu_us=5000*i, pid=3,
                 cekirdek_heap=1048576+min(i, 60)*8192+r.randint(-512, 512)+i*sizinti,
                 bos_cerceve=70000+r.randint(-3, 3), acik_fd=4, tcp_yuva=0, soket=0)
            for i in range(1, n+1)]


class Kabul(unittest.TestCase):
    def test_gurultu(self):
        o = karar(gunluk(), 1440)
        self.assertEqual((o['durum'], o['ornek']), ('YEŞİL', 1380))
        print('Gürültü', o['durum'], o['tur_basina']['cekirdek_heap'])

    def test_sizinti(self):
        for n in (120, 1440):
            o = karar(gunluk(64, n), n)
            self.assertEqual(o['durum'], 'KIRMIZI')
            self.assertIn('cekirdek_heap', o['sorun'])
            print('64 bayt/tur', n, o['durum'], o['tur_basina']['cekirdek_heap'])

    def test_eksi_yon(self):
        veri = gunluk()
        for v in veri:
            v['bos_cerceve'] -= v['tur']
        self.assertEqual(karar(veri, 1440)['sorun'], ['bos_cerceve'])

    def test_kesinti(self):
        for ad, deger in [('konuk_ms', 1), ('oturum', 'yeni'), ('cpu_us', 0), ('pid', 4),
                          ('tur', 7), ('gecen_sn', 13), ('gecen_sn', 840)]:
            veri = gunluk(n=120)
            veri[12][ad] = deger
            with self.assertRaises(ValueError):
                karar(veri, 120)
        with self.assertRaises(ValueError):
            karar(gunluk(n=119), 120)

    def test_kisa(self):
        self.assertEqual(karar(gunluk(n=10), 10)['durum'], 'KISA')

    def test_sabit_ve_artan(self):
        for ad in ('acik_fd', 'tcp_yuva', 'soket'):
            veri = gunluk()
            for v in veri:
                v[ad] = v['tur']
            self.assertEqual(karar(veri, 1440)['sorun'], [ad])


if __name__ == '__main__':
    unittest.main()
