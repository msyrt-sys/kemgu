"""Sonlu çeşit derinliği ve büyüyen tip parametresi çevrimleri için ayrı tanıklar."""
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, "test/buyume124")
from aile import kaynak


def ornekler():
    for n in (24, 25, 26, 28, 64, 100):
        yield str(n), kaynak("çeşit", n, True)["ana.kem"], False
    bas = "yapı Kutu<T> { d: Dizi<T>; }\n"
    son = "\nişlev f(a: A<tam32>) -> tam32 { ver 0; }\nişlev main() -> tam32 { ver 0; }\n"
    for ad, yuk, ret in [
        ("sabit", "Kutu<A<T>>", False), ("sıfırla", "Kutu<A<tam32>>", False),
        ("sil", "Dizi<A<seçimlik<T>>>", False), ("adres", "&A<seçimlik<T>>", False),
        ("argüman-sil", "Kutu<A<Dizi<T>>>", False),
        ("büyüt", "Kutu<A<seçimlik<T>>>", True),
        ("sonuç", "Kutu<A<sonuç<T,tam32>>>", True),
    ]:
        yield ad, bas + "çeşit A<T> { N(" + yuk + "), E }" + son, ret
    for ad, arg, ret in [("karşılıklı", "T", False), ("dolaylı", "seçimlik<T>", True)]:
        yield ad, (bas + "çeşit A<T> { N(Kutu<B<T>>), E }\n"
                    + "çeşit B<T> { M(Kutu<A<" + arg + ">>), F }" + son), ret
    for ad, arg, ret in [("değiştir", "U,T", False), ("sona-er", "tam32,seçimlik<T>", False),
                          ("dön", "U,seçimlik<T>", True)]:
        yield ad, (bas + "çeşit A<T,U> { N(Kutu<A<" + arg + ">>), E }" +
                   son.replace("A<tam32>", "A<tam32,tam64>")), ret


def sina(x):
    with tempfile.TemporaryDirectory(dir="build/oneri") as td:
        for ad, metin, ret in ornekler():
            yol = Path(td, ad + ".kem")
            yol.write_text(metin, encoding="utf-8", newline="")
            a, b, c = [subprocess.run([x, "--" + kip, yol], capture_output=True, timeout=15)
                       for kip in ("checkdump", "check", "llvm")]
            if ret:
                ok = (a.stdout.startswith(b"T050\t") and b"[T050]" in b.stderr and
                      c.stderr == a.stdout.replace(b"\t", b" ") and not c.stdout)
            else:
                ok = a.stdout == b"OK\n" and b"target triple" in c.stdout
            if not ok or (a.returncode, b.returncode, c.returncode) != (0, int(ret), int(ret)):
                raise ValueError((ad, a.stdout[:160], b.stderr[:160], c.returncode, c.stderr[:160]))
            print(ad, a.stdout.decode().strip())


if __name__ == "__main__":
    sina(sys.argv[1])
