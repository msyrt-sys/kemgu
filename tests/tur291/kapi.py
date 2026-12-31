"""Depo kökünde çalıştır. Örneği doğrudan okurun sayfasından al."""
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

import sinir
import sira
from sayfa import BELGE, DERSLER, DILLER, HTML, dogrula

EK = ".exe" if os.name == "nt" else ""
KEMGU = "build/kemgu" + EK


def iste(kosul, neden):
    if not kosul:
        raise ValueError(neden)


def oku(yol):
    return yol.read_text(encoding="utf-8")


def kos(*komut, rc=0, girdi=None):
    r = subprocess.run(komut, capture_output=True, input=girdi, timeout=6)
    iste(r.returncode == rc, (komut, r.returncode, r.stdout[:300], r.stderr))
    return r


def calistir(dizin, kod, beklenen, n, baslangic=False):
    dizin.mkdir()
    kaynak = dizin / "ana.kem"
    kaynak.write_text(kod, encoding="utf-8", newline="")
    kullanilan = sira.kavramlar(kos(KEMGU, "--ast", kaynak).stdout)
    sira.denetle(n, kullanilan, baslangic)
    cikti = yurut(kaynak)
    iste(cikti == (beklenen.replace(" / ", "\n") + "\n").encode(),
         ("çıktı", dizin.name, beklenen, cikti))
    return kullanilan


def yurut(kaynak):
    dizin = kaynak.parent
    ir = dizin / "ana.ll"
    sonuc = kos(KEMGU, "--llvm", kaynak)
    iste(sonuc.stdout and not sonuc.stderr, (kaynak, sonuc.stderr))
    ir.write_bytes(sonuc.stdout)
    ikili = dizin / ("ana" + EK)
    kos("clang", ir, "build/kdl_runtime.o", "-lm", "-pthread", "-o", ikili)
    r = kos(ikili.resolve())
    cikti = r.stdout.replace(b"\r\n", b"\n") if EK else r.stdout
    iste(not r.stderr, (dizin, r.stderr))
    return cikti


def ornek(metin):
    kod, = re.findall(r"^```kem\n(.+?)^```$", metin, re.M | re.S)
    cikti, = re.findall(r"^Çıktı `([^`\n]+)`$", metin, re.M)
    return kod, cikti


def yanlislar(kok, n, m, cozum, satirlar):
    parcalar = re.findall(r"^- `([^`\n]+)` \(([A-Z]\d{3})\) (.+)$", m, re.M)
    iste(len({p for p, _, _ in parcalar}) == 2, ("iki yanlış", n))
    for j, ((parca, kod, aciklama), satir) in enumerate(zip(parcalar, satirlar, strict=True)):
        ders, eski, yerler, ileti = satir.split("\t")
        iste(n == ders and cozum.count(eski) == 1 and len(aciklama.split()) >= 3,
             ("yanlış örneği", n, satir))
        kaynak = kok / f"{n}-yanlis{j}.kem"
        kaynak.write_text(cozum.replace(eski, parca), encoding="utf-8", newline="")
        r = kos(KEMGU, "--check", kaynak, rc=1)
        tani = r.stderr.decode()
        basliklar = re.findall(r"^hata\[(\w+)\]: (.+)$", tani, re.M)
        yer = re.findall(r"^  --> .+:(\d+:\d+)$", tani, re.M)
        gelen = ",".join(k + ":" + y for (k, _), y in zip(basliklar, yer, strict=True))
        iste(gelen == yerler and basliklar[0][0] == kod and basliklar[0][1].startswith(ileti),
             ("tanı", n, parca, yerler, tani))


def goruntule(kok):
    # Dalga 264 üretim okuyucusu her harfin kodunu, biçimini, bağını ve
    # 31/79 sütundaki satır uçlarını basar. Python düzeni bağımsız hesaplar.
    d = dogrula()
    ir = kok / "oku.ll"
    ir.write_bytes(kos(KEMGU, "--llvm", "tests/html264/oku.kem.in").stdout)
    program = kok / ("oku" + EK)
    kos("clang", ir, "build/kdl_runtime.o", "build/kdl_runtime_mmio.o",
        "-lm", "-pthread", "-o", program)
    r = kos(program.resolve(), girdi=HTML.read_bytes())
    gelen = r.stdout.decode().splitlines()
    beklenen = [d.baslik, *d.bag]
    for ad, i in d.capa:
        beklenen.extend((ad, str(i)))
    for c, bicim, bag in d.harf:
        beklenen.extend(map(str, (ord(c), bicim, bag)))
    for en in (31, 79):
        for i, j in d.satirlar(en):
            beklenen.extend((str(i), str(j)))
    for i, (a, b) in enumerate(zip(gelen, beklenen, strict=True)):
        iste(a == b, ("görüntüleyici", i, a, b))
    iste(not r.stderr, r.stderr)
    print("KEMGU-OS", len(d.harf), "harf ve biçim eşit")


def dersler(kok):
    retler = oku(Path("tests/tur291/yanlis.tsv")).splitlines()[1:]
    iste(len(retler) == 50, "50 yanlış")
    dizin = oku(BELGE / "README.md")
    iste(re.findall(r"\]\((\d+)\.md\)", dizin) == DERSLER, "dizin")
    for i, n in enumerate(DERSLER):
        m = oku(BELGE / f"{n}.md")
        iste(m.startswith(f"# {n} · ") and m.count("**Dene**") == 1, n)
        kod, cikti = ornek(m)
        kullanilan = calistir(kok / n, kod, cikti, n)
        # Bir önceki sayfaya aynen taşınmış, hâlâ derlenebilen örnek.
        if i:
            try:
                sira.denetle(DERSLER[i-1], kullanilan, baslangic=True)
            except ValueError as e:
                iste(e.args[0][0] == "sıra" and e.args[0][3], e)
            else:
                raise ValueError(("erken kullanım kabul edildi", n))
        yollar = re.findall(r"\[(Başlangıç|Çözüm)\]\(([^)]+)\) `([^`\n]+)`", m)
        iste(len(yollar) == 2 and yollar[0][2] != yollar[1][2], ("alıştırma", n))
        for (ad, yol, hedef), (etiket, dosya) in zip(yollar, [("Başlangıç", "basla"), ("Çözüm", "cozum")]):
            iste(ad == etiket and yol == f"../../ornekler/tur/{n}-{dosya}.kem", ("bağ", n))
            kaynak = oku(BELGE / yol)
            calistir(kok / f"{n}-{dosya}", kaynak, hedef, n, dosya == "basla")
        yanlislar(kok, n, m, kaynak, retler[2*i:2*i+2])
    for ad in DILLER:
        m = oku(BELGE / f"{ad}.md")
        iste(f"]({ad}.md)" in dizin and len(m.splitlines()) <= 30, ("geçiş", ad))
        kod, cikti = ornek(m)
        calistir(kok / ad, kod, cikti, "25", baslangic=True)
    print("3 geçiş, 25 örnek, 25 başlangıç, 25 çözüm, 50 ret, 24 erken kullanım reddi OK")


if __name__ == "__main__":
    bas = monotonic()
    with TemporaryDirectory(dir="build", prefix="tur291-") as td:
        dersler(Path(td))
        goruntule(Path(td))
        sinir.dene(Path(td), yurut)
    print(f"TUR291 OK {monotonic() - bas:.2f} sn")
