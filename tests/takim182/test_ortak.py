"""Sahte çalışma dizininde üst ve alt yapımın gerçek D84 sözleşmesini sına."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tools/kapi'))
from make_tarifleri import make_programi, tarifleri_oku


class Ortak(unittest.TestCase):
    def test_tek_uretici(self):
        hedefler = ['calistir_x86_surucu_seri', 'calistir_x86_surucu_kabuk']
        tarifler = tarifleri_oku(KOK)
        for ad in hedefler:
            self.assertIn('calistir_kem_os_arm', tarifler[ad].onkosullar)
        with TemporaryDirectory(dir='build') as td:
            yol = Path(td).resolve()
            # Testin make'i gerçek çekirdek üreticisini veya konuğu çağırmaz.
            mk = yol / 'Makefile'
            mk.write_text('''include tests/drivers/mk/182-takim.mk
calistir_kem_os_arm:
	@echo URETIM $(MAKE)
$(D182_ARM):
	+@$(MAKE) -f $(firstword $(MAKEFILE_LIST)) oku
oku:
	@test "$(origin D84_ARM_HAZIR):$(D84_ARM_HAZIR)" = "command line:1"
	@echo OKUNDU
''', encoding='utf-8', newline='')
            env = {k: v for k, v in os.environ.items()
                   if k not in ('MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES', 'D84_ARM_HAZIR')}
            # MAKEFILE_LIST eşlemesi için kökteki adı kullan.
            (yol / 'tests/drivers/mk').mkdir(parents=True)
            parca = Path('tests/drivers/mk/182-takim.mk')
            (yol / parca).write_bytes((KOK / parca).read_bytes())
            sonuc = subprocess.check_output([make_programi(), '-j1', '-f', 'Makefile', *hedefler],
                                             cwd=yol, env=env, text=True)
            self.assertEqual(sonuc.count('URETIM'), 1)
            self.assertEqual(sonuc.count('OKUNDU'), 2)
            self.assertNotIn('D84_ARM_HAZIR', sonuc)
