"""Taramanın süreyi, atlamayı ve QEMU yürütme kanıtını değerlendirmesini sınar."""
from pathlib import Path
import struct
import unittest

from arm_kilit_kahin import kismi_dogrula
from calisma_dizini import calisma_dizini
from dalga48_yuk import ACILIS, KOK, acilis_olcumleri, tarama_plani, tur_olc
from smp_kahin import bellek_izi_dogrula, kilit_kismi_dogrula


class YukTaramasi(unittest.TestCase):
    def test_plan(self):
        plan = {ad: (sinif, butce, alt) for ad, sinif, butce, alt in tarama_plani(KOK)}
        self.assertEqual(plan['calistir_qemu_smoke'][:2], ('arm-qemu', 60))
        self.assertEqual(plan['calistir_ring3_page_test_x86'][0], 'x86-qemu')
        self.assertIn('calistir_qemu_smoke', plan['calistir_qemu_cekirdek'][2])
        self.assertEqual(plan[ACILIS][0], 'başarım')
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
                             (False, 2, 1, True, '', ()))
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

    def test_kismi_bilet_dogrulugu(self):
        satirlar = [[0] * 64 for _ in range(2)]
        for s in satirlar:
            s[35:38] = [1, 2, 2]
        biletler = [(0,), (1,), (2,), (3,)]
        kismi_dogrula(satirlar, 4, biletler, 6, 4, [2, 3])
        with self.assertRaisesRegex(AssertionError, 'Bilet sırası'):
            kismi_dogrula(satirlar, 4, [*biletler[:3], (2,)], 6, 4, [2, 3])
        with self.assertRaisesRegex(AssertionError, 'bilet ilerlemesi yok'):
            kismi_dogrula(satirlar, 4, biletler, 6, 4, [4, 4])
        with self.assertRaises(AssertionError):
            kismi_dogrula(satirlar, 3, biletler[:3], 5, 3, [1, 2])

    def test_ilerleme_dogruluk_hatasini_gizlemez(self):
        ad = 'calistir_arm_smp_kilit'
        with calisma_dizini(prefix='d50-yuk-test-', soket=False) as td:
            yol = Path(td)
            (yol / 'qemu').mkdir()
            (yol / 'qemu' / f'{ad}.tsv').write_text('arm64\tkvm\tvirt\tvarsayılan\n', encoding='utf-8')
            (yol / 'zaman.tsv').write_text(f'{ad}\t1\t21\t0\n', encoding='utf-8')
            log = yol / 'make.log'
            log.write_text('YUK_ILERLEME tamam\nYUK_ILERLEME sure-siniri\n', encoding='utf-8')
            self.assertEqual(tur_olc(ad, {ad}, yol, 0, 1.0, True), (False, 20, 1, True, 'sure-siniri+tamam', ()))
            self.assertTrue(tur_olc(ad, {ad}, yol, 2, 1.0, True)[0])
            log.write_text('QEMU konuğu geçti\n', encoding='utf-8')
            self.assertTrue(tur_olc(ad, {ad}, yol, 0, 1.0, True)[0])

    def test_x86_kismi_bilet(self):
        ham = bytearray(256 + 2 * 64)
        struct.pack_into("<IIQQ", ham, 0, 106, 104, 10, 1)
        struct.pack_into("<4Q", ham, 128, 102, 1, 1, 0)
        for i in range(2):
            struct.pack_into("<3Q", ham, 256 + i * 64, 1, 0, 0)
        kilit_kismi_dogrula(ham, 2, 1000000)
        struct.pack_into("<Q", ham, 128, 100)
        with self.assertRaisesRegex(AssertionError, "bilet/sayaç"):
            kilit_kismi_dogrula(ham, 2, 1000000)

    def test_x86_kismi_cerceve(self):
        # Sayfa 3'ün sahibi CPU 0, sayfa 4'ün sahibi CPU 1.
        iz = [3 << 8 | 1, 4 << 8 | 3, 3 << 8]
        self.assertEqual(bellek_izi_dogrula(struct.pack("<3Q", *iz), 2, tamam=False), ([1, 0], 2))
        iz[1] = 3 << 8 | 3
        with self.assertRaisesRegex(AssertionError, "iki canlı sahip"):
            bellek_izi_dogrula(struct.pack("<3Q", *iz), 2, tamam=False)

    def test_acilis_iki_derleyicinin_olcumu(self):
        c = ('Süreç derleyicisi: build/kemgu; ölçüm dizini: build/c\n'
             'ACILIS_MEDYAN host=761.0 konuk=552.1 esik=650.0 cekisme=2\n')
        s = ('Süreç derleyicisi: build/codegen; ölçüm dizini: build/s\n'
             'ACILIS_MEDYAN host=740.7 konuk=541.6 esik=650.0 cekisme=2\n')
        self.assertEqual(acilis_olcumleri(c + s), (761.0, 552.1, 740.7, 541.6))
        self.assertEqual(acilis_olcumleri(s + c), (761.0, 552.1, 740.7, 541.6))
        self.assertEqual(acilis_olcumleri(c), ())
        self.assertEqual(acilis_olcumleri(c + s + s.splitlines(keepends=True)[1]), ())


if __name__ == '__main__':
    unittest.main()
