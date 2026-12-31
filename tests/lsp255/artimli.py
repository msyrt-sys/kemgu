"""Her aralıktan sonra sıfırdan taramayla ve bağımsız konumlarla karşılaştır."""
import unittest
from olc import aralik, kaynak, konum
from belge import Belge


class Artimli(unittest.TestCase):
    def test_boy(self):
        b = Belge(kaynak(40000))
        self.assertEqual(len(b.baslar), 800)
        self.assertLessEqual(b.degistir(dict(range=aralik(70, 8, 1), text="y")), 2)
        self.assertEqual(b.dizin[70][0][2], ("y", 8))

    def test_yayilim(self):
        b = Belge('/*😀*/işlev a() {}\r\nişlev b() {}\rişlev c() {}')
        self.assertEqual(b.yer(konum(0, len("/**/")+2)), (0, len("/*😀*/")))
        for i, boy, ek, adlar in [(0, 0, "/* /* */", []), (1, 0, "*/", ["b", "c"]),
                                  (1, 2, '*/r##"\n', []), (2, 0, '"##', ["b", "c"]),
                                  (0, 0, "işlev d() {}\n", ["d", "b", "c"])]:
            b.degistir(dict(range=aralik(i, 0, boy), text=ek))
            taze = Belge("\n".join(b.satir))
            self.assertEqual((b.dizin, b.baslar), (taze.dizin, taze.baslar))
            self.assertEqual([a for a, _, _ in b.ustler()], adlar)
        b.degistir(dict(range=dict(start=konum(0, 0), end=konum(3, 3)), text=""))
        self.assertEqual(b.baslar, [0, 1])
        b.degistir(dict(text=""))
        self.assertEqual(b.baslar, [])


if __name__ == "__main__":
    unittest.main()
