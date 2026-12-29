"""Yavaş ve hızlı konukta aynı kâhinlere sağlam ve bozuk gözlem ver."""
from contextlib import contextmanager
import math
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import wave

from bekle import BeklemeAsimi, bekle, konak_bekle, konuk_tiki, tik_bekle, vcpu_bekle
from dalga33_pencere_kahin import git
from dalga42_masaustu_kahin import tus_bekle
from dalga43_gorev import yuk_sec
from dalga57_olcum import konuk_olc
from genis189 import BASLIK, durumlar, hedefler, kaydet
import gorunum139
from muzik189 import konuk_pcm, ses_kontrol


@contextmanager
def sanal(hiz):
    # HLT'de vCPU saati sabit, UART yanıltıcı biçimde hareketli.
    t = [0.]
    p = SimpleNamespace(poll=lambda: None, kemgu_iz=(lambda: 0., lambda _: int(t[0]*100)))

    def uyu(sn):
        t[0] += sn

    @konuk_tiki
    def tik():
        return int(t[0]*hiz)

    with patch('bekle.time.monotonic', lambda: t[0]), patch('bekle.time.sleep', uyu):
        yield p, tik, t


class Olcum(unittest.TestCase):
    def test_saatler(self):
        for hiz in (60, 300):
            with self.subTest(hiz=hiz), sanal(hiz) as (p, tik, t):
                self.assertGreaterEqual(tik_bekle(tik, 3100, sure=60, surec=p, aralik=.4), 3100)
                self.assertLessEqual(t[0], 55)
                t[0] = 0
                with self.assertRaises(BeklemeAsimi):
                    tik_bekle(lambda: min(tik(), 3099), 3100, sure=60, surec=p, aralik=.4)
                self.assertLessEqual(t[0], 55)
                t[0] = 0
                with self.assertRaises(BeklemeAsimi):
                    tik_bekle(lambda: 0, 3100, sure=60, surec=p)
                self.assertEqual(t[0], 15)
                with self.assertRaises(BeklemeAsimi):
                    konak_bekle('konak', lambda: False, sure=1, surec=p)
                self.assertEqual(t[0], 16)
                p.kemgu_iz = lambda: t[0]/2, lambda _: 0
                with self.assertRaises(BeklemeAsimi):
                    vcpu_bekle('iş', lambda: False, sure=2, surec=p, aralik=.25)
                self.assertEqual(t[0], 20)

    def test_yanlis_saat(self):
        with sanal(100) as (p, tik, _):
            for islev in (bekle, konak_bekle, vcpu_bekle):
                with self.assertRaises(ValueError):
                    islev('yanlış', tik, surec=p)
            with self.assertRaises(ValueError):
                bekle('yanlış', lambda: True, saat=tik)
            with self.assertRaises(ValueError):
                vcpu_bekle('izsiz', lambda: True, surec=None)
            with self.assertRaises(AssertionError):
                tik_bekle(iter([5, 4]).__next__)
            for yanlis in (True, .5, -1):
                with self.assertRaises(ValueError):
                    tik_bekle(lambda: yanlis)
            with self.assertRaises(TypeError):
                tik_bekle(tik, saat=p.kemgu_iz[0])

    def test_oz(self):
        for sure in (0, 30):
            def olc(ms=sure, tepe=1296608, damga=(20, 21, 21+sure//10, 27)):
                konuk_olc('sanal', 'x86_64', [(ms, tepe)]*3, 1200000, 8388608, tikler=[damga]*3)
            olc()
            for boz in (dict(tepe=1), dict(tepe=8388609), dict(ms=-1), dict(damga=(1, 1, 1, 1)),
                        dict(damga=(20, 21, 20, 27)), dict(ms=5000, damga=(0, 1, 501, 502))):
                with self.assertRaises(AssertionError):
                    olc(**boz)
        with self.assertRaises(AssertionError):
            konuk_olc('sanal', 'aarch64', [(0, 1)]*3, 1, 2)

    def test_fare(self):
        for hiz in (60, 300):
            for kayip in (False, True):
                with sanal(hiz) as (p, tik, _):
                    konum = {'ksv_fare_x': 237, 'ksv_fare_y': 193}
                    iz, olay = [], []
                    def gonder(c, tur, axis, value):
                        self.assertEqual((tur, axis, value), ('rel', 'x', -1))
                        if not kayip:
                            olay.append((tik()+3, value))

                    def sayi(ad):
                        if olay and tik() >= olay[0][0]:
                            konum['ksv_fare_x'] += olay.pop()[1]
                        return konum[ad]

                    c = SimpleNamespace(p=p, sayi=sayi, output=lambda: b'')
                    with patch('dalga33_pencere_kahin.fare_olayi', gonder):
                        def dene():
                            git(c, 236, 193, izle=lambda *x: iz.append(x))
                        if kayip:
                            with self.assertRaises(BeklemeAsimi):
                                dene()
                        else:
                            dene()
                            self.assertEqual(iz, [('x', 237, -1, 236)])

    def test_smp(self):
        import smp_kahin
        for hiz in (60, 300):
            for kayip in (False, True):
                with sanal(hiz) as (p, tik, _):
                    def sayac(q, w, adres):
                        return 0 if kayip and adres == 80 else tik()
                    q = SimpleNamespace(call=lambda _: None)
                    with patch('smp_kahin.seri_oku', return_value=b'UEFI_HAZIR\n'), patch(
                            'smp_kahin.tik_kayitlari', return_value=[0, 64]), patch('smp_kahin.sayac', sayac):
                        if kayip:
                            with self.assertRaisesRegex(AssertionError, 'çekirdek tık farkları'):
                                smp_kahin.tik(q, p, None, None, {}, 2)
                        else:
                            smp_kahin.tik(q, p, None, None, {}, 2)
                            self.assertGreaterEqual(tik(), 150)

    def test_zamanli_is(self):
        from dalga31_zaman_kahin import baslangic, zamanli_isi_bekle
        for hiz in (60, 300):
            for vade in (10, 60):
                with sanal(hiz) as (p, tik, _):
                    c = SimpleNamespace(p=p, ser=None, expected=b'', sayi=lambda _: tik(),
                                        output=lambda: b'vakit' if tik() >= vade else b'')
                    if vade < 30:
                        with self.assertRaises(AssertionError):
                            zamanli_isi_bekle(c, b'vakit', baslangic(c), 30)
                    else:
                        zamanli_isi_bekle(c, b'vakit', baslangic(c), 30)

    def test_ilk_kare(self):
        from bosta106 import kuyruk_ilk_kareden_once
        for hiz in (60, 300):
            with sanal(hiz) as (p, tik, _):
                eski = b'PANIK: eski\n'
                s = SimpleNamespace(seri=SimpleNamespace(read_bytes=lambda: eski), konum=len(eski))
                q = SimpleNamespace(call=lambda _: None)
                def dene(kuyruk):
                    with patch('bosta106.sayac', return_value=kuyruk), patch(
                            'bosta106.bellek', lambda *_: bytes([int(tik() >= 3)])):
                        kuyruk_ilk_kareden_once(s, q, None, {'avk_sahip': 1}, p)
                dene(1)
                with self.assertRaisesRegex(AssertionError, 'kuyruk ilk kareden sonra'):
                    dene(0)
                s.seri.read_bytes = lambda: eski + b'PANIK: dizi buyutulemedi\n'
                with self.assertRaisesRegex(AssertionError, 'dizi buyutulemedi'):
                    dene(1)

    def test_ps2(self):
        for hiz in (60, 300):
            for kayip in (False, True):
                with sanal(hiz) as (p, tik, _):
                    # Halka sarıldığında önce E0, üç tik sonra asıl tuş gelir.
                    gelen = []
                    def oku(adres, boy):
                        i = 1023 if not gelen else int(tik() >= 3 and not kayip)
                        return struct.pack('<QQ', i, i)
                    c = SimpleNamespace(p=p, sayi=lambda _: 1, mem=oku,
                                        tus_gonder=lambda *a: gelen.append(a))
                    if kayip:
                        with self.assertRaises(BeklemeAsimi):
                            tus_bekle(c, 'down', True)
                    else:
                        tus_bekle(c, 'down', True)
                        self.assertGreaterEqual(tik(), 3)
                    self.assertEqual(gelen, [('down', True)])

    def test_gorev(self):
        for hiz in (60, 300):
            for kayip in (False, True):
                with sanal(hiz) as (p, tik, _):
                    secim = [3]
                    def tus(c, ad):
                        if ad == 'down' and tik() >= 3 and not kayip:
                            secim[0] = 4
                    def hucre(c, x, y, metin):
                        def oku():
                            if (x, y) == gorunum139.kutu(1280, 800):
                                return 'hata' if tik() < 3 else ' '*16
                            return '>' if (x, y) == gorunum139.hucre(2, 5, secim[0]) else ' '
                        bekle('hücre', oku, lambda s: s == metin, surec=p)
                    with patch('dalga43_gorev.tus_vur', tus), patch('dalga43_gorev.uygulama_hucre', hucre):
                        if kayip:
                            with self.assertRaises(BeklemeAsimi):
                                yuk_sec(None)
                        else:
                            yuk_sec(None)
                            self.assertEqual(secim, [4])

    def test_ses(self):
        parcalar = [('a.wav', 4, 500, 600), ('b.wav', 1, 750, 850), ('c.wav', 1, 1000, 1100)]
        def ton(sol, sag):
            # 960 karede bütün frekanslar tam dönem sayısına ulaşır.
            return b''.join(struct.pack('<hh', round(4500*math.sin(math.tau*sol*i/48000)),
                                        round(5400*math.sin(math.tau*sag*i/48000))) for i in range(960))
        a, b, c = [ton(x, y) for _, _, x, y in parcalar]
        for kayma in (0, 537):
            with TemporaryDirectory(dir='build') as td:
                yol = Path(td)/'ses.wav'
                def dene(son):
                    with wave.open(str(yol), 'wb') as f:
                        f.setparams((2, 2, 48000, 0, 'NONE', ''))
                        f.writeframes(a*10 + bytes(kayma*4) + b*50 + son)
                    ses_kontrol(yol, 'hda', parcalar, [192000, 48000, 48000])
                dene(c*50)
                for eksik in (c*27, c*49, (c*50)[:-4], c*24 + bytes(len(c)) + c*25):
                    with self.assertRaises(AssertionError):
                        dene(eksik)
                kayit = struct.pack('<B23xQ8xI', 0, 4096, 47999)
                with self.assertRaises(AssertionError):
                    konuk_pcm(SimpleNamespace(sayi=lambda _: 1, mem=lambda *_: kayit), 'hda', parcalar[1])

    def test_kayit(self):
        adlar = {'dalga43-gorev', 'dalga45-muzik', 'calistir_dalga36_fare', 'dalga43-kilit', 'dalga56-oz'}
        self.assertTrue(adlar <= hedefler())
        with TemporaryDirectory(dir='build') as td:
            rapor, kok = Path(td)/'son.tsv', Path(td)/'kayit'
            gun = 86400 * 10**9
            simdi = 20000 * gun
            def yaz(rc, ad, yas, durum='tarif'):
                rapor.write_text(f'{BASLIK}\ndalga45-muzik\t{rc}\t3.5\t{durum}\n', encoding='utf-8')
                os.utime(rapor, ns=(simdi-yas*gun,)*2)
                return kaydet(rapor, kok, ad, adlar, simdi)
            self.assertEqual(yaz(0, 'yeni', 2), 1)
            self.assertEqual(yaz(0, 'eski', 5, 'ortak'), 1)
            self.assertEqual(yaz(2, 'hata', 0), 0)
            self.assertEqual(yaz(0, 'atlama', 0, 'çalışmadı'), 0)
            for ek, durum in [(0, 'güncel'), (6, 'BAYAT')]:
                s = list(durumlar(kok, adlar, simdi+ek*gun, 7))
                self.assertEqual(sum(d == 'KAYIT YOK' for _, _, _, d in s), 4)
                self.assertEqual(next(r[2:] for r in s if r[0] == 'dalga45-muzik'), ('yeni', durum))
            with self.assertRaises(ValueError):
                yaz(0, 'yarın', -1)


if __name__ == '__main__':
    unittest.main(argv=['genis189'], verbosity=2, buffer=True)
