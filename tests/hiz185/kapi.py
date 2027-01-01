"""Ürünün LLVM çıktısında çalışan işlemleri say. Süre başarı ölçütü değildir."""
import argparse
from pathlib import Path
import os
import platform
import re
import subprocess as sp
import tempfile

KOK = Path(__file__).resolve().parent
OLAY = {
    "oku": r"call .*@kdl\.al[hk]?\.",
    "yaz": r"call .*@kdl\.yaz[hk]?\.",
    "yukle": r"load <\d+ x i\d+>, ptr .*, align",
    "sakla": r"store <\d+ x i\d+> .*, ptr .*, align",
    "carp": r" = mul <",
    "sec": r" = select <",
    "esit": r" = icmp eq <",
    "gorev": r"call ptr @kdl_gorev_basla_kapanis",
    "katil": r"call i64 @kdl_gorev_birlestir",
    "metin": r"call ptr @kdl_metin_baytlardan",
    "buyu": r"call .*@kdl_dizi_ekle_",
}


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def derle(td, ad, kod, derleyici, say=True, reddet=False):
    kem, ll, exe = (td / (ad + "." + uz) for uz in ("kem", "ll", "exe"))
    kem.write_text(kod, encoding="utf-8", newline="")
    ir = sp.check_output([derleyici, "--llvm", kem], timeout=30).decode()
    ek = []
    if say:
        # Eşzamanlı işçilerin sayaçları kaybolmasın. Gövde dışına sayaç koyma.
        for isim, desen in OLAY.items():
            ek.append(f"@say185_{isim} = global i64 0, align 8")
            ir = re.sub(r"^.*" + desen + r".*$", lambda m:
                        f"  %say185_{isim}_{m.start()} = atomicrmw add ptr @say185_{isim}, i64 1 monotonic\n" + m[0], ir, flags=re.M)
        ir += "\n" + "\n".join(ek) + "\n"
    if reddet:
        # Çalışma zamanı başlatamadığında boş tutamak döndürür.
        # Yalnız bu deneyin IR kopyasında aynı dönüşü zorla.
        eski = "call ptr @kdl_gorev_basla_kapanis("
        if ir.count(eski) != 4:
            raise ValueError("Dört görev çağrısı bulunamadı")
        ir = ir.replace(eski, "call ptr @reddet185(")
        ir += "define ptr @reddet185(ptr, ptr, ptr, i32) { ret ptr null }\n"
    ll.write_text(ir, encoding="utf-8", newline="")
    sp.run(["clang", "-O3", "-Wno-override-module", ll, "build/kdl_runtime.o",
            *([KOK / "sayac.c"] if say else []), "-o", exe], check=True, timeout=30)
    return exe


def dene(exe, bekle, *args):
    p = sp.run([exe, *args], capture_output=True, check=True, timeout=5)
    gelen = list(map(int, p.stdout.split()))
    if gelen != bekle:
        i = next((i for i, (x, y) in enumerate(zip(gelen, bekle)) if x != y), min(len(gelen), len(bekle)))
        raise ValueError((exe.name, "sonuç", i, gelen[i:i+5], bekle[i:i+5]))
    s = dict(zip(OLAY, map(int, p.stderr.split()), strict=True))
    print(exe.name, len(gelen), s, flush=True)
    return s


def serit(td, derleyici):
    kod = oku(KOK / "serit.kem.in")
    w = [u*3+v if u < v else v for u, v in zip([1, 7, -4, 3], [4, 2, 1, 3])]
    bekle = [sum(w)+min(w)-max(w), *w]
    s = dene(derle(td, "serit", kod, derleyici), bekle)
    if not (s["gorev"] == s["katil"] == s["carp"] == s["sakla"] == 1 and s["yukle"] == 2):
        raise ValueError("Görev veya vektör çalışmadı")
    exe = derle(td, "komut", kod, derleyici, False)
    if list(map(int, sp.check_output([exe], timeout=5).split())) != bekle:
        raise ValueError("Sayaçsız çıktı")
    if platform.machine().lower() in ("aarch64", "arm64"):
        asm = sp.check_output(["llvm-objdump", "-d", "--disassemble-symbols=serit185", exe]).decode()
        for desen in (r"ldr\s+q", r"str\s+q", r"mul\s+v", "addv", "sminv", "smaxv"):
            if not re.search(desen, asm):
                raise ValueError(("NEON", desen))
        print("ARM64 NEON OK")


def matris(td, derleyici):
    kod = oku("stdlib/paralel.kem.in") + oku(KOK / "matris.kem.in")
    exe = derle(td, "matris", kod, derleyici)
    p = sp.run([exe, "tasma"], capture_output=True, timeout=5)
    if not p.returncode or b"sonuc donus tipine sigmiyor (mat_carp)" not in p.stderr:
        raise ValueError("Geniş çarpımda taşma")
    bekle = [0]*(8*17) + [-2**31, 1-2**31]
    for m, n, p in [(3, 5, 7), (11, 129, 35), (256, 256, 128)]:
        a = [(i*37+5) % 47-21 for i in range(m*n)]
        b = [(i*13+7) % 31-16 for i in range(n*p)]
        # Sağ sütunlar 31'de bir tekrar eder.
        sutun = [b[j::p] for j in range(min(31, p))]
        for i in range(m):
            satir = a[i*n:i*n+n]
            deger = [sum(x*y for x, y in zip(satir, col)) for col in sutun]
            bekle.extend(deger[j % 31] for j in range(p))
        bekle.extend([a[-1], b[-1]])
    s = dene(exe, bekle)
    if not (s["carp"] == 11*129*2 + 256*256*8 and s["gorev"] == s["katil"] == 1
            and s["oku"] < 900000 and s["sakla"] == 129*2 + 11*2*2 + 2*256*8 + 256*8*2):
        raise ValueError(("Panel, çarpma veya görev", s))


def sirala(td, derleyici):
    def dizi(n):
        a = [((i*1664525+1013904223+2**31) % 2**32)-2**31 if i % 5 else 17 for i in range(n)]
        if n >= 3:
            a[1:3] = [-2**31, 2**31-1]
        return sorted(a)

    kod = oku("stdlib/paralel.kem.in") + oku(KOK / "sirala.kem.in")
    exe = derle(td, "sirala", kod, derleyici)
    s = dene(exe, dizi(4097), "genel")
    if not 0 < s["oku"] < 16*4097 or s["gorev"]:
        raise ValueError(("Birleştirme başları", s))
    bekle = []
    for i in range(81):
        bekle.extend(sorted(i//3**j % 3 for j in range(4)))
    for n in (0, 1, 3, 5, 255, 256, 257, 262145):
        bekle.extend(dizi(n))
    s = dene(exe, bekle)
    # 81 ağın her biri bir vektör yazar. [D-1737] Sırada olan dilimlerin düz kopyası da vektörlüdür: bir geçişin dörtlüleriyle sınırlı.
    if not (s["gorev"] == s["katil"] == 3 and 81 <= s["sakla"] <= 81 + 262145//4
            and s["sec"] >= 3*81 and 14*262145 <= s["yaz"] < 15*262145):
        raise ValueError(("Ağ, taban veya paralel birleştirme", s))


def grup(td, derleyici):
    kod = "kullan stdlib::tablo::*;\n" + oku("stdlib/gruplu.kem.in") + oku(KOK / "grup.kem.in")
    bekle = []
    for n in [1, 15, 16, 17, 31, 32, 33, 128, 257]:
        t, x = {}, 185
        for i in range(2048):
            x = (x*73 + 29) % 10007
            k = i - n//2 if i < n else x % (2*n+1) - n
            if i == n:
                k = -2**31
            if i == n+1:
                k = 2**31-1
            if i < n+2 or i % 5 < 2:
                rc = 0 if k in t else (1 if len(t) < n else -1)
                if rc >= 0:
                    t[k] = i
            elif i % 5 == 2:
                rc = int(t.pop(k, None) is not None)
            elif i % 5 == 3:
                rc = t.get(k, -1)
            else:
                rc = int(k in t)
            bekle.append(rc)
            if i % 31 == 0:
                bekle.append(len(t))
    bekle.extend(dict.fromkeys([-1, 2, 2, -1, 3, -2**31, 2**31-1, 3]))
    bekle += [1]*32 + [0, 1, -1, 42]
    exe = derle(td, "grup", kod, derleyici)
    yok = dene(exe, [1024], "yok")
    if yok["oku"] > 2500 or yok["esit"] < 2*16*1024:
        raise ValueError(("Yok aramasında eleme", yok))
    s = dene(exe, bekle)
    if not (s["esit"] > 110000 and s["yukle"] > 71000 and s["sec"] > 31000):
        raise ValueError(("Grup sayacı", s))


def dizi(td, derleyici):
    kod = "kullan stdlib::dizi::{ toplam_tam, min_tam, maks_tam };\n"
    kod += oku("stdlib/paralel.kem.in") + oku(KOK / "dizi.kem.in")
    exe = derle(td, "dizi", kod, derleyici)
    p = sp.run([exe, "tasma"], capture_output=True, timeout=5)
    if not p.returncode or b"sonuc donus tipine sigmiyor (toplam_tam)" not in p.stderr:
        raise ValueError("Dizi toplamı taşması")
    diziler = [[2**31-1, -2**31, 0, 0]*8]
    for n in [0, 1, 3, 4, 5, 15, 16, 17, 31, 32, 33, 4099]:
        diziler.append([(i*37+5) % 47-21 for i in range(n)])
    bekle = []
    for a in diziler:
        b = [x for x in a if x > 2]
        bekle.extend([sum(a), min(a, default=185), max(a, default=185), len(b), *b])
    s = dene(exe, bekle)
    if s["buyu"] > 7 or s["yukle"] != sum(len(a)//4+3*(len(a)//16) for a in diziler):
        raise ValueError(("Toplam, uçlar, süzme", s))


def metin(td, derleyici):
    kod = "kullan stdlib::metin::*;\n" + oku(KOK / "metin.kem.in") + "işlev main() -> tam32 {\n"
    bekle = []
    yukle = esit = say = 0
    for n in [0, 1, 15, 16, 17, 31, 32, 33, 257]:
        for son, diger in [("", ""), (",,ı🌊,", ",,z"), ("ğ", "ş"), (","*33, ","*32)]:
            a, b = "a"*n + son, "a"*n + diger
            kod += f'met185("{a}", "{b}");\n'
            parcalar = a.split(",") if a else []
            bekle += [a.find(","), a.count(","), int(a > b)-int(a < b), len(parcalar)]
            for p in parcalar:
                bekle.extend([len(p.encode()), *p.encode()])
            bekle.extend(map(ord, a))
            # Girdi ailelerinde ilk virgül varsa önekin tam sonundadır.
            x, y = a.encode(), b.encode()
            grup = len(x)//16
            say += grup
            esit += 2*grup + (min(grup, n//16+1) if "," in a else grup)
            # İlk ayrık 16'lı da karşılaştırılır. Önekler kopyasız geçer.
            if min(len(x), len(y)) >= 32 and not (x.startswith(y) or y.startswith(x)):
                ortak = len(os.path.commonprefix([x, y]))
                fark = min(ortak//16+1, min(len(x), len(y))//16)
                esit += fark
                yukle += fark
            yukle += grup
    s = dene(derle(td, "metin", kod+"ver 0; }\n", derleyici), bekle)
    # Formül 16 baytlık parçaların en azıdır. Parça başına en çok yarım ek
    # yüklemeye izin ver: bayt bayt taramaya dönüş bu payı kat kat aşar.
    if (s["sec"] != say or not yukle+esit <= s["yukle"] <= (yukle+esit)*3//2
            or not esit <= s["esit"] <= esit*3//2):
        raise ValueError(("Metin taraması", s, yukle+esit, say, esit))


def sayi(td, derleyici):
    import json
    kod = "kullan stdlib::json::*;\n" + oku(KOK / "json.kem.in") + "işlev main() -> tam32 {\n"
    bekle = []
    veriler = [str(x).encode() for x in [-2**63-1, -2**63, -10**18+1, 10**16, 0, 2**63-1, 2**63]]
    veriler += [b"00", b"-01", b"1.", b"1e+", b"1.250000000000000000000e000000000000000000"]
    for n in [15, 16, 17, 64]:
        for son in [b"", b"\\n", "🌊".encode(), b"\xc0\x80", b"\xed\xa0\x80",
                    b"\xf4\x90\x80\x80", b"\x01", b"\xe2\x82"]:
            veriler.append(b'"' + b"a"*n + son + b'"')
    for veri in veriler:
        try:
            x = json.loads(veri.decode())
        except ValueError:
            x = None
        if isinstance(x, str):
            bekle.extend([len(x.encode()), *x.encode()])
        else:
            bekle.append(x if type(x) is int and -2**63 <= x < 2**63 else 125 if x == 1.25 else -185)
        bayt = ",".join(str((x+128) % 256-128) for x in veri)
        kod += f"json185([{bayt}]);\n"
    s = dene(derle(td, "sayi", kod+"ver 0; }\n", derleyici), bekle)
    # Her girdi bir metin. 12 geçerli dizgi, beş tam sayı sınaması
    # ve ondalık dönüşümü metin üretir. 16..18 basamak kopyalanmaz.
    if s["yukle"] < 66 or s["esit"] < 99 or s["metin"] > len(veriler)+12+5+1:
        raise ValueError(("UTF-8 veya sayı", s))


def paralel(td, derleyici):
    kod = oku("stdlib/paralel.kem.in") + oku(KOK / "paralel.kem.in")
    exe = derle(td, "paralel", kod, derleyici)
    bekle = [2, 3, 5, 0]
    for n, tur in [(0, 0), (3, -1), (65536, 32), (16384, 128), (4095, 513),
                   (8191, 256), (8192, 256), (4096, 512), (8193, 512)]:
        a = [i % 37-12 for i in range(n)]
        d = []
        for x in range(-12, 25):
            for _ in range(tur):
                x = (x*x+17+2**31) % 2**32-2**31
            d.append(x)
        b = [d[x+12] for x in a]
        bekle.extend([*b, sum(b), sum(a)])
        if n == 8191:
            s = dene(exe, bekle, "kucuk")
            if s["gorev"] or s["katil"]:
                raise ValueError("Eşik altı görev")
    s = dene(exe, bekle)
    if s["gorev"] != 10 or s["katil"] != 10:
        raise ValueError(("Eşleme ve indirgeme görevleri", s))


def ithal(td, derleyici):
    for ad in ("paralel", "gruplu"):
        (td / (ad+".kem")).write_bytes(Path("stdlib", ad+".kem.in").read_bytes())
    kod = oku(KOK / "ithal.kem.in")
    for reddet in (False, True):
        exe = derle(td, "yedek" if reddet else "ithal", kod, derleyici, reddet=reddet)
        s = dene(exe, [1, 256*128, 4096, 4096])
        if s["gorev"] != 4 or s["katil"] != (0 if reddet else 4):
            raise ValueError(("Görev yedeği", s))


DENEY = [serit, matris, sirala, grup, dizi, metin, sayi, paralel, ithal]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--derleyici", default="build/kemgu")
    ap.add_argument("ad", nargs="*")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(dir="build", prefix="hiz185-") as d:
        deneyler = {f.__name__: f for f in DENEY}
        for ad in a.ad or deneyler:
            deneyler[ad](Path(d), a.derleyici)
    print("HIZ185 OK")


if __name__ == "__main__":
    main()
