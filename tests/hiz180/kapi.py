"""Ürün IR'sinde olayları say, çıktıyı bağımsız sonuçlarla karşılaştır."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess as sp
import tempfile

DIZIN = Path(__file__).resolve().parent
OLCU = "dal oku yaz ekle buyu bol dizi bolge_ac secim ayrac kalan tepe".split()
YARDIM = """
işlev sinir180(no: tam32) {}
işlev yaz180(v: tam32) { yazdir_tam64(v olarak tam64); }
işlev yazmantik180(v: mantıksal) { eğer v { yaz180(1); } değilse { yaz180(0); } }
"""


def aracla(ir):
    # Dalga 175'in on sayaçlı bölge ölçücüsü. İlk altı olay aynı.
    ek = []
    olay = [r"^\s*br |call i32 @kdl\.boy\(", r"call .*@kdl\.alh?\.",
            r"call .*@kdl\.yazh?\.", r"call .*@kdl\.ekle\.", r"call .*@kdl_dizi_ekle_",
            r" = [su](?:div|rem) ", r"call ptr @kdl_dizi_olustur\(",
            r"call ptr @kdl_bolge_olustur\(", r" = select ", r"call .*@kdl_dizi_kapasite_ayarla"]
    desen = re.compile("|".join(f"({x})" for x in olay))
    for satir in ir.splitlines():
        if "call void @sinir180(" in satir:
            satir = satir.replace("@sinir180(", "@olcum175(")
        if m := desen.search(satir):
            ek.append(f"  call void @say175(i32 {m.lastindex-1})")
        ek.append(satir)
    return "\n".join(ek + ["declare void @say175(i32)", "declare void @olcum175(ptr, i32)", ""])


def dizin():
    yield "metin180();", 0, [], [0, 15, 16, -1]
    for n in (1, 7, 16, 61, 128):
        t, x, iz = {}, 180, []
        for i in range(1024):
            x = (x * 73 + 29) % 10007
            k = x % (3*n) - n
            if i % 4 < 2:
                rc = 0 if k in t else (1 if len(t) < n else -1)
                if rc >= 0:
                    t[k] = i
                iz.append(rc)
            elif i % 4 == 2:
                iz.append(int(t.pop(k, None) is not None))
            else:
                iz.append(t.get(k, -1))
        yield f"karisik180({n});", n, [], iz + [len(t)]
    for n in [0, 1, 2, 15, 16, 17, 31, 32, 33, 127, 128, 1280]:
        bekle = [777, 1-n if n else 777, int(not n)]
        for i in range(max(n, 1)):
            bekle.extend([3*i-17 if n else -20, -i if i < n-1 else 42])
        yield f"esle180({n});", n, [1, 2, 3], bekle
        if n:
            # İlk anahtar son kovada, kalanı başa sarar. İlk mezar yeniden kullanılır.
            anahtar = [i*n-1 for i in range(1, n)] + [-1]
            deger = list(range(1, n)) + [0]
            isaret = [2]*n
            deger[n-2] = 99
            isaret[n-2] = 1
            if n > 1:
                anahtar[-1], deger[-1], isaret[-1] = -1-n, 12, 1
            bekle = [1]*n + [0, -1, 0] + [1]*(n-1) + [n-1, 0, 1 if n > 1 else -1]
            yield f"tablo180({n});", n, [16, 4, 5, 6, 7, 8], [1, 83] + bekle + [n] + anahtar + deger + isaret


def kripto():
    satir = (DIZIN / "vektor.tsv").read_text(encoding="utf-8").splitlines()
    if len(satir) != 23 or not {4096, 40960} <= {int(x.split()[0]) for x in satir}:
        raise ValueError("Vektör eksik")
    for s in satir:
        boy, b3, akis, poly = s.split()
        n = int(boy)
        m = bytes(i % 251 for i in range(n))
        yield f"kripto180({n});", n, range(9, 15), [
            hashlib.sha256(m).hexdigest(), b3, 0, akis, poly, hashlib.sha384(m).hexdigest(),
            hashlib.sha512(m).hexdigest(), m.hex()]


def matris():
    boylar = [(0, 3, 4), (4, 0, 15), (5, 4, 0), (1, 1, 1)]
    boylar += [(3, 13, p) for p in range(1, 18)]
    boylar += [(2, 7, 17), (8, 16, 16), (80, 16, 16)]
    for m, n, p in boylar:
        if n == 7:
            h = 2**31-1
            a = ([h]*6 + [-1])*m
            b = [h]*(3*p) + [-h]*(3*p) + [i-3 for i in range(p)]
        else:
            a = [(i*37+5) % 47-21 for i in range(m*n)]
            b = [(i*13+7) % 31-16 for i in range(n*p)]
        c = [sum(a[i*n+k]*b[k*p+j] for k in range(n)) for i in range(m) for j in range(p)]
        kip = "doğru" if n == 7 else "yanlış"
        yield f"matris180({m}, {n}, {p}, {kip});", m*n, [15], [len(c)] + c + a + b


DENEY = {
    "matris": (["matris"], matris),
    "dizin": (["eslem", "tablo"], dizin),
    "kripto": (["kripto/karma", "kripto/blake3", "kripto/cekirdek/sifre_cekirdek",
                "kripto/sha384", "kripto/sha512"], kripto),
}


def denetle(no, n, s):
    # Tavanlar bağlar: döngüye açılan erişim çağrı sayacında görünmez, doğruluğu çıktı kanıtlar.
    if no == 16:
        return s["bol"] == 0 and s["yaz"] == 3 and not s["dizi"]
    if no == 15 and n >= 128:
        return s["oku"] <= 19*n and s["ekle"] <= n and s["dizi"] == 1
    if 9 <= no <= 14 and n >= 128:
        return 0 < s["dizi"] <= 10 and s["kalan"] < 4096
    if no <= 8 and n >= 128:
        if s["kalan"] or s["dizi"]:
            return False
        # 128, 256, 512, 1024, 1280 için dal sayısından döngüyü
        # çıkarınca ilk anahtar ve sonucun sabit gideri 11 ve 15.
        if no <= 3:
            ek = {1: 11, 2: 15, 3: 0}[no]
            return s["oku"] <= n+1 and 0 < s["dal"] <= 4*n + ek
        # Aralık dışı anahtarlar için tablo_kova maske veya kalan kullanır.
        # Dolu tabloya eklemede 10*n dışında 6 dal, kalanda 3 ek dal.
        bol = int(n.bit_count() != 1)
        ek = 6 + 3*bol if no == 5 else 0
        return s["oku"] <= 2*n+2 and s["bol"] == bol and 0 < s["dal"] <= 10*n + ek
    return True


def kos(td, ad, args):
    moduller, deney = DENEY[ad]

    def kaynak(isim):
        yol = Path("stdlib", isim + ".kem")
        if args.taban:
            return sp.check_output(["git", "show", args.taban + ":" + yol.as_posix()]).decode()
        return yol.read_text(encoding="utf-8")

    kod = "\n".join(map(kaynak, moduller)) + YARDIM
    kod += (DIZIN / (ad + ".kem.in")).read_text(encoding="utf-8")
    ornek = list(deney())
    kod += "\nişlev main() -> tam32 {\n"
    if ad == "matris":
        kod += "eğer arg_sayi() > 1 { panik180(); ver 0; }\n"
    kod += "\n".join(x[0] for x in ornek) + "\nver 0;\n}\n"
    kem, ll, exe = [td / (ad + "." + uz) for uz in ("kem", "ll", "exe")]
    kem.write_text(kod, encoding="utf-8", newline="")
    ir = sp.check_output([args.derleyici, "--llvm", kem], timeout=30).decode()
    ll.write_text(aracla(ir), encoding="utf-8", newline="")
    sp.run(["clang", "-Wno-override-module", ll, td / "sayac.o", "build/kdl_runtime.o",
            "-o", exe], check=True, timeout=30)
    if ad == "matris":
        for ek, neden in [(["tasma"], b"sonuc donus tipine sigmiyor"),
                          (["bicim", "7"], b"matris boyutu diziye uymuyor")]:
            red = sp.run([exe, *ek], capture_output=True, timeout=10)
            if not red.returncode or b"PANIK: " + neden + b" (mat_carp)" not in red.stderr:
                raise ValueError((ek, red.returncode, red.stderr))
    p = sp.run([exe], capture_output=True, check=True, timeout=40)
    cikti = p.stdout.decode().splitlines()
    satirlar = p.stderr.decode().splitlines()
    hata = set()
    bellek = {}
    for cagri, n, numaralar, bekle in ornek:
        if ad == "kripto":
            cikti[3] = hashlib.sha256(bytes.fromhex(cikti[3])).hexdigest()
        if cikti[:len(bekle)] != list(map(str, bekle)):
            for i, (gelen, hedef) in enumerate(zip(cikti, map(str, bekle))):
                if gelen != hedef:
                    raise ValueError((cagri, "davranış", i, gelen[:80], hedef[:80]))
            raise ValueError((cagri, "eksik çıktı"))
        del cikti[:len(bekle)]
        for no in numaralar:
            kimlik, *veri = map(int, satirlar.pop(0).split())
            if no != kimlik or len(veri) != len(OLCU):
                raise ValueError((cagri, no, kimlik, veri))
            s = dict(zip(OLCU, veri))
            if n in (128, 1280, 4096, 40960):
                print(ad, no, n, *(f"{k}={v}" for k, v in s.items() if v or k in ("kalan", "tepe")))
                bellek[no, n] = s
            if not denetle(no, n, s):
                hata.add(no)
    # Canlı blok sayacı 64 KiB adımlarla ilerleyebilir. Ayrıca aynı
    # boy sınıfında bırakılan baytı ve dinamik tahsisleri ayrı denetle.
    for (no, n), ilk in bellek.items():
        if n not in (128, 4096):
            continue
        son = bellek[no, 10*n]
        if son["tepe"] > ilk["tepe"] + 65536:
            hata.add(no)
        if no == 15:
            # Sonuç dizisinin boyu 10 kat. Sığa ikinin kuvvetine yuvarlanır.
            if son["kalan"] > 16 * ilk["kalan"] or son["buyu"]:
                hata.add(no)
        elif no <= 8 or no == 16:
            if son["kalan"] or son["bolge_ac"]:
                hata.add(no)
        elif n == 4096:
            for alan in ("kalan", "dizi", "bolge_ac", "buyu", "ayrac"):
                if son[alan] != ilk[alan]:
                    hata.add(no)
    if cikti or satirlar:
        raise ValueError("Fazla çıktı veya sayaç")
    print(ad, len(ornek), "örnek")
    return hata


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--taban")
    ap.add_argument("--derleyici", default="build/kemgu")
    ap.add_argument("deney", nargs="*")
    args = ap.parse_args()
    hata = set()
    with tempfile.TemporaryDirectory(dir="build", prefix="hiz180-") as dizin:
        td = Path(dizin)
        sp.run(["clang", "-std=c11", "-Iruntime", "-c", "tests/hiz175/sayac.c",
                "-o", td / "sayac.o"], check=True, timeout=30)
        for ad in args.deney or DENEY:
            hata.update(kos(td, ad, args))
    if hata:
        raise SystemExit(f"HIZ180 kırmızı {sorted(hata)}")
    print("HIZ180 OK")


if __name__ == "__main__":
    main()
