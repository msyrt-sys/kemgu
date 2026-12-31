"""Biçimleyicinin boşluk, metin, yinelenebilirlik ve derleme sözleşmesi."""
from pathlib import Path
import tempfile
import unittest

from depo import bicimle, derle

GIRDI = '''işlev main()->tam32{
  //  yorum   }
// yıldız

değişken s:metin=r##"a=1,   b
   { } // "##; /* /* } */ iç */
ver 20+22;
}'''
CIKTI = '''işlev main() -> tam32 {
  //  yorum   }
// yıldız

    değişken s: metin = r##"a=1,   b
   { } // "##; /* /* } */ iç */
    ver 20 + 22;
}'''


class Bicim(unittest.TestCase):
    def denetle(self, bicim):
        for son in ("\n", "\r\n"):
            veri = GIRDI.replace("\n", son).encode()
            yeni = bicim(veri)
            self.assertEqual(yeni, CIKTI.replace("\n", son).encode())
            self.assertEqual(yeni, bicim(yeni))
        for veri in (b"", b"\n\n", b"@  =1", b"/* son", b' "a  ,b" //  {}'):
            self.assertEqual(bicim(veri), veri.lstrip(b" "))

    def ir_denetle(self, bicim):
        with tempfile.TemporaryDirectory(dir="build") as td:
            kok = Path(td)
            def ir(veri):
                (kok / "ana.kem").write_bytes(veri)
                rc, kod = derle(kok, "ana.kem")
                self.assertEqual(rc, 0)
                return kod
            veri = GIRDI.encode()
            self.assertEqual(ir(veri), ir(bicim(veri)))

    def test_bicim(self):
        self.denetle(bicimle)

    def test_ir(self):
        self.ir_denetle(bicimle)

    def test_bozma(self):
        # Her yanlış dönüşümün ayrı bir denetimi düşürdüğünü de doğrula.
        for kural, boz, denetim in (
            ("yorum", lambda b: b.replace(b"  yorum", b"yorum"), self.denetle),
            ("boş satır", lambda b: b.replace(b"\n\n", b"\n"), self.denetle),
            ("girinti", lambda b: b.replace(b"    ver", b"ver"), self.denetle),
            ("ikinci tur", lambda b: b + b"\n" if b"20 + 22" in b else b, self.denetle),
            ("LLVM", lambda b: b.replace(b"22;", b"23;"), self.ir_denetle),
        ):
            def hatali(veri):
                sonuc = bicimle(veri)
                if kural == "ikinci tur" and veri != sonuc:
                    return sonuc
                return boz(sonuc)
            with self.subTest(kural=kural), self.assertRaises(AssertionError):
                denetim(hatali)


if __name__ == "__main__":
    unittest.main()
