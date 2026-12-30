"""Tohumun ürettiği LLVM bloklarının dinamik komut sayısı ve bölge istekleri."""
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

BURADA = Path(__file__).resolve().parent
SINIR = Path("/home/msyrt/sinirli.sh")
EVRE = ["diger", "oku", "lex", "ayristir", "tip", "modul", "uret"]
GIRIS = dict(kaynak_oku=1, lex_et=2, parse_program=3, llvm_tip_kapisi=4,
             llvm_on_coz=5, llvm_birlesik_uret=6)
ALAN = ["komut", "istek", "bayt", "buyume", "birlesim"]


def metin(yol):
    return yol.read_text(encoding="utf-8")


def yaz(yol, s):
    yol.write_text(s, encoding="utf-8", newline="")


def aracli(ir):
    adlar = []
    sonuc = []
    ad = None
    for i, s in enumerate(ir.splitlines(keepends=True)):
        if s.startswith("define "):
            ad = s.split("@", 1)[1].split("(")[0].strip('"')
            adlar.append(ad)
            ilk = True
        if ad and (s.startswith("}") or s.rstrip().endswith(":")):
            if not ilk:
                # phi düğümleri girişte kalır. switch tablosu tek komuttur.
                if not n:
                    raise ValueError((ad, s))
                sonuc.insert(yer, f"  call void @blok245(i32 {len(adlar)-1}, i32 {n})\n")
            if s.startswith("}"):
                ad = None
            else:
                sonuc.append(s)
                if ilk and ad in GIRIS:
                    sonuc.append(f"  %eski245 = call i32 @evre245(i32 {GIRIS[ad]})\n")
                ilk = False
                yer = len(sonuc)
                n = 0
                continue
        if ad and re.match(r"  [^ ;\]\n]", s):
            n += 1
            # Yardımcıdan döndükten sonra aynı blokta ikinci çağrı olabilir.
            if not ad.startswith("kdl.") and re.search(r"call .* @kdl[._]", s):
                sonuc.append(f"  call void @sahip245(i32 {len(adlar)-1})\n")
            if " = phi " in s:
                yer += 1
            if ad in GIRIS and s.startswith("  ret "):
                sonuc.append(f"  %don245_{i} = call i32 @evre245(i32 %eski245)\n")
        sonuc.append(s)
    if set(GIRIS) - set(adlar) or len(set(adlar)) != len(adlar):
        raise ValueError("Evre veya işlev adı eksik")
    return "".join(sonuc) + "\ndeclare void @sahip245(i32)\ndeclare void @blok245(i32, i32)\ndeclare i32 @evre245(i32)\n", adlar


def olaylar(rt):
    for ad, tur in [("bolge_ayir_dene", 0), ("dizi_buyut", 1), ("metin_birlestir_b", 2),
                    ("metin_uc_r", 2), ("metin_dort_r", 2)]:
        def ekle(m):
            boy = re.search(r"i64 [^,)]*?(%\w+)\)", m[0])[1] if tur == 0 else "0"
            return m[0] + f"  call void @olay245(i32 {tur}, i64 {boy})\n"
        rt, n = re.subn(rf"^define .* @kdl_{ad}\(.*\{{\n", ekle, rt, flags=re.M)
        if n != 1:
            raise ValueError(ad)
    return rt + "\ndeclare void @olay245(i32, i64)\n"


def kur(d, ir):
    ll, adlar = aracli(ir)
    yaz(d/"say.ll", ll)
    yaz(d/"rt.ll", olaylar(metin(Path("build/kdl_runtime_lto.ll"))))
    subprocess.run(["clang", "-O2", "-c", BURADA/"say.c", "-o", d/"say.o",
                    f"-DISLEV={len(adlar)}", f"-DEVRE={len(EVRE)}"], check=True)
    subprocess.run(["clang", "-O0", d/"say.ll", d/"rt.ll", d/"say.o", "-o", d/"say"], check=True)
    return adlar


def girdiler(d):
    sys.path.insert(0, str(Path("tests/qemu").resolve()))
    from surec_elf import ORTAK, KEMGU_TUTAMAC_RT
    ek = [KEMGU_TUTAMAC_RT, "runtime/kullanici/ortak/kem_dosya_parca.kem",
          "runtime/kullanici/x86_64/parcalar/masaustu.kem", "test/kullanici/masaustu.kem"]
    masa = d/"masa.kem"
    masa.write_bytes(b"\n".join(Path(p).read_bytes() for p in (*ORTAK, *ek)))
    return {"derleyici": ["--tahliye", "selfhost/codegen.kem"],
            "masa": ["--mimari", "x86_64-none", masa],
            **{str(n): [ornek(d, n)] for n in (20, 1000)}}


def ornek(d, n):
    yol = d/f"ornek{n}.kem"
    yaz(yol, "işlev main() -> tam32 {\n    değişken x: tam32 = 1;\n" +
        "".join(f"    x = (x * 3 + {i}) & 65535;\n" for i in range(n-4)) +
        "    ver x;\n}\n")
    return yol


def olc(d, adlar, args):
    rapor = d/"rapor"
    rapor.unlink(missing_ok=True)
    cmd = ["--llvm", *args]
    eski = subprocess.run(["build/codegen", *cmd], capture_output=True, check=True)
    yeni = subprocess.run([d/"say", *cmd], capture_output=True, check=True,
                          env=dict(os.environ, D245_RAPOR=str(rapor)))
    if (eski.stdout, eski.stderr) != (yeni.stdout, yeni.stderr) or b"define " not in eski.stdout:
        raise ValueError(f"Ölçüm çıktıyı değiştirdi: {args}")
    veri = list(struct.iter_unpack("=5Q", rapor.read_bytes()))
    if len(veri) != len(EVRE)*len(adlar):
        raise ValueError("Sayaç boyu")
    return {ad: {fn: v for fn, v in zip(adlar, veri[i*len(adlar):]) if any(v)}
            for i, ad in enumerate(EVRE)}


def topla(tablo):
    return [sum(s) for s in zip(*tablo.values())] if tablo else [0]*len(ALAN)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="derhiz245-") as tmp:
        d = Path(tmp)
        adlar = kur(d, metin(Path("build/codegen.ll")))
        for ad, args in girdiler(d).items():
            veri = olc(d, adlar, args)
            if len(sys.argv) > 1:
                yaz(Path(sys.argv[1])/(ad+".json"), json.dumps(veri))
            print(ad, {e: topla(v) for e, v in veri.items()}, flush=True)
