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
from kabul import (TOPLAM, TEK_KONUK, agirliklar, havuz_kur, havuz_ortami, istek,
                   kapasite, kullanilan, pay_al)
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
        self.assertEqual(max(bellek.values()), 12288)
        self.assertEqual(en_buyuk, 6144 + 1024)
        self.assertLessEqual(en_buyuk, kapasite(16384, 0))
        for ad, mib in TEK_KONUK.items():
            self.assertEqual(istek(ad, plan, bellek)[1], mib + 1024)
            with self.assertRaises(ValueError):
                istek(ad, plan, {ad: bellek[ad] + 1})
        iki = 'calistir_bm_x86_ag_iki'
        self.assertEqual(istek(iki, plan, bellek)[1], bellek[iki] + 1024)

    def test_havuz(self):
        with TemporaryDirectory() as td:
            for mib in (14000, 16384, 32000):
                yol = Path(td) / str(mib)
                bilgi = {"is": 8, "kullanilabilir_mib": mib}
                env = havuz_ortami(yol, bilgi, agirlikli=True)
                self.assertEqual(env, {"KEMGU_BELLEK_HAVUZU": str(yol.resolve())})
                self.assertTrue((yol / "agirlik182").is_file())
                alt = yol / "alt"
                havuz_ortami(alt, bilgi)
                self.assertFalse((alt / "agirlik182").exists())
                self.assertEqual(int((yol / 'kapasite').read_text()), min(16384, mib) - 2048)

    def test_matris_tek_konuk(self):
        from make_tarifleri import tarifleri_oku
        tarif = tarifleri_oku(KOK)
        for ad in TEK_KONUK:
            nic = ad.endswith('nic_matris')
            kabuk = 'bm_x86_nic_harness.sh' if nic else 'bm_x86_surec_harness.sh'
            komut = tarif[ad].komut
            self.assertIn(kabuk, komut)
            self.assertNotIn('&', komut)
            kod = (KOK / 'test' / kabuk).read_text(encoding='utf-8')
            turlar = [s.strip() for s in kod.splitlines() if s.strip().startswith('tur ')]
            self.assertEqual(turlar, ['tur build/codegen "$@"' if nic else 'tur build/codegen'])
            if nic:
                kod = kod.split('== matris ]]; then')[1].split('    else')[0]
                self.assertNotIn('&', kod)
                self.assertIn('e1000_kahin.py', kod)
                kahin = 'e1000_kahin'
            else:
                kahin = 'pc21_matris' if ad.endswith('pc_genis') else 'pc_matris'
                self.assertIn('SUREC_KAHIN=' + kahin, komut)
            betik = (KOK / 'tests/qemu' / (kahin + '.py')).read_text(encoding='utf-8')
            self.assertEqual(betik.count('with boot('), 1)
            self.assertNotRegex(betik, r'Executor|multiprocessing|Thread\(|Popen\(')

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
            havuz = Path(td).resolve() / 'havuz'
            havuz_ortami(havuz, {"kullanilabilir_mib": 8192}, agirlikli=True)
            log = havuz / 'zaman'
            env = dict(os.environ, KEMGU_BELLEK_HAVUZU=str(havuz),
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

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux ölçüm kabuğu')
    def test_duz_kip_alt_kapi(self):
        # [D-1703] Havuz tek paylık. Alt kapı ikinci pay isterse sonsuza dek bekler.
        from make_tarifleri import make_programi
        with TemporaryDirectory(dir='build') as td:
            kok = Path(td).resolve()
            havuz = havuz_kur(kok / 'havuz', 1024)
            env = {k: v for k, v in os.environ.items()
                   if k not in ('MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES', 'MAKELEVEL',
                                'KEMGU_BELLEK_AYRILAN_HEDEF')}
            env.update(KEMGU_BELLEK_HAVUZU=str(havuz), KEMGU_ZAMAN_DOSYASI=str(kok / 'zaman'),
                       KABUK=str(KOK / 'test/zaman_kabuk.sh'))
            # Payı QEMU'nun varlığı açar. CI'da QEMU yok, yalnız adı arandığı için boş dosya yeter.
            (kok / 'bin').mkdir()
            (kok / 'bin/qemu-system-x86_64').touch(0o755)
            env['PATH'] = f"{kok / 'bin'}{os.pathsep}{env['PATH']}"
            (kok / 'Makefile').write_text('''SHELL := $(KABUK)
.SHELLFLAGS = $@ -c
calistir_x86_usb_cok_uc:
	+@$(MAKE) calistir_kem_os_arm
calistir_kem_os_arm:
	@test "$$KEMGU_BELLEK_AYRILAN_HEDEF" = calistir_x86_usb_cok_uc && ls "$$KEMGU_BELLEK_HAVUZU"/*.pay
''', encoding='utf-8', newline='')
            with subprocess.Popen([make_programi(), '-s', 'calistir_x86_usb_cok_uc'], cwd=kok, env=env,
                                  start_new_session=True, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True) as p:
                try:
                    cikti, _ = p.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    import signal
                    os.killpg(p.pid, signal.SIGKILL)
                    raise
            self.assertEqual(p.returncode, 0, cikti)
            self.assertEqual(cikti.count('.pay'), 1, cikti)
            self.assertEqual(kullanilan(havuz), (0, 0))

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux ölçüm kabuğu')
    def test_alt_yapim(self):
        # Gerçek iş sunucusunda iki kök. Seri çocuk payını kendisi alır.
        # Hassas kapının çocuğu ise üstteki tek payı miras almalı.
        from make_tarifleri import make_programi
        with TemporaryDirectory(dir='build') as td:
            kok = Path(td).resolve()
            havuz = kok / 'havuz'
            havuz_ortami(havuz, {"kullanilabilir_mib": 16384}, agirlikli=True)
            log = kok / 'zaman'
            env = {k: v for k, v in os.environ.items()
                   if k not in ('MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES', 'MAKELEVEL',
                                'KEMGU_BELLEK_AYRILAN_HEDEF')}
            env.update(KEMGU_BELLEK_HAVUZU=str(havuz),
                       KEMGU_ZAMAN_DOSYASI=str(log))
            (kok / 'Makefile').write_text('''SHELL := $(KABUK)
.SHELLFLAGS = $@ -c
calistir_x86_surucu_seri:
	+@$(MAKE) masa141_masa
masa141_masa:
	@test "$$KEMGU_BELLEK_AYRILAN_HEDEF" = "$@"
calistir_arm_smp:
	+@$(MAKE) alt
alt:
	@test "$$KEMGU_BELLEK_AYRILAN_HEDEF" = calistir_arm_smp
''', encoding='utf-8', newline='')
            env['KABUK'] = str(KOK / 'test/zaman_kabuk.sh')
            komut = [make_programi(), '-j2', 'calistir_x86_surucu_seri', 'calistir_arm_smp']
            with subprocess.Popen(komut, cwd=kok, env=env, start_new_session=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as p:
                try:
                    cikti, _ = p.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    import signal
                    os.killpg(p.pid, signal.SIGKILL)
                    raise
                self.assertEqual(p.returncode, 0, cikti)
            satir = [s.split('\t') for s in log.read_text().splitlines()]
            self.assertEqual(len(satir), 4)
            tur = {ad: (float(bas), float(son)) for ad, bas, son, kod in satir if kod == '0'}
            ilk, son = tur['calistir_arm_smp']
            self.assertLessEqual(ilk, tur['alt'][0])
            self.assertGreaterEqual(son, tur['alt'][1])
            a, b = tur['masa141_masa']
            self.assertTrue(son <= a or b <= ilk)
            self.assertEqual(kullanilan(havuz), (0, 0))

    def test_sira(self):
        from kabul import oncelik_suresi
        from make_tarifleri import tarifleri_oku
        from uzun_once import sirali_hedefler, taramalari_bol
        self.assertGreater(oncelik_suresi(1, (2, 1024), 8, 14336),
                           oncelik_suresi(1, (1, 1024), 8, 14336))
        self.assertGreater(oncelik_suresi(1, (1, 4096), 8, 14336),
                           oncelik_suresi(1, (1, 1024), 8, 14336))
        tarif = tarifleri_oku(KOK)
        with TemporaryDirectory(dir="build") as td:
            tum, sira = sirali_hedefler(tarif, Path(td) / "gecmis")
            self.assertCountEqual(tum, sira)
            tek = {ad for ad, (pay, _, _) in agirliklar().items() if pay == TOPLAM}
            self.assertEqual(set(sira[-5:]), tek | {"calistir_arm_masa_eslik"})
            # Yalnız listeyi üret. Gerçek takımı çağırma.
            komut = ["make", "-k", *sira, "test_tumu"]
            yeni = taramalari_bol(komut, 3, Path(td))
            self.assertEqual(yeni.count("kesinti93"), 1)
            self.assertLess(yeni.index("kesinti93"), yeni.index("calistir_bm_x86_acilis_suresi"))
            self.assertEqual([ad for ad in yeni if ad in tum], list(sira))
