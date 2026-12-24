"""İki bağımsız hedefin gerçek make tariflerini küçük kapılarla sına."""
import csv
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


KOK = Path(__file__).resolve().parents[2]


class SurucuRaporu(unittest.TestCase):
    def setUp(self):
        gecici = tempfile.TemporaryDirectory(dir=KOK / 'build')
        self.addCleanup(gecici.cleanup)
        self.kok = Path(gecici.name)
        for ad in ('test/zaman_kabuk.sh', 'tools/kosucu/surucu_raporu.py',
                   'tools/kapi/make_tarifleri.py', 'tools/kapi/kayit_denetimi.py'):
            (self.kok/ad).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(KOK/ad, self.kok/ad)
        (self.kok/'tests/drivers').mkdir(parents=True)
        (self.kok/'tests/drivers/Makefile.drivers').touch()
        kaynak = (KOK/'Makefile').read_text(encoding='utf-8')
        zaman = kaynak[kaynak.index('ifneq ($(ZAMAN_KAYDI),)'):].split('endif', 1)[0] + 'endif\n'
        tarif = kaynak[kaynak.index('.PHONY: test_surucu_genis test_dayaniklilik'):]
        (self.kok/'Makefile').write_text(zaman + '''
BUILD := build
D84_KISA := calistir_surucu84_temel calistir_surucu84_masa calistir_surucu84_uygulama
D84_TEMEL := dalga84-iyi dalga84-ortak
D84_UZUN := dalga84-saat
test_tumu:
\t@exit 99
build:
\t@mkdir -p build
calistir_ortak_hazirlik:
\t@true
calistir_surucu84_temel: calistir_ortak_hazirlik
\t+@$(MAKE) $(D84_TEMEL)
dalga84-ortak: dalga84-iyi
dalga84-iyi calistir_surucu84_uygulama dalga84-saat:
\t@sleep 0.02
calistir_surucu84_masa:
\t@true
\t@exit 7
calistir_surucu84_uzun:
\t+@$(MAKE) $(D84_UZUN)
''' + tarif, encoding='utf-8')

    def kos(self, ad, rc):
        sonuc = subprocess.run(['make', '-k', '-j2', 'test_'+ad], cwd=self.kok,
                               text=True, capture_output=True, timeout=15)
        self.assertEqual(sonuc.returncode, rc, sonuc)
        self.assertNotIn('jobserver unavailable', sonuc.stderr)
        with (self.kok/'build'/(ad+'.tsv')).open(encoding='utf-8') as f:
            return {r['hedef']: r for r in csv.DictReader(f, delimiter='\t')}

    def test_kirmizi_sonrasi(self):
        rapor = self.kos('surucu_genis', 2)
        self.assertEqual(rapor['calistir_ortak_hazirlik']['rc'], '0')
        self.assertEqual(rapor['calistir_surucu84_masa']['rc'], '7')
        self.assertEqual(rapor['calistir_surucu84_uygulama']['rc'], '0')
        self.assertEqual(rapor['dalga84-ortak']['durum'], 'ortak')
        self.assertGreater(float(rapor['dalga84-iyi']['sure_sn']), 0)
        self.assertNotIn('dalga84-saat', rapor)

    def test_uzun_ayri(self):
        rapor = self.kos('dayaniklilik', 0)
        self.assertEqual(set(rapor), {'dalga84-saat', 'calistir_surucu84_uzun'})
        self.assertEqual(rapor['dalga84-saat']['rc'], '0')


if __name__ == '__main__':
    unittest.main()
