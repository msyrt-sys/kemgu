"""Gözlem aracı. Yedi ayrı süreç, her biri en çok beş saniye."""
from pathlib import Path
import os
import re
import subprocess as sp
import tempfile

from kapi import KOK, oku

TABAN = "372d8f525"
SAAT = """
işlev bas185() {}
işlev bit185() {}
"""


def derle(td, ad, kod):
    kem, ll, exe = [td / (ad + "." + uz) for uz in ("kem", "ll", "exe")]
    kem.write_text(SAAT+kod, encoding="utf-8", newline="")
    ir = sp.check_output([Path("build/kemgu").resolve(), "--llvm", kem.name if ad == "eski" else kem],
                         cwd=td if ad == "eski" else None, timeout=30).decode()
    if ad in ("eski", "tek", "cok") and ("mat_panel" in ir) != (ad != "eski"):
        raise ValueError("İthalat kökü uyuşmuyor")
    # Yalnız iki boş gövdeyi dış saat çağrısına bağla.
    for isim in ("bas185", "bit185"):
        ir, n = re.subn(r"define void @"+isim+r"\(ptr %rho\) \{[^}]*\}",
                        "declare void @"+isim+"(ptr)", ir)
        if n != 1 or not re.search("call void @"+isim+r"\(", ir):
            raise ValueError(isim)
    ll.write_text(ir, encoding="utf-8", newline="")
    sp.run(["clang", "-O3", "-Wno-override-module", ll, KOK / "saat.c",
            "build/kdl_runtime.o", "-o", exe], check=True, timeout=30)
    return exe


def olc(exe, *arg):
    iz = []
    for _ in range(7):
        p = sp.run([exe, *map(str, arg)], capture_output=True, timeout=5, check=True)
        iz.append((p.stdout.strip(), [int(x) for x in p.stderr.splitlines()]))
    if len({x for x, _ in iz}) != 1 or not iz[0][1]:
        raise ValueError(exe)
    return iz[0][0], [min(z) for z in zip(*(y for _, y in iz), strict=True)]


def gorev(td):
    exe = derle(td, "ac", """
işlev main() -> tam32 {
    değişken i = 0;
    değişken s = 0;
    bas185();
    iken i < 128 {
        eşleş görev_başlat(|| i+1) {
            tamam(g) => { s = s + görev_birleştir(g); }
            hata(_) => { ver 1; }
        }
        i = i + 1;
    }
    bit185();
    yazdir_tam(s);
    ver 0;
}
""")
    sonuc, sure = olc(exe)
    if int(sonuc) != sum(range(1, 129)):
        raise ValueError(sonuc)
    print("Görev aç + katıl (ns)", sure[0]/128)


def esik(td):
    exe = derle(td, "esik", oku("stdlib/paralel.kem.in") + """
işlev main() -> tam32 {
    değişken n = metin_tam(arg_al(1)) olarak tam32;
    değişken pay = metin_tam(arg_al(2)) olarak tam32;
    değişken tur = metin_tam(arg_al(3)) olarak tam32;
    değişken a: Dizi<tam32> = dizi_olustur(n);
    değişken i = 0;
    iken i < n { dizi_ekle(a, i%37-12); i = i + 1; }
    bas185();
    değişken s = paralel_topla_dal(a, 17, tur, pay);
    bit185();
    bas185();
    değişken b = paralel_esle_dal(a, 17, tur, pay);
    bit185();
    yazdir_tam64(s);
    yazdir_tam64(paralel_indirge(b, 0, 0));
    ver 0;
}
""")
    for n, tur in [(4095, 512), (4096, 512), (16384, 128), (8192, 256), (16384, 256), (65536, 32), (32768, 512)]:
        k, t = olc(exe, n, 1, tur)
        p, u = olc(exe, n, 8, tur)
        if k != p or len(set(k.split())) != 1:
            raise ValueError((k, p))
        print("Eşik", n, tur, *t, *u)


def kem(td, kip):
    eski = kip == "eski"
    cok = kip == "cok"
    if eski:
        td = td / "taban"
        # Derleyici ithalatı geçici kökte yalnız taban kaynaklarını görür.
        for ad in ("matris", "sirali", "dizi", "tablo", "metin", "json", "temel/denetli"):
            yol = Path("stdlib", ad + ".kem")
            (td / yol).parent.mkdir(exist_ok=True, parents=True)
            (td / yol).write_bytes(sp.check_output(["git", "show", TABAN+":"+str(yol)]))
        kod = "kullan stdlib::sirali::{ hizli_sirala };\nkullan stdlib::matris::{ mat_carp };\n"
    else:
        kod = oku("stdlib/paralel.kem.in") + oku("stdlib/gruplu.kem.in")
    kod += oku(KOK / "olc.kem.in")
    pay = 8 if cok else 1
    adlar = dict(mat="mat_carp_paralel" if cok else "mat_carp",
                 sirala="hizli_sirala" if eski else "sirala_paralel" if cok else "sirala_tam",
                 kume="benzersiz" if eski else "grup_benzersiz",
                 suz="filtre(a, |x: tam32| x > 2)" if eski else "suz_buyuk(a, 2)",
                 esle="harita(a, |x: tam32| oge185(x))" if eski else f"paralel_esle_dal(a, 17, 512, {pay})",
                 indirge="indirgeme(a, s, |v: tam64, x: tam32| v + (oge185(x) olarak tam64))" if eski
                 else f"paralel_topla_dal(a, 17, 512, {pay})")
    for ad in ("kur", "koy", "bul", "sil"):
        adlar[ad] = ("tablo_" if eski else "grup_") + ("olustur" if ad == "kur" else ad)
    for ad, deger in adlar.items():
        kod = kod.replace("@"+ad+"@", deger)
    return derle(td, kip, kod)


ISLER = [
    ("matris", 16, ["Matris 16"]),
    ("matris", 64, ["Matris 64"]),
    ("matris", 512, ["Matris 512"]),
    ("matris", 1024, ["Matris 1024"]),
    ("genel", 262145, ["Karşılaştırmalı sıralama"]),
    ("sirala", 262145, ["Tamsayı sıralama"]),
    ("tablo", 4096, ["Ekleme", "Arama", "Silme"]),
    ("kume", 8192, ["Tekilleştirme"]),
    ("metin", 65536, ["İndeks", "Sayma", "Karşılaştırma", "Bölme", "Kod noktaları", "JSON UTF-8"]),
    ("sayi", 4096, ["JSON tamsayı"]),
    ("dizi", 1048576, ["Toplam", "En küçük", "En büyük", "Süzme"]),
    ("esle", 32768, ["Eşleme", "Eşle ve indirge"]),
]


def tablo(td):
    yollar = {ad: kem(td, ad) for ad in ("eski", "tek", "cok")}
    for hizli, ad in enumerate(("duz", "elle")):
        yollar[ad] = td / (ad+".exe")
        sp.run(["clang", "-Wall", "-Wextra", "-Werror", "-std=c11", "-O3", f"-DHIZLI={hizli}",
                KOK / "karsilik.c", KOK / "saat.c", "-o", yollar[ad]], check=True, timeout=30)
    for islem, n, isimler in ISLER:
        sureler = {}
        for ad in ("duz", "eski", "tek", "cok", "elle"):
            if ad == "cok" and (islem not in ("matris", "sirala", "esle") or n < 512):
                continue
            sonuc, sure = olc(yollar[ad], islem, n, "123456789012345678")
            if ad == "duz":
                bekle = sonuc
            if sonuc != bekle or len(sure) != len(isimler):
                raise ValueError((islem, ad, sonuc, bekle, sure))
            sureler[ad] = sure
        for i, ad in enumerate(isimler):
            satir = [f"{sureler[k][i]/1000:.3f}" if k in sureler else "—"
                     for k in ("duz", "eski", "tek", "cok", "elle")]
            print(" | ".join([ad, *satir]), flush=True)
    print("Son yük", os.getloadavg())


def main():
    # Aynı hız sınıfına izin ver. Çekirdekleri özel kullanıma ayırma.
    izin = os.sched_getaffinity(0)
    hiz = {}
    for i in izin:
        p = Path(f"/sys/devices/system/cpu/cpu{i}/cpufreq/cpuinfo_max_freq")
        hiz[i] = int(oku(p)) if p.exists() else 0
    cpular = sorted(i for i in izin if hiz[i] == max(hiz.values()))[:10]
    os.sched_setaffinity(0, cpular)
    print("Yük", os.getloadavg(), "CPU", cpular)
    with tempfile.TemporaryDirectory(dir="build", prefix="sure185-") as d:
        td = Path(d)
        gorev(td)
        esik(td)
        tablo(td)


if __name__ == "__main__":
    main()
