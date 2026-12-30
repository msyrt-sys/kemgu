"""D-1703. İki kök havuzu doldurur, her kök iki alt make çağırır."""
from collections import Counter
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tools/kosucu'))
from kabul import agirliklar, havuz_kur, istek, kullanilan
from bellek import tablo_oku
from make_tarifleri import make_programi

KOKLER = ('calistir_bm_x86_boru', 'calistir_x86_usb_cok_uc')
ALT = 'calistir_kem_os_arm'
YAPRAK = 'calistir_bm_x86_kabuk'

# İki FIFO ile buluşma. İkinci kök de pay almadan hiçbir çocuk başlayamaz.
# Aynı buluşma yapraklarda da uygulanır. Böylece paylar okunurken iki
# kökün de hâlâ çalıştığını biliyoruz.
TARIF = '''SHELL := $(KABUK)
.SHELLFLAGS = $@ -c
calistir_bm_x86_boru: YON = a
calistir_x86_usb_cok_uc: YON = b
bulus = if test "$(YON)" = a; then echo a > ab; read x < ba; else read x < ab; echo b > ba; fi
calistir_bm_x86_boru calistir_x86_usb_cok_uc:
	+@$(bulus); echo "$$KEMGU_BELLEK_AYRILAN_HEDEF" > kok-$(YON); $(MAKE) YON=$(YON) calistir_kem_os_arm
calistir_kem_os_arm:
	+@echo "$$KEMGU_BELLEK_AYRILAN_HEDEF" > alt-$(YON); $(BOZ) $(MAKE) calistir_bm_x86_kabuk
calistir_bm_x86_kabuk:
	@echo "$$KEMGU_BELLEK_AYRILAN_HEDEF" > yaprak-$(YON); cat "$$KEMGU_BELLEK_HAVUZU"/*.pay > pay-$(YON); $(bulus); exit $(KOD)
'''


@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux ölçüm kabuğu')
class Graf(unittest.TestCase):
    def kos(self, agirlikli, *, boz=False, kod=0):
        with TemporaryDirectory(dir='build') as td:
            yer = Path(td).resolve()
            tablo, plan = tablo_oku(), agirliklar()
            paylar = [istek(ad, plan, tablo) if agirlikli else (0, tablo[ad]) for ad in KOKLER]
            mib = sum(m for _, m in paylar)
            havuz = havuz_kur(yer / 'havuz', mib)
            if agirlikli:
                (havuz / 'agirlik182').touch()
            for ad in ('ab', 'ba'):
                os.mkfifo(yer / ad)
            (yer / 'Makefile').write_text(TARIF, encoding='utf-8', newline='')
            # Gerçek konuk yok. Kabul kodunun QEMU varlık denetimini CI'da da çalıştır.
            (yer / 'qemu-system-aarch64').symlink_to('/bin/false')
            env = {k: v for k, v in os.environ.items() if not k.startswith(('MAKE', 'KEMGU_', 'MFLAGS'))}
            env.update(KABUK=str(KOK / 'test/zaman_kabuk.sh'), KEMGU_BELLEK_HAVUZU=str(havuz),
                       KEMGU_ZAMAN_DOSYASI=str(yer / 'iz'), PATH=str(yer) + os.pathsep + env['PATH'])
            komut = [make_programi(), '-s', '-j2', f'KOD={kod}', *KOKLER]
            if boz:
                komut.append('BOZ=env -u KEMGU_BELLEK_AYRILAN_HEDEF')
            with subprocess.Popen(komut, cwd=yer, env=env, start_new_session=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as p:
                try:
                    cikti, _ = p.communicate(timeout=2 if boz else 5)
                except subprocess.TimeoutExpired:
                    try:
                        if not boz:
                            self.fail('Üst payı devralınmadı, alt make kilitlendi')
                        self.assertEqual(kullanilan(havuz), (mib, sum(x for x, _ in paylar)))
                        self.assertFalse(list(yer.glob('yaprak-*')))
                    finally:
                        os.killpg(p.pid, signal.SIGKILL)
                        p.communicate()
                else:
                    self.assertFalse(boz, 'Bozma kilitlenme üretmedi')
                    self.assertEqual(p.returncode, 2 if kod else 0, cikti)
                    iz = [s.split('\t') for s in (yer / 'iz').read_text().splitlines()]
                    self.assertEqual(Counter(s[0] for s in iz), Counter([*KOKLER, ALT, ALT, YAPRAK, YAPRAK]))
                    self.assertEqual([int(s[-1]) for s in iz if s[0] == YAPRAK], [kod, kod])
                    for yon in 'ab':
                        satir = (yer / f'pay-{yon}').read_text().splitlines()
                        self.assertCountEqual(satir, [f'{m} {x}' for x, m in paylar])
            for yon, ad in zip('ab', KOKLER):
                for kat in (('kok', 'alt') if boz else ('kok', 'alt', 'yaprak')):
                    self.assertEqual((yer / f'{kat}-{yon}').read_text().strip(), ad)
            self.assertEqual(kullanilan(havuz), (0, 0))

    def test_dolu(self):
        for kip in (False, True):
            with self.subTest(agirlikli=kip):
                self.kos(kip)
                self.kos(kip, kod=17)

    def test_kilitlenme(self):
        for kip in (False, True):
            with self.subTest(agirlikli=kip):
                self.kos(kip, boz=True)
