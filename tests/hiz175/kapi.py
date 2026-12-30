"""Kütüphanenin gerçek IR'sinde dinamik iş ve bölge ölçümü. Süre eşik değildir."""
import argparse
import hashlib
import os
from pathlib import Path
import random
import re
import subprocess as sp
import tempfile

from deney import DENEY, denetle, olcum_boylari

KOK = Path(__file__).resolve().parent
ALAN = "dal oku yaz ekle buyu bol degistir metin sayi dosya bolge tepe".split()
N = 128


def aracla(ir):
    # kdl.bayt_g zaten doğrulanmış baytı doğrudan okur. O yola i+1 yazma.
    # kdl.bayt_ilerle içindeki gerçek döngü dalları diğerleri gibi sayılır.
    ek = []
    bildirim = ["declare void @say175(i32)", "declare void @onek175(ptr, i32)",
                "declare void @olcum175(ptr, i32)"]
    for satir in ir.splitlines():
        if m := re.search(r'call void @sinir175\((ptr [^,]+, i32 \d+)\)', satir):
            ek.append(f"  call void @olcum175({m[1]})")
            continue
        if m := re.search(r'call i8 @kdl_metin_bayt\(([^)]+)\)', satir):
            ek.append(f"  call void @onek175({m[1]})")
        no = None
        if satir.lstrip().startswith("br ") or "call i32 @kdl.boy(" in satir:
            no = 0
        elif re.search(r' = [su](div|rem) ', satir):
            no = 5
        elif "call " in satir:
            for j, *ad in [(1, "@kdl.al.", "@kdl.alh."), (2, "@kdl.yaz.", "@kdl.yazh."),
                          (3, "@kdl.ekle."), (4, "@kdl_dizi_ekle_"),
                          (6, "@kdl_metin_yer_degistir"),
                          (7, "@kdl_metin_baytlardan", "@kdl_metin_birlestir",
                           "@kdl_metin_kucuk_r", "@kdl_metin_buyuk_r"),
                          (8, "@kdl_tam_metin", "@kdl_metin_kesirli_gecerli"),
                          (9, "@kdl_dosya_var_mi", "@kdl_kod_metin", "@kdl_dosya_boyut",
                           "@kdl_dosya_oku_r", "@kdl_dosya_ac")]:
                if any(a in satir for a in ad):
                    no = j
                    break
        if no is not None:
            ek.append(f"  call void @say175(i32 {no})")
        ek.append(satir)
    return "\n".join(ek + bildirim) + "\n"


YARDIM = """
işlev sinir175(no: tam32) {}
işlev bildir175(x: tam32) { yazdir_metin(tam_metin(x olarak tam64)); }
işlev mantik175(x: mantıksal) { eğer x { bildir175(1); } değilse { bildir175(0); } }
işlev liste175(x: Dizi<tam32>) {
    bildir175(dizi_boyut(x));
    için v: x { bildir175(v); }
}
"""


def program(govde):
    # Sınır ve rastgele diziler. Ölçülen son üç boyda çakışmasız anahtarlar.
    r = random.Random(175)
    boylar = [0, 1, 2, 3, 4, 5, 7, 8, 9, 16, 17, 31, 32, 33]
    boylar += [r.randrange(2, 80) for _ in range(14)]
    boylar += olcum_boylari(N)
    cagrilar = []
    for i, n in enumerate(boylar):
        t = r.randrange(1, 10000)
        cagrilar.append(f'dene175({n}, {t}, {"doğru" if i >= len(boylar)-3 else "yanlış"});')
    return YARDIM + """
işlev dene175(n: tam32, seed: tam32, olc: mantıksal) {
    değişken x: Dizi<tam32> = dizi_olustur(n);
    değişken y: Dizi<tam32> = dizi_olustur(n);
    değişken i = 0;
    değişken durum = seed;
    iken i < n {
        durum = (durum * 73 + 29) % 10007;
        eğer olc {
            dizi_ekle(x, n - i);
            dizi_ekle(y, i + n / 2);
        } değilse {
            dizi_ekle(x, durum % 23 - 11);
            dizi_ekle(y, durum % 13 - 6);
        }
        i = i + 1;
    }
""" + govde + """
    liste175(x);
    liste175(y);
}
işlev main() -> tam32 {
""" + "\n".join(cagrilar) + "\nver 0;\n}\n", len(boylar)


def kos(td, ad, taban):
    yol = Path("stdlib", ad + ".kem")
    if ad == "kume":
        yol = Path("stdlib/dizi.kem") if taban else KOK / "kume.kem.in"
    kaynak = (sp.check_output(["git", "show", taban + ":" + yol.as_posix()]).decode()
              if taban else yol.read_text(encoding="utf-8"))
    govde, adlar = DENEY[ad]
    kod, adet = program(govde)
    adim = Path(ad).name
    kem, ll, exe = [td / (adim + "." + uz) for uz in ("kem", "ll", "exe")]
    if yol.suffix == ".in":
        if kaynak.count("@DENEY175@") != 1:
            raise ValueError("Küme şablonunda tek deney bekleniyor")
        kaynak = kaynak.replace("@DENEY175@", kod)
    else:
        kaynak += "\n" + kod
    kem.write_text(kaynak, encoding="utf-8", newline="")
    ir = sp.check_output(["build/kemgu", "--llvm", kem], timeout=30).decode()
    ll.write_text(aracla(ir), encoding="utf-8", newline="")
    sp.run(["clang", "-Wno-override-module", ll, td / "sayac.o", "build/kdl_runtime.o",
            "-o", exe], check=True, timeout=30)
    calisma = td / (adim + "-veri")
    calisma.mkdir()
    if ad == "dosya":
        (calisma / "nul").write_bytes(b"a\x00b")
        (calisma / "bos").write_bytes(b"")
        (calisma / "satir").write_bytes("bir\r\nçığ\nson".encode())
    p = sp.run([exe.resolve()], cwd=calisma, capture_output=True, timeout=25)
    if p.returncode:
        raise ValueError((ad, p.returncode, p.stderr[-600:]))
    satirlar = [list(map(int, s.split())) for s in p.stderr.splitlines()]
    if len(satirlar) != len(adlar) * adet:
        raise ValueError((ad, "aralık sayısı", len(satirlar), adet, adlar))
    sonuc = {}
    for j, isim in enumerate(adlar):
        olcu = satirlar[j::len(adlar)]
        if any(s[0] != j+1 or len(s) != len(ALAN)+1 for s in olcu):
            raise ValueError((ad, isim, "sayaç sırası"))
        sonuc[isim] = [dict(zip(ALAN, s[1:])) for s in olcu[-3:]]
    return p.stdout.replace(os.linesep.encode(), b"\n"), sonuc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--taban", help="Yalnız yerel karşılaştırma için git nesnesi")
    ap.add_argument("--olc", action="store_true", help="Eşik uygulamadan ölç")
    ap.add_argument("modul", nargs="*")
    a = ap.parse_args()
    altin = dict(s.split() for s in (KOK / "cikti.tsv").read_text(encoding="utf-8").splitlines())
    if not a.olc and set(altin) != set(DENEY):
        raise ValueError("Deney ve taban listeleri uyuşmuyor")
    hata = []
    with tempfile.TemporaryDirectory(dir="build") as dizin:
        td = Path(dizin)
        sp.run(["clang", "-std=c11", "-Iruntime", "-c", KOK / "sayac.c", "-o", td / "sayac.o"],
               check=True, timeout=30)
        for ad in a.modul or DENEY:
            cikti, olculer = kos(td, ad, a.taban)
            iz = hashlib.sha256(cikti).hexdigest()
            print(ad, iz, flush=True)
            if not a.olc and altin.get(ad) != iz:
                hata.append(ad + " davranış")
            for isim, d in olculer.items():
                isler = [sum(s[k] for k in ALAN[:-2]) for s in d]
                print(isim, *isler, *(f"{k}={v}" for k, v in d[0].items() if v),
                      "bolge10=" + str(d[2]["bolge"]), "tepe10=" + str(d[2]["tepe"]))
                if not a.olc and not denetle(isim, d, isler, N):
                    hata.append(isim)
    if hata:
        raise SystemExit("HIZ175 kırmızı " + ", ".join(hata))
    print("HIZ175 ölçüm" if a.olc else "HIZ175 OK", len(a.modul or DENEY), "modül")


if __name__ == "__main__":
    main()
