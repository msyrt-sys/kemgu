"""Hız kuralının sınırları. Doğal çıkış, ilgisiz PID ve salt metin serbest."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from denetle import bul


class Kural(unittest.TestCase):
    def test_kirmizi(self):
        for kod in (
            "c.run('hesap uzun &', b'pid=1'); c.run('ps', b'1 hazir hesap.elf 2')",
            "c.run('baslat hesap &', b'pid=7'); c.run('sonlandir 7')",
            "c.input('calistir /disk/hesap.elf uzun'); tus(c, 'c', ctrl=True)",
            "c.run('hesap uzun &', b'pid=3'); c.run('sonlandir %3')",
            "c.komut('baslat hesap uzun &', f'pid={i}'.encode()); c.komut(f'oldur -DURDUR {i}')",
            "cevap(s, 'baslat /mnt/agram/hesap.elf uzun &', b'pid=1'); cevap(s, 'sonlandir 1')",
            "oturum=[('baslat hesap uzun &', 'pid=1'), ('oldur -DURDUR 1', '')]",
            "c.run('oncelik 4 hesap uzun yerel &'); c.run('sonlandir 1')",
        ):
            with self.subTest(kod=kod):
                self.assertEqual(list(bul(kod)), [(1, 1)])

    def test_olcum(self):
        kod = """def pay(c):
    def olc(komutlar):
        for i, komut in enumerate(komutlar):
            c.run(komut)
            c.run(f'sonlandir {i}')
    olc(('hesap uzun yerel &', 'oncelik 4 hesap uzun yerel &'))
"""
        self.assertEqual(list(bul(kod)), [(6, 5), (6, 5)])
        self.assertFalse(list(bul(kod.replace('hesap uzun yerel', 'pay170'))))

    def test_pidler(self):
        bas = "c.run('hesap uzun &', f'pid={arka}'); "
        self.assertFalse(list(bul(bas+"c.run(f'sonlandir {on}')")))
        self.assertEqual(list(bul(bas+"c.run(f'on {arka}')")), [(1, 1)])
        self.assertEqual(list(bul(bas+"c.run('ps', f'{on} hazir hesap.elf 1\\n{arka} kosuyor hesap.elf 2')")),
                         [(1, 1)])

    def test_yesil(self):
        for kod in (
            "c.run('hesap uzun surekli &'); c.run('sonlandir 1')",
            "c.run('hesap uzun', b'cikis=0'); c.vurus('c', 'ctrl')",
            "c.run('hesap uzun &', b'pid=1'); c.run('bekle 1'); c.run('sonlandir 1')",
            "c.run('hesap uzun &', b'pid=1'); c.run('sonlandir 2')",
            "c.run('hesap &', b'pid=1'); c.run('ps', b'1 bitti hesap.elf 1')",
            "c.run('hesap &', b'pid=1'); c.run('ps', b'2 hazir hesap.elf 1')",
            "c.run('echo hesap uzun &'); c.run('sonlandir 1')",
            "c.run('hesap 4+3 &'); c.run('sonlandir 1')",
            "def a(): c.run('hesap uzun &')\ndef b(): c.run('sonlandir 1')",
            "# c.run('hesap uzun &')\nc.run('sonlandir 1')",
        ):
            with self.subTest(kod=kod):
                self.assertEqual(list(bul(kod)), [])


if __name__ == '__main__':
    unittest.main()
