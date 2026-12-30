"""Her koşumda yeni ikili ve özel çalışma dizini kullan."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

from ag import ag_dene
from kahin import ARACLAR


def derle(dizin, kaynak, ad):
    uzanti = ".exe" if os.name == "nt" else ""
    arac = "build/kemgu" + uzanti
    ll = dizin / (ad + ".ll")
    hedef = dizin / (ad + uzanti)
    subprocess.run([arac, "--check", kaynak], check=True)
    with ll.open("wb") as cikti:
        subprocess.run([arac, "--llvm", kaynak], stdout=cikti, check=True)
    subprocess.run(["clang", "-O2", ll, "build/kdl_runtime.o", "-pthread", "-lm",
                    "-o", hedef], check=True)
    return hedef


def dene(ikili, ad, girdi, cevap=None, kod=0):
    if cevap is None and kod == 0:
        cevap = ARACLAR[ad](girdi)
    p = subprocess.run([ikili, ad, girdi], capture_output=True, timeout=5)
    ham = ad in ("sik", "coz", "sun", "yanit", "istek")
    son = "" if ham else "\n"
    veri = p.stdout.replace(b"\r\n", b"\n") if os.name == "nt" and not ham else p.stdout
    if p.returncode != kod or not veri.strip() and kod or (
            not kod and veri != (cevap + son).encode()):
        raise AssertionError((ad, girdi[:100], kod, str(cevap)[:150],
                              p.returncode, veri[:150], p.stderr[:200]))
    return veri


def cerceve(s):
    b = s.encode()
    return f"{len(b)}\n".encode() + b


def sinamalar(ikili):
    iyi = {
        "hamle": ["7k/8/8/8/8/8/8/K7 w - -",
                  "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -",
                  "r3k2r/8/8/8/8/8/8/R3K2R b KQkq -",
                  "4k3/P7/8/3pP3/8/8/8/4K3 w - d6",
                  "4k3/8/8/r4pPK/8/8/8/8 w - f6",
                  "k7/1Q6/2K5/8/8/8/8/8 b - -",
                  "4k3/8/8/1b6/8/8/8/R3K2R w KQ -",
                  "4k3/8/8/8/2b5/8/3N4/4K3 w - -"],
        "isin": ["2", "3", "16", "23", "64"],
        "birim": ["32 F C", "98 F C", "-40 C F", "91 s dk", "1000000000 km mm",
                  "-1 mm km", "5 sa s", "0 m cm"],
        "ifade": ["2+3*4", "-(3-6)*2", "-9/4", "8-3-2", "100/5/2", "2*--4",
                  " -3 + ( 2 * 5 ) ", "1000000000"],
        "sik": ["", "çç:", "😃😃x", "a" * 103, "42::\n\nş"],
        "depo": ["koy a b\nal a", "koy c x\nkoy ç y\nal c\nsil c\nal c\nal ç",
                 "sil b\nal b", "koy a 1\nkoy a 2\nal a\n", ""],
        "sun": ["GET / HTTP/1.0\r\n\r\n", "GET /x HTTP/1.1\r\n\r\n", "?\r\n\r\n"],
        "ara": ["ç\nağaç", "a\na\nba\n\naa\n", ".*\na.b\n.*", "k\n", "x\nY"],
        "json": [json.dumps(x, ensure_ascii=False) for x in
                 ([1], [], {}, True, None, {"ç": [True, {}, [], 4.5, '",:]\\']})],
        "csv": ["a,b\nç,-3", 'ad,n\r\n"a,b",1\r\n"ç""x\ny","-22"\r\n',
                "n\n" + "1000000000\n" * 4, "a,b,c\n,,0\nx,y,2"],
    }
    kotu = {
        "hamle": ["", "8/8/8/8/8/8/8/8 w - -", "7k/8/8/8/8/8/8/K7 z - -"],
        "isin": ["0", "1", "257", "-2", ""],
        "birim": ["", "1 m s", "1 mm", "2 zz zz", "1000000001 km m", "- F C"],
        "ifade": ["", "1/0", "1 2", "2+", "()", "3)", "(2", "1000000000*2", "-"*70+"1"],
        "sik": [],
        "depo": ["koy a", "al", "sil a b", "koy ç -", "al  x"],
        "sun": [],
        "ara": ["", "\n", "x"],
        "json": ["", "[1,]", "[}", "true false", '"a', "01", "[" * 150 + "]" * 150],
        "csv": ["", "a,b", "a,b\nç,3x", "a,b\n1", 'a,b\n"x,1',
                'a,b\n"x"z,1', "a,b\na,", "n\n1000000001", "n\n-"],
    }
    if iyi.keys() != kotu.keys() or iyi.keys() != ARACLAR.keys():
        raise AssertionError("korpus eksik")
    for ad, ornekler in iyi.items():
        for s in ornekler:
            dene(ikili, ad, s)
        for s in kotu[ad]:
            dene(ikili, ad, s, kod=1)
        gir = b"".join(cerceve(s) for s in ornekler)
        bekle = b"".join(b"0 " + cerceve(ARACLAR[ad](s)) for s in ornekler)
        p = subprocess.run([ikili, ad, "--akis"], input=gir, capture_output=True,
                           timeout=5, check=True)
        if p.stdout != bekle:
            raise AssertionError((ad, "akış"))
        print(ad, len(ornekler), "eşlik", len(kotu[ad]), "ret")
    # Python yeniden serileştirirken özgün sayı ve kaçış yazımını değiştirebilir.
    dene(ikili, "json", r'[1.00,"\u00e7"]', '[\n  1.00,\n  "\\u00e7"\n]')


def kalicilik(ikili, d):
    yol = d / "defter"
    yol.touch()

    def islem(komut, kod, cevap=None):
        p = subprocess.run([ikili, "gunluk", yol, komut], capture_output=True, timeout=5)
        if p.returncode != kod or (cevap is not None and p.stdout != (cevap + "\n").encode()):
            raise AssertionError((komut, kod, p.returncode, p.stdout))

    islem("koy a 1\nkoy ş 2\nal ş", 0, "2")
    islem("al a\nsil ş", 0, "1")
    islem("al ş\nal a", 0, "-\n1")
    islem("koy x 2\nbozuk", 1)
    veri = "koy a 1\nkoy ş 2\nsil ş\n".encode()
    if yol.read_bytes() != veri:
        raise AssertionError("günlük izi")
    for son in (b"koy a", b"al a\n", b"sil\n", b"\x00\n"):
        yol.write_bytes(veri + son)
        islem("koy a 3", 1)
        if yol.read_bytes() != veri + son:
            raise AssertionError("bozuk günlük değişti")
    print("günlük 8 açılış geçti")


def main():
    with tempfile.TemporaryDirectory(dir="build", prefix="atolye-") as yol:
        d = Path(yol).resolve()
        birim = derle(d, "tests/ornek234/birim.kem", "birim")
        subprocess.run([birim], timeout=5, check=True)
        ikili = derle(d, "ornekler/atolye/ana.kem", "atolye")
        sinamalar(ikili)
        dene(ikili, "istek", "/\r\n", kod=1)
        for n in ("-1", "0", "3", "2\r\nContent-Length: 2"):
            dene(ikili, "yanit", f"HTTP/1.0 200 OK\r\nContent-Length: {n}\r\n\r\nç", kod=1)
        ag_dene(ikili)
        kalicilik(ikili, d)
        for s in ("", "çç:", "😃😃x", "a" * 103, "42::\n\nş"):
            dene(ikili, "coz", ARACLAR["sik"](s), s)
            veri = s.encode()
            for kip in ("sik", "coz"):
                veri = subprocess.run([ikili, kip, "--dosya", "-"], input=veri,
                                      capture_output=True, check=True, timeout=5).stdout
            if veri != s.encode():
                raise AssertionError("boru baytları")
        for s in ("0:x", "1", "x:y", "1:", "1048577:a", "1:z524288:ş"):
            dene(ikili, "coz", s, kod=1)
        print("ORNEK234 OK", len(ARACLAR), "proje")


if __name__ == "__main__":
    main()
