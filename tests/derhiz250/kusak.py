"""Eski tohum, iki kuşak, tam tanı ve üç hedef için bağımsız eşlik deneyi."""
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory

BURADA = Path(__file__).resolve().parent
sys.path[:0] = [str(BURADA), str(BURADA.parent / "derhiz245")]
from kur import bagla, derle, kopyala
from eslik import ESKI, ayni, eslik, sure
from olc import metin, yaz


def kucuk_yigin():
    # test/codegen_bootstrap_harness.sh ile aynı 900 KiB sınırı.
    _, tavan = resource.getrlimit(resource.RLIMIT_STACK)
    resource.setrlimit(resource.RLIMIT_STACK, (900 * 1024, tavan))


def kusak(d, kaynak, aday):
    ilk = derle(kaynak, ESKI)
    ayni((0, ilk, b""), (0, derle(kaynak, aday), b""), "ilk kuşak")
    ikinci = bagla(d, "ikinci", ilk)
    r = subprocess.run([ikinci, "--llvm", "--tahliye", kaynak],
                       preexec_fn=kucuk_yigin, capture_output=True, check=True)
    ayni((0, ilk, b""), (r.returncode, r.stdout, r.stderr), "ikinci kuşak")
    print("Sabit nokta", ilk.count(b"\n"), "satır", flush=True)
    return ikinci


def tani(aday, ikinci):
    yollar = sorted(Path("test/check_korpus").glob("*.kem"))
    hatali = 0
    for p in yollar:
        def al(x):
            r = subprocess.run([x, "--checkdump", p], capture_output=True, timeout=30)
            if r.returncode != 0 or not (r.stdout or r.stderr):
                raise ValueError((x, p, r.returncode))
            return r.returncode, r.stdout, r.stderr

        a = al(ESKI)
        ayni(a, al(aday), p)
        ayni(a, al(ikinci), p)
        hatali += not (a[1] + a[2]).startswith(b"OK")
    if not 0 < hatali < len(yollar):
        raise ValueError("Ayırt edici tanı yok")
    print("Tanı", len(yollar), "hatalı", hatali, flush=True)


def ic_sinama(d, kaynak, boz=False):
    s = metin(kaynak)
    ana = "\nişlev main() -> tam32 {"
    if s.count(ana) != 1:
        raise ValueError("Giriş sayısı")
    s = s.replace(ana, "\nişlev asil_ana() -> tam32 {") + "\n" + metin(BURADA / "sina.kem.in")
    deneyler = [(0, s)]
    if boz:
        for eski, yeni, rc in [
            ("p.sayi_surum = p.sayi_surum + 64;", "p.sayi_surum = p.sayi_surum;", 14),
            ("sayi_yenile(p);\n    değişken h: HamAgac", "değişken h: HamAgac", 19),
            ("p.sayi_yanit = [];", "p.sayi_surum = 0;", 21),
            ("eğer dugum == idx { ver 1; }", "eğer dugum == idx { ver 0; }", 32),
            ("ver tam_metin(v);", "ver tam_metin(v + 1);", 41),
            ("p.si_tam = [];\n    p.si_ad = na;", "p.si_ad = na;", 46),
            ("p.gecici_son = bas;", "p.gecici_son = 0;", 51),
        ]:
            if s.count(eski) != 1:
                raise ValueError(eski)
            deneyler.append((rc, s.replace(eski, yeni)))
    for beklenen, girdi in deneyler:
        p = d / "sina.kem"
        yaz(p, girdi)
        x = bagla(d, "sina", derle(p))
        r = subprocess.run([x], capture_output=True, timeout=10)
        if (r.returncode, r.stdout, r.stderr) != (beklenen, b"", b""):
            raise ValueError((beklenen, r.returncode, r.stdout, r.stderr))
        print("İç sınama", beklenen, flush=True)
        x.unlink()


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="eslik250-") as tmp:
        d = Path(tmp)
        p = kopyala(d)
        ic_sinama(d, p, True)
        aday = bagla(d, "aday", derle(p), True)
        ikinci = kusak(d, p, aday)
        tani(aday, ikinci)
        eslik(aday)
        sure(d, aday)
