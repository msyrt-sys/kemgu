"""İki ayrı ağaçta bütün içe aktarmalar dahil biçim ve LLVM eşliğini ölç."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.append(str(Path("tools/arac222").resolve()))
from bicim import bicimle, KEMGU


def derle(kok, yol):
    p = subprocess.run([KEMGU, "--llvm", yol], cwd=kok, capture_output=True, timeout=120)
    if p.returncode not in (0, 1) or (not p.returncode and not p.stdout):
        raise ValueError((yol, p.returncode, p.stderr[:200]))
    return p.returncode, p.stdout


def dene(ara, dosyalar, bicim=bicimle):
    once, sonra = ara / "once", ara / "sonra"
    say = Counter()
    fark = []
    for yol, veri in dosyalar.items():
        yeni = bicim(veri)
        if bicim(yeni) != yeni:
            fark.append((yol, "ikinci biçim"))
        for kok, metin in [(once, veri), (sonra, yeni)]:
            hedef = kok / yol
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_bytes(metin)
        say["değişti"] += veri != yeni
    for yol in dosyalar:
        a, b = derle(once, yol), derle(sonra, yol)
        if a != b:
            fark.append((yol, "LLVM", a[0], b[0]))
        say["IR" if not a[0] else "ret"] += 1
    print(len(dosyalar), dict(say), "fark", len(fark), flush=True)
    if fark or not say["değişti"] or not say["IR"]:
        raise ValueError(fark[:20] or "Biçimlenen veya derlenen girdi yok")


def kisa():
    yan = 'genel işlev iki(a:tam32)->tam32{ver a+a;}\n'
    ana = '''kullan yan;
işlev main()->tam32{
/* { /* } */ */ değişken s:metin=r#"a=   b
   // şaşır }"#;
ver yan::iki(21);
}
'''
    dosyalar = {"yan.kem": yan.encode(), "ana.kem": ana.replace("\n", "\r\n").encode(),
                "yarim.kem": b'/* yarim'}
    with TemporaryDirectory(dir="build") as td:
        dene(Path(td), dosyalar)


if __name__ == "__main__":
    if sys.argv[1:] == ["--depo"]:
        yollar = subprocess.check_output(["git", "ls-files", "-z", "--", "*.kem"])
        dosyalar = {y: Path(y).read_bytes() for y in yollar.decode().split("\0") if y}
        with TemporaryDirectory(dir="build", prefix="eslik255-") as td:
            dene(Path(td), dosyalar)
    else:
        kisa()
