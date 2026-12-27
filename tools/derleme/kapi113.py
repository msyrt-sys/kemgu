"""Döngü deneyi için küçük çıktı ve yapı kapısı. Süreye ve LLVM sürümüne bağlı değil."""

import re
from pathlib import Path
from tempfile import TemporaryDirectory

from deney112 import KOK, bagla, ir, kos, oku
from dilsinama110_ortak import RT, karsilastir
from dilsinama110_program import ADLAR
from dongu113 import kem, uzman


def adaylar(d):
    # Kaynak sırasına dönen dalların kapladığı aralık. İç içe aralıkları
    # ayrıca saymamak için aynı erişimin satır numarasını tekilleştir.
    for ad in ADLAR:
        ll = ir(d, oku(KOK / (ad + ".kem")))
        say = [0, 0, 0, 0]
        for f in ll.split("\ndefine ")[1:]:
            s = f.split("\n}", 1)[0]
            if "stdlib." in s.splitlines()[0] or "@kdl." in s.splitlines()[0]:
                continue
            satir = s.splitlines()
            etiket = {l[:-1]: i for i, l in enumerate(satir) if l.endswith(":")}
            dongu = set()
            for i, l in enumerate(satir):
                for a in re.findall(r"label %(bb\d+)", l):
                    if a in etiket and etiket[a] < i:
                        dongu.update(range(etiket[a], i+1))
            for i in dongu:
                m = re.search(r"call \w+ @kdl\.(al|yaz)\.i(8|16|32|64)\(", satir[i])
                if m:
                    say[2*(m[1] == "yaz") + (m[2] == "64")] += 1
        print(ad, *say)


def ana():
    with TemporaryDirectory(dir="build", prefix="k113-") as td:
        d = Path(td)
        adaylar(d)
        for t, b in [("tam32", "icin"), ("tam64", "parametre")]:
            ll = ir(d, kem(t, b))
            yeni = uzman(ll)
            if (ll == yeni) != (t == "tam64"):
                raise ValueError("Genişlik seçimi örneği değişti")
            for s in (ll, yeni):
                if "icmp ult i32 %i, %n" not in s or "@llvm.trap()" not in s:
                    raise ValueError("Sınır veya panik yolu yok")
            n, tur = 257, 3
            v = [i % 97 for i in range(n)]
            toplam = 0
            for j in range(tur):
                v[j] = j % 71
                toplam += sum(v)
            for ad, kod in [("once", ll), ("sonra", yeni)]:
                x = bagla(d, ad, kod, RT)
                out = kos([x, str(n), str(tur)], program=True)
                karsilastir(ad, out.strip(), str(toplam).encode())
            print(t, b, "iki çıktı ve sınır OK")


if __name__ == "__main__":
    ana()
