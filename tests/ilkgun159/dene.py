"""İlk gün örneklerini gerçek derleyiciyle, her iki yönde sına."""
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys
import tempfile

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/belge"))
from tani136 import kurallar

# Satır numarasıyla bağımsız beklenti. İlk tırnaklar sorunu, sonuncular
# düzeltmeyi gösterir. Doğru programlar ölçümden önce elle yazıldı.
BEKLENTI = {
    1: "değil a", 3: "veya", 4: "değil", 5: "ve", 6: "veya", 11: "==", 12: "!=",
    23: "x = x + 1;", 24: "x = x - 1;", 25: "x = x + 1;", 26: "!=", 27: "==",
    28: "değişken x = 1;", 39: "yapı", 40: "çeşit", 41: "sabit", 42: "ver", 43: "ver",
    44: "eğer", 45: "değilse", 46: "iken", 47: "değişken i = 0; iken i < 10 { i = i + 1; }",
    48: "için i: d", 56: "olarak", 57: "işlev f() -> tam32", 58: "->", 59: "->",
    60: "'{' ve '}'", 61: "{", 63: ",", 64: ",", 65: ",", 67: ")",
    **{i: f"x = x {islec} 1;" for i, islec in enumerate("+ - * / % & | ^ << >>".split(), 13)},
    **{i: "değişken" for i in range(29, 33)}, **{i: "işlev" for i in range(33, 37)},
    37: "genel", 38: "genel", 81: "değilse eğer", 82: ";", 83: ";",
}


def dene(derleyici, yol):
    def kos(kip, kod):
        p = subprocess.run([derleyici, kip, yol], capture_output=True, timeout=10, encoding="utf-8")
        if p.returncode != kod:
            raise ValueError((no, kip, p.returncode, p.stderr))
        return p

    def derle(kaynak):
        yol.write_bytes(kaynak.encode())
        ir = kos("--llvm", 0)
        if not ir.stdout.startswith("target triple"):
            raise ValueError((no, "IR yok", ir.stderr))

    tablo = (KOK / "docs/drivers/codex159_olcum.tsv").read_text(encoding="utf-8").splitlines()
    say = Counter()
    iletiler = set()
    programlar = set()
    for no, satir in enumerate(tablo[1:], 1):
        sira, ad, kaynak, dokum, eski, artik, dogru, durum, kapsam = satir.split("\t")
        kaynak = kaynak.replace(r"\n", "\n")
        dogru = dogru.replace(r"\n", "\n")
        if int(sira) != no or kaynak in programlar or durum not in ("evet", "kısmen", "hayır"):
            raise ValueError(satir)
        programlar.add(kaynak)
        yol.write_bytes(kaynak.encode())
        ham = kos("--checkdump", 0)
        if ham.stderr or ham.stdout.strip().replace("\t", ":").replace("\n", ",") != dokum:
            raise ValueError((no, dokum, ham))
        p = kos("--check", 1)
        tanilar = re.findall(r"^hata\[(\w+)\]: (.*)", p.stderr, re.M)
        if len(tanilar) != 1 + int(artik) or not p.stdout.startswith("HATA:"):
            raise ValueError((no, tanilar, p.stdout))
        kod, ileti = tanilar[0]
        if no in BEKLENTI:
            bekle = BEKLENTI[no]
            parca = bekle if no == 60 else f"'{bekle}'"
            if (kapsam != "öneri" or ileti == eski or parca not in ileti.split(". ")[-1]
                    or list(kurallar(kod, ileti, kullanici=True))):
                raise ValueError((no, ad, bekle, ileti))
            iletiler.add(ileti)
            # Örnekteki yer tutucular, bu satırın değişkenleriyle aynı.
            if no == 47:
                # Boş sayaç gövdesini de aynen derle.
                derle(f"işlev f() {{ {bekle} }}")
            elif no != 60 and bekle.replace(" ", "") not in dogru.replace(" ", ""):
                raise ValueError((no, "öneri düzeltmede yok", bekle, dogru))
        elif ileti != eski or kapsam != ("tip" if kod.startswith("T") else "koru"):
            raise ValueError((no, eski, ileti))
        derle(dogru)
        say[kapsam] += 1
        say["artık"] += len(tanilar) - 1
    govde = (KOK / "selfhost/codegen.kem").read_text(encoding="utf-8").split("işlev ilk_ileti(")[1].split("\n}")[0]
    satirlar = re.findall(r'ver "([^"]+)";', govde)
    if len(satirlar) != len(iletiler) or set(satirlar) != iletiler:
        raise ValueError(("sınanmayan öneri", set(satirlar) ^ iletiler))
    if say != {"öneri": 56, "koru": 16, "tip": 11, "artık": 4}:
        raise ValueError(say)
    # Bağlam belirsizse genel tanı kalsın. Ayrı belirteçlerden ve geçerli
    # kullanıcı adlarından yabancı dil işleci veya anahtar sözcük türetme.
    for kaynak, kod in [
        ("fn;", "P001"),
        ("işlev f() -> tam32 { ver 1 ! 2; }", "L013"),
        ("işlev f() -> tam32 { ver 3 + +; }", "P010"),
        ("işlev f() -> tam32 { ver 1 == = 2; }", "P010"),
        ("işlev f() { değişken return = 1; return\n yazdir_tam(1); }", "P101"),
    ]:
        yol.write_bytes(kaynak.encode())
        hata = kos("--check", 1).stderr
        if not hata.startswith(f"hata[{kod}]: ") or any(m in hata for m in iletiler):
            raise ValueError((kaynak, hata))
    derle("işlev f() { değişken fn = 1; değişken true = fn; değişken None = true; }")
    derle("işlev f() { değişken x = 1; x--1; }")
    print(f"{len(programlar)} ret ve düzeltme, {len(iletiler)} farklı öneri, 7 bağlam, {dict(say)}")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=KOK / "build") as gecici:
        dene(Path(sys.argv[1]).resolve(), Path(gecici) / "ilk.kem")
