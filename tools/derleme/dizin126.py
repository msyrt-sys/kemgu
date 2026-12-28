"""Öneri kopyasında iki büyüme tanığı ve güncelleme sabotajları. Depo kökünden çalışır."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, "test/buyume124")
from aile import kaynak, yaz


TAM = dict(oz_sira="oz_dug", desen_dizin="dy_node", desen_alan_dizin="dyf_node",
           rt_dizin="rt_node", rt_sira_dizin="rt_sira", gnd_x="gen_node")
METIN = dict(tn_yer_dizin="tn_ad", uye_dizin="uye_mod", mod_dizin="mod_ad")


def tanik(n, boz):
    # İlk program son anahtarı, ikincisi arada yeniden boyutlandırıp aynı anahtarı sınar.
    ek = []
    sorgu = {}
    for dizin, alan in {**TAM, **METIN}.items():
        tam = dizin in TAM
        anahtar = "i" if tam else "ad"
        ek.append(f"dizi_ekle(p.{alan}, {anahtar});")
        fn = "dzt_ilk" if tam else "dz_ilk"
        sorgu[dizin] = f"{fn}(&değişken p.{dizin}, p.{alan}, {anahtar})"
    ek.extend(["dizi_ekle(p.cv_ad, ad);", "dizi_ekle(p.cv_cesit, ad);", "dizi_ekle(p.cv_pc, 0);",
               "dizi_ekle(p.cc_ad, ad);", "dizi_ekle(p.pa_node, i);", "dizi_ekle(p.fg_nd, i);",
               "dizi_ekle(p.ku_tak, ad);", "lin_ekle(&değişken p, ad, i, 0);"])
    sorgu.update(cv="cv_ilk(&değişken p, ad)", cc="cc_idx(&değişken p, ad)",
                 pa="pa_sira_bul(&değişken p, i)", fg="fg_ilk(&değişken p, i)",
                 lin="lin_idx(&değişken p, ad)", bag="kh_ara(p.ku_tak, p.kuk_k, p.kuk_kap, ad)")
    hata = [f'eğer {ifade} != i {{ ysat("{ad}"); }}' for ad, ifade in sorgu.items()]
    # Önce 33 kaydı gerçekten dizinle. Bozmada son kaydın eklenmesini atla.
    return f"""
işlev main() -> tam32 {{
    değişken p: Ayr = ayr_olustur("");
    değişken i: tam32 = 0;
    iken i < {n} {{
        değişken ad: metin = reg_str(i);
        {' '.join(ek)}
        eğer (i == 32) veya (i == {n-1}) {{
            bag_dizini(&değişken p);
            {' '.join(hata)}
        }}
        i = i + 1;
    }}
    p.kyg_hazir = doğru;
    ky_govde_sifirla(&değişken p, 8);
    eğer p.kyg_hazir {{ ysat("ky"); }}
    p.pa_base = i;
    eğer pa_sira_bul(&değişken p, 0) >= 0 {{ ysat("pa_base"); }}
    lin_ekle(&değişken p, reg_str(0), 0, 0);
    dizi_yaz(p.lin_ad, i, "");
    eğer lin_idx(&değişken p, reg_str(0)) != 0 {{ ysat("gölge"); }}
    p.lin_basla = i;
    eğer lin_idx(&değişken p, reg_str(0)) >= 0 {{ ysat("kapsam"); }}
    ver 0;
}}
""", sorted([*sorgu, "ky"]) if boz else []


def atla(s, n):
    # Yalnız bu kopyada son girdinin dizine yazılmasını engelle.
    for ad, eski, yeni in [
        ("dz_ilk", "iken z.boy < n", f"iken (z.boy < n) ve (z.boy < {n-1})"),
        ("dzt_ilk", "iken z.boy < n", f"iken (z.boy < n) ve (z.boy < {n-1})"),
        ("cv_esle", "iken p.cvh_boy < n", f"iken (p.cvh_boy < n) ve (p.cvh_boy < {n-1})"),
        ("cc_idx", "iken p.cch_boy < n", f"iken (p.cch_boy < n) ve (p.cch_boy < {n-1})"),
        ("pa_sira_bul", "iken p.pah_boy < n", f"iken (p.pah_boy < n) ve (p.pah_boy < {n-1})"),
        ("bag_dizini", "iken p.kuk_boy < n", f"iken (p.kuk_boy < n) ve (p.kuk_boy < {n-1})"),
        ("fg_ilk", "dizi_boyut(p.fg_nd);", f"dizi_boyut(p.fg_nd); eğer n == {n} {{ n = n - 1; }}"),
        ("ky_govde_sifirla", "p.kyg_hazir = yanlış;", "")]:
        a = s.index("işlev " + ad + "(")
        b = s.index("\n}", a)
        if s[a:b].count(eski) != 1:
            raise ValueError(ad)
        s = s[:a] + s[a:b].replace(eski, yeni) + s[b:]
    return s


def sina(kopya):
    with tempfile.TemporaryDirectory(dir="build/oneri") as td:
        d = Path(td)
        shutil.copyfile("selfhost/konak.kem", d / "konak.kem")
        s = (kopya / "selfhost/codegen.kem").read_text(encoding="utf-8")
        s = s.replace("işlev main() -> tam32 {", "işlev eski_ana() -> tam32 {")
        for n in (35, 131):
            for boz in (False, True):
                ana, beklenen = tanik(n, boz)
                (d / "deney.kem").write_text((atla(s, n) if boz else s) + ana,
                                            encoding="utf-8", newline="")
                x = d / "deney"
                x.unlink(missing_ok=True)
                with (d / "deney.ll").open("wb") as ir:
                    subprocess.run(["build/kemgu", "--llvm", "--tahliye", d / "deney.kem"],
                                   stdout=ir, check=True)
                subprocess.run(["clang", "-O0", d / "deney.ll", "build/kdl_runtime.o",
                                "-lm", "-lpthread", "-o", x], check=True)
                sonuc = subprocess.check_output([x]).decode().splitlines()
                x.unlink()
                if sorted(sonuc) != beklenen:
                    raise ValueError((n, boz, sonuc, beklenen))
                print(n, "kırmızı" if boz else "temiz", *sonuc)
            for ad in "çeşit özellik somut bağ modül modüller iç_dizi desen_yapı gerçekzamanlı opak imha".split():
                for hata in (False, True):
                    yol = yaz(d, kaynak(ad, n, False, hata))
                    for kip in ("--checkdump", "--llvm"):
                        a, b = [subprocess.run([x, kip, yol], capture_output=True, timeout=30)
                                for x in ("build/codegen", kopya / "x")]
                        if (a.returncode, a.stdout, a.stderr) != (b.returncode, b.stdout, b.stderr):
                            raise ValueError((ad, n, kip, hata))
                        if kip == "--checkdump" and (a.returncode or
                                not a.stdout.startswith(b"T020\t" if hata else b"OK\n")):
                            raise ValueError((ad, a.stdout))
                        if kip == "--llvm" and a.returncode != int(hata):
                            raise ValueError((ad, a.stderr))
            print(n, "11 aile × 2 ikiz × 2 kip eşit")


if __name__ == "__main__":
    sina(Path(sys.argv[1]))
