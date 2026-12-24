"""Aynı altı küçük hesabı KEMGU ve karşılaştırma diliyle çalıştır."""

from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from ortak import derle, kos, oku

KEMGU = """
kullan stdlib::metin::{esit_mi};
kullan stdlib::arama::{alt_sinir};

işlev ikinci<T>(a: T, b: T) -> T { ver b; }
işlev ilk(d: &Dizi<tam32>) -> tam32 { ver dizi_al(d, 0); }

işlev main() -> tam32 {
    eğer esit_mi("ab", metin_birlestir("a","b")) { yazdir_tam(1); }
    değilse { yazdir_tam(0); }
    değişken x: dtam8 = 255;
    x = x + 1;
    yazdir_tam(x olarak tam32);
    değişken y: tam32 = 2147483647;
    yazdir_tam(y + 1);
    yazdir_tam(ikinci(3, 7));
    değişken d: Dizi<tam32> = [9, 12, 12, 15];
    yazdir_tam(alt_sinir(d, 12));
    yazdir_tam(ilk(&d));
    ver 0;
}
"""

# Dil, kaynak, derleyici, çalıştırıcı, iki tarafta beklenen çıktılar.
ORNEKLER = [
    (
        "Java",
        "Esit.java",
        """class Esit {
    public static void main(String[] args) {
        System.out.println("ab".equals(new String("ab")) ? 1 : 0);
    }
}""",
        [],
        ["java", "Esit.java"],
        "1",
        "1",
    ),
    (
        "C",
        "bayt.c",
        r"""#include <stdint.h>
#include <stdio.h>
int main(void) {
    uint8_t x = 255;
    x = (uint8_t)(x + 1);
    printf("%u\n", (unsigned)x);
}""",
        ["cc", "-std=c11", "bayt.c", "-o", "bayt"],
        ["./bayt"],
        "0",
        "0",
    ),
    (
        "Python",
        "sayi.py",
        "print(2147483647 + 1)",
        [],
        [sys.executable, "sayi.py"],
        "2147483648",
        "-2147483648",
    ),
    (
        "Go",
        "ikinci.go",
        """package main
import "fmt"
func ikinci[T any](a,b T) T { return b }
func main() { fmt.Println(ikinci(3, 7)) }
""",
        [],
        ["go", "run", "ikinci.go"],
        "7",
        "7",
    ),
    (
        "C++",
        "konum.cpp",
        """#include <algorithm>
#include <iostream>
int main() {
    int d[] = {9, 12, 12, 15};
    std::cout << std::lower_bound(d, d+4, 12) - d << std::endl;
}""",
        ["c++", "-std=c++17", "konum.cpp", "-o", "konum"],
        ["./konum"],
        "1",
        "1",
    ),
    (
        "Rust",
        "ilk.rs",
        """fn ilk(d: &[i32]) -> i32 { d[0] }
fn main() { println!("{}", ilk(&[9, 12, 12, 15])); }
""",
        ["rustc", "ilk.rs"],
        ["./ilk"],
        "9",
        "9",
    ),
]


def denetle(dizin):
    sonuclar = kos(derle(dizin, KEMGU)).decode().splitlines()
    belge = oku("stdlib/README.md").splitlines()
    for (dil, dosya, kaynak, derleyici, komut, beklenen, kemgu), gelen in zip(
        ORNEKLER, sonuclar, strict=True
    ):
        (dizin / dosya).write_text(kaynak, encoding="utf-8")
        if derleyici:
            sp.run(derleyici, cwd=dizin, check=True, timeout=60)
        cikti = sp.check_output(komut, cwd=dizin, timeout=90, encoding="utf-8").strip()
        print(f"{dil} {cikti}, KEMGU {gelen}", flush=True)
        if (cikti, gelen) != (beklenen, kemgu):
            raise ValueError(f"{dil} için {beklenen} ve KEMGU için {kemgu} bekleniyordu")
        (satir,) = [s for s in belge if s.startswith(f"| {dil} |")]
        if not satir.endswith(f"| {cikti} | {gelen} |"):
            raise ValueError(f"Belgeyle ölçüm farklı {satir}")


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        denetle(Path(td))
