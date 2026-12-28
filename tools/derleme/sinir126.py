"""e52574b8 için sayısal sınır tanıkları. Sadece geçici derleyici kopyasına işaret ekler."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from deney126 import KAYNAK, kopyala, kur
from aile import kaynak, yaz

# Satır, o satırın hemen önünde görülebilen ilk sınır koşulu.
KOSUL = {
    5370: "(k == TK_CAGRI) ve (der >= 8)",
    5407: "(f >= 0) ve (der >= 6)",
    7126: "p.ma_derin >= 8",
    9330: "(dizi_al(p.at_n, y) >= 0) ve (dizi_al(p.at_n, y) != n)",
    9847: "dizi_boyut(p.kes_fn) > 4096",
    15550: "derinlik > 16",
    15844: "p.ea_derinlik >= 32",
    15920: "p.k_derin >= 8",
    16332: "p.ds_n - taban >= 64",
    16640: "der > 24",
    17136: "dr > 64",
    17969: "derinlik > 64",
    35991: "adim >= 8",
    37472: "p.rt_yigin_n >= 32",
    37530: "p.rt_yigin_n >= 32",
    4656: "yeniden_bul(p, o, ad) >= 0",
    4677: "yeniden_bul(p, dizi_al(p.si_nok, j), dizi_al(p.si_ad, j)) >= 0",
    4693: "mp.glob_d >= 16",
}


def metin(ad, n):
    b = ""
    m = "ver 0;"
    if ad in ("çağrı", "görev", "çevrim", "kaçış"):
        rt = "gerçekzamanlı " if ad == "çevrim" else ""
        p, x = ("x: Dizi<tam32>", "x") if ad == "kaçış" else ("", "")
        for i in range(n):
            ifade = f"f{i+1}({x})" if i+1 < n else ("f0()" if rt else "0")
            b += f"{rt}işlev f{i}({p}) -> tam32 {{ ver {ifade}; }}\n"
        m = "ver f0();"
        if ad == "kaçış":
            m = "değişken x: Dizi<tam32> = [1]; ver f0(x);"
        if ad == "görev":
            m = "eşleş görev_başlat(|| f0()) { tamam(g) => { görev_birleştir(g); } hata(e) => { } } ver 0;"
    elif ad == "sabit":
        for i in range(n):
            deger = f"A{i-1}" if i else "0"
            b += f"sabit A{i}: tam32 = {deger};\n"
        b += f"gerçekzamanlı işlev f() -> tam32 {{ ver A{n-1}; }}"
        m = "ver f();"
    elif ad == "alıcı":
        b = "yapı A { x: tam32; } yapı B { x: A; } işlev f(a: B) -> tam32 {\n"
        b += "".join(f"değişken y{i} = a.x.x;\n" for i in range(n)) + "ver 0; }"
    elif ad == "uç":
        # Sonraki blokta aynı adı bu kez kanal olarak bağla.
        m = "değişken k0: kanal<tam32> = kanal_oluştur(2);\n"
        for i in range(n):
            m += "eğer doğru { "
            if i:
                m += f"değişken k{i}: kanal<tam32> = kanal_oluştur(2); "
            m += f"değişken k{i+1}: gönderen<tam32> = gönderen(k{i}); }}\n"
        m += "ver 0;"
    elif ad == "yerel":
        b = "işlev f() -> tam32 {" + "".join(f"değişken x{i}: tam32 = 0;" for i in range(n)) + "ver 0; }"
        m = "ver f();"
    elif ad == "tahliye":
        b = "yapı A { a: " + "seçimlik<"*n + "metin" + ">"*n + "; }"
    elif ad == "mono":
        b = "".join(f"yapı A{i}<T> {{ a: Dizi<A{i+1}<T>>; }}\n" for i in range(n-1))
        b += f"yapı A{n-1}<T> {{ a: Dizi<T>; }}\nişlev f(x: A0<tam32>) -> tam32 {{ ver 0; }}"
    elif ad in ("sarma", "metin"):
        b = 'işlev f(a: metin) -> metin { ver metin_birlestir(a, "s"); }'
        m = 'değişken s: metin = ""; s = ' + "metin_birlestir("*n
        m += ("f(s)" if ad == "sarma" else "s") + ', "a")'*n + "; ver 0;"
    elif ad == "somut":
        return "yapı Kut<T> { v: T; }\n" + kaynak("somut", n, False)["ana.kem"]
    elif ad == "varyant":
        b = "çeşit A { " + ", ".join(f"V{i}" for i in range(n)) + " }"
    else:
        raise ValueError(ad)
    return b + "\nişlev main() -> tam32 { " + m + " }"


def dosyalar(ad, n):
    if ad == "tip":
        d = {f"m{i}.kem": f"genel kullan m{i+1}::{{A}};\n" for i in range(n)}
        d[f"m{n}.kem"] = "genel yapı A { x: tam32; }"
        d["b.kem"] = "genel yapı A { y: tam32; }"
        d["ana.kem"] = ("kullan b;\nkullan m0::{A};\nişlev f(a: A) -> tam32 { ver 0; }\n"
                        "işlev main() -> tam32 { ver 0; }")
        return d
    if ad not in ("yol", "seç", "yıldız"):
        return {"ana.kem": metin(ad, n)}
    son = "*" if ad == "yıldız" else "{f}"
    d = {f"m{i}.kem": f"genel kullan m{i+1}::{son};\n" for i in range(n)}
    d[f"m{n}.kem"] = "genel işlev f() -> tam32 { ver 0; }"
    d["ana.kem"] = ("kullan m0;\nişlev main() -> tam32 { ver m0::f(); }" if ad == "yol" else
                    "kullan m0::" + son + ";\nişlev main() -> tam32 { ver f(); }")
    return d


def dene(x, d, ad, n, satir, esikte):
    yol = yaz(d, dosyalar(ad, n))
    sec = ["--llvm", "--tahliye", "--tahliye-uret", yol]
    a = subprocess.run(["build/codegen", *sec], capture_output=True, timeout=45)
    b = subprocess.run([x, *sec], capture_output=True, timeout=45)
    c = subprocess.run(["build/codegen", "--checkdump", yol], capture_output=True, check=True, timeout=45)
    iz = {f"E{i}".encode() for i in KOSUL}
    kalan = b"".join(t for t in b.stderr.splitlines(True) if t.strip() not in iz)
    if (a.returncode, a.stdout, a.stderr) != (b.returncode, b.stdout, kalan):
        raise ValueError((ad, n, "sayaç çıktıyı değiştirdi"))
    if satir and (f"E{satir}".encode() in b.stderr.splitlines()) != esikte:
        raise ValueError((ad, n, satir, b.stderr[:100]))
    tani = ({"sabit": b"RT005", "yıldız": b"T002", "varyant": b"T052"}.get(ad) if esikte
            else b"RT003" if ad == "çevrim" else None)
    if ad == "tip":
        tani = b"T002"
        if c.stdout.count(b"T002") != 1 + int(esikte):
            raise ValueError((ad, n, c.stdout[:100]))
    if tani:
        if not c.stdout.startswith(tani + b"\t") or a.returncode != 1 or not a.stderr.startswith(tani):
            raise ValueError((ad, n, c.stdout[:80], a.stderr[:80]))
    elif c.stdout != b"OK\n" or a.returncode or not a.stdout.startswith(b"target triple"):
        raise ValueError((ad, n, c.stdout[:80], a.stderr[:80]))
    sonuc = c.stdout.split()[0].decode()
    if ad in ("yol", "seç"):
        ir = subprocess.run(["clang", "-x", "ir", "-c", "-", "-o", d / "a.o"],
                            input=a.stdout, capture_output=True, timeout=15)
        if ir.returncode != int(esikte) or (esikte and b"undefined value" not in ir.stderr):
            raise ValueError((ad, n, ir.returncode, ir.stderr[:160]))
        sonuc += " · " + ("tanımsız çağrı" if esikte else "IR geçti")
    print(ad, n, satir, sonuc, flush=True)


def ana():
    Path("build/oneri").mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir="build/oneri") as td:
        d = Path(td).resolve().relative_to(Path.cwd())
        kopyala(d, "")
        s = (d / KAYNAK).read_text(encoding="utf-8").splitlines(True)
        for i, kosul in KOSUL.items():
            s[i-1] = f'    eğer {kosul} {{ yazdir_hata("E{i}"); }}\n' + s[i-1]
        (d / KAYNAK).write_text("".join(s), encoding="utf-8", newline="")
        x = kur(d)
        for ad, n, satir in [
            ("çağrı", 26, 16640), ("çağrı", 66, 17136), ("görev", 17, 15550),
            ("kaçış", 33, 15844), ("yerel", 65, 16332), ("tahliye", 65, 17969),
            ("mono", 9, 7126), ("sarma", 6, 5407), ("metin", 9, 5370),
            ("somut", 4097, 9847), ("varyant", 257, None), ("sabit", 33, 37472),
            ("çevrim", 34, 37530), ("yol", 9, 4656), ("seç", 9, 4677), ("yıldız", 17, 4693),
            ("tip", 8, 35991), ("uç", 9, 15920), ("alıcı", 257, 9330),
        ]:
            for boy in (n-1, n):
                with TemporaryDirectory(dir=d) as alt:
                    dene(x, Path(alt), ad, boy, satir, boy == n)


if __name__ == "__main__":
    ana()
