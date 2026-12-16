"""Taramanın süreyi, atlamayı ve QEMU yürütme kanıtını değerlendirmesini sınar."""
from pathlib import Path
import unittest

from calisma_dizini import calisma_dizini
from dalga48_yuk import KOK, tarama_plani, tur_olc


class YukTaramasi(unittest.TestCase):
    def test_plan(self):
        plan = {ad: (sinif, butce, alt) for ad, sinif, butce, alt in tarama_plani(KOK)}
        self.assertEqual(plan['calistir_qemu_smoke'][:2], ('arm-qemu', 60))
        self.assertEqual(plan['calistir_ring3_page_test_x86'][0], 'x86-qemu')
        self.assertIn('calistir_qemu_smoke', plan['calistir_qemu_cekirdek'][2])
        self.assertNotIn('calistir_arena_test', plan)
        self.assertNotIn('calistir_spark_imaj_denetimi', plan)
        self.assertNotIn('calistir_bm_x86_nic_matris', plan)

    def test_tur(self):
        with calisma_dizini(prefix='d49-yuk-test-', soket=False) as td:
            yol = Path(td)
            (yol / 'qemu').mkdir()
            kayit = yol / 'qemu/kapi.tsv'
            kayit.write_text('x86_64\ttcg\tpc\tvarsayılan\n', encoding='utf-8')
            (yol / 'zaman.tsv').write_text('kapi\t1\t3\t0\nalt\t3\t10\t0\n', encoding='utf-8')
            log = yol / 'make.log'
            log.write_text('C geçti\nself geçti\n', encoding='utf-8')
            self.assertEqual(tur_olc('kapi', {'kapi', 'alt'}, yol, 0, 1.0, True),
                             (False, 2, 1, True))
            log.write_text('QEMU konuğu geçti (7 girdi atlandı)\n', encoding='utf-8')
            self.assertFalse(tur_olc('kapi', {'kapi'}, yol, 0, 1.0, True)[0])
            self.assertTrue(tur_olc('kapi', {'kapi'}, yol, 2, 1.0, True)[0])
            self.assertTrue(tur_olc('kapi', {'kapi'}, yol, 0, 0.4, True)[0])
            log.write_text('QEMU yok: atlandı\n', encoding='utf-8')
            self.assertTrue(tur_olc('kapi', {'kapi'}, yol, 0, 1.0, True)[0])
            log.write_text('ATLANDI (OVMF bulunamadı)\n', encoding='utf-8')
            self.assertTrue(tur_olc('kapi', {'kapi'}, yol, 0, 1.0, True)[0])
            log.write_text('make rc=0\n', encoding='utf-8')
            kayit.unlink()
            self.assertTrue(tur_olc('kapi', {'kapi'}, yol, 0, 1.0, True)[0])


if __name__ == '__main__':
    unittest.main()
