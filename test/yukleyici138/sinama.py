"""H0. Aynı IR'ın sayaçlı kopyasını süreye bakmadan sınar."""
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from girdi import birlestir, hazirla, olc

sys.path.insert(0, "test/modulhiz130")
from kapi import grafik
from olcum import kur as sayac_kur, say, yaz

REFERANS = "build/codegen"


def kur(d, kaynak):
    # Dizi başlığının yerleşimine bağlı kalmadan son kapasiteyi sor.
    # Sayaçlı kaynak yalnız bu koşumun geçici dizininde derlenir.
    yer = "    bag_cakismalari(p);"
    ek = """    eğer p.alt_modul == 0 {
        yazdir_hata(metin_birlestir("K138 ", tam64_str(dizi_kapasite(p.arsiv.imza) olarak tam64)));
    }
"""
    if kaynak.count(yer) != 1:
        raise ValueError("yükleme sonrası ölçüm noktası bulunamadı")
    yol = d / "sayac.kem"
    yol.write_text(kaynak.replace(yer, ek + yer), encoding="utf-8", newline="")
    ll = d / "sayac.ll"
    with ll.open("wb") as f:
        subprocess.run(["build/kurucu", "--llvm", "--tahliye", yol], stdout=f, check=True, timeout=45)
    return sayac_kur(d, ll)


def dene(d, x, ad, arg, tavan, beklenen, tani=None):
    # Kopya hem iş hem bellek sınırından geçmeli. Sayaçlar stderr sonundadır.
    (rc, cik, hata), _, rss = olc(x, arg, d)
    if rc or not cik:
        raise ValueError((ad, "çıkış", rc, hata[:200]))
    satir, _, sayac = hata.partition(b"\n")
    if not satir.startswith(b"K138 "):
        raise ValueError((ad, "kapasite sayacı yok", hata[:100]))
    kapasite = int(satir[5:])
    v = say(sayac)[:6]
    if beklenen is None:
        n = v[0]
        if (n < 100 or v[1:3] != [n+1, n+1] or not n-1 <= v[3] <= 5*n
                or not v[3] <= v[4] <= 10*n or v[5] != n-1):
            raise ValueError((ad, "iş", v))
    elif v != beklenen:
        raise ValueError((ad, "iş", v, beklenen))
    # Bağımsız kardeşler ve ortak tek yaprakta en çok bir boş imza.
    # Gerçek kabukta geçişli yüklemeler de bulunduğundan iki kata izin ver.
    if (kapasite < v[5] or (ad.startswith(("yelpaze", "yıldız")) and kapasite > v[5] + 1)
            or (ad == "kabuk" and kapasite > 2*v[5])):
        raise ValueError((ad, "kapasite", kapasite, v[5]))
    if rss <= 0 or rss * 1024 > tavan:
        raise ValueError((ad, "bellek", rss, "KiB", tavan, "bayt"))
    if tani is None:
        r = subprocess.run([REFERANS, *arg], check=True, capture_output=True, timeout=30)
        if r.stderr or b"define " not in r.stdout:
            raise ValueError((ad, "referans", r.stderr[:150]))
        tani = r.stdout
    if cik != tani:
        raise ValueError((ad, "bayt", cik[:90], tani[:90]))
    print(ad, rss, "KiB", v, "imza kapasitesi", kapasite, flush=True)


def grafikler(d, x):
    n = 400
    # Ana dosya dahil. LLVM ayrıca birleşik metni işler. Çağrı zincirinde
    # ana geçiş N, komşu imzaları alan gövdeler N-1 aktarım yapar.
    for ad, boy, aktar, yukle, tavan in [
        ("çağrı", n, 2*n-1, 2*n-1, 82000000),
        ("yelpaze", n, n, n, 47000000),
        ("yıldız", n+1, 2*n+1, 3*n, 72000000),
        ("tek", 1, 1, 1, 12000000),
        ("sıfır", 0, 0, 0, 12000000),
    ]:
        if not boy:
            p = {"ana": "işlev main() -> tam32 { ver 0; }\n"}
        else:
            p = grafik("yelpaze", 1) if ad == "tek" else grafik(ad, n)
        yol = yaz(d / ad, p)
        for kip in ("--checkdump", "--llvm"):
            ek = int(kip == "--llvm")
            adet = 1 + boy
            dene(d, x, ad + kip, [kip, yol], tavan,
                 [adet, adet+ek, adet+ek, aktar, yukle, boy], None if ek else b"OK\n")
    p = grafik("çağrı", 4)
    p["m0"] = p["m0"].replace("ver 0", "ver doğru")
    sut = p["m0"].encode().index(b"ver") + 1
    dene(d, x, "tanı", ["--checkdump", yaz(d / "bozuk", p)], 16000000,
         [5, 5, 5, 7, 7, 4], f"T020\t1\t{sut}\n".encode())


def kabuk(d, x):
    # Dosya sayısı zamanla değişebilir. Kaynak sayısına göre işi sınırla.
    # Bellek sınırı kaynak baytı başına 92 (D-1957: ölçülen 89): çekirdek büyüyünce değil, derleyici kötüleşince kırmızı olur.
    yol = birlestir(d)
    arg = ["--llvm", "--mimari", "x86_64-none", yol]
    dene(d, x, "kabuk", arg, 92 * Path(yol).stat().st_size, None)


def ana():
    bas = monotonic()
    resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, resource.getrlimit(resource.RLIMIT_STACK)[1]))
    with TemporaryDirectory(dir="build", prefix="yuk138-") as td:
        d = Path(td)
        hazirla(d)
        x = kur(d, Path("selfhost/codegen.kem").read_text(encoding="utf-8"))
        grafikler(d, x)
        kabuk(d, x)
    print(f"YUKLEYICI138 OK · 12 ölçüm · {monotonic()-bas:.2f} s")


if __name__ == "__main__":
    ana()
