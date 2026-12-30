"""Aynı gerçek sunucuda 20 bin bozuk veya yarım düzenleme ve aralıklı tam yenileme."""
from random import Random
import sys

from olc import oturum, denetle, konum
from belge import Belge

ORNEK = ('işlev topla(a: tam32, b: tam32) -> tam32 { ver a+b; }\n'
         'işlev main() -> tam32 { ver topla(2, 3); }')
EKLER = (' ', 'ç', '😀', '\n', '/*', '*/', '(', ')', '}', '{', '[', ']', '//',
         '0', ',', ';', '\\', '"', "'", 'r##"', '"##', 'işlev ', 'ver ', 'topla(', '::')


def yer(s, i):
    on = s[:i]
    return konum(on.count("\n"), len(on.rsplit("\n", 1)[-1].encode("utf-16-le")) // 2)


def kos(komut):
    r = Random(255)
    s = ORNEK
    b = Belge(s)
    hatali = tam = sorgular = 0
    with oturum(komut) as o:
        denetle(o.ac(s) == [], "Başlangıç tanısı")
        surum = 1
        for i in range(1, 20001):
            a = r.randrange(len(s)+1)
            z = min(len(s), a + r.randrange(5))
            ek = r.choice(EKLER) if a == z or r.randrange(3) else ""
            if i % 50 == 0:
                a, z, ek = 0, len(s), ORNEK[:r.randrange(1, len(ORNEK))]
            if s[a:z] == ek:
                ek += "ş"
            fark = dict(range=dict(start=yer(s, a), end=yer(s, z)), text=ek)
            s = s[:a] + ek + s[z:]
            b.degistir(fark)
            taze = Belge(s)
            denetle((b.satir, b.dizin, b.baslar) == (taze.satir, taze.dizin, taze.baslar), (i, s))
            surum += 1
            tani = o.degistir(surum, fark)
            hatali += bool(tani)
            if i % 5 == 0:
                ad = ("completion", "definition", "signatureHelp", "references")[i//5 % 4]
                o.belge(ad, yer(s, a+len(ek)))
                sorgular += 1
            if i % 97 == 0:
                surum += 1
                denetle(o.degistir(surum, dict(text=s)) == tani, (i, s, tani))
                tam += 1
        denetle(o.degistir(surum+1, dict(text=ORNEK)) == [], "Son metin toparlanmadı")
        denetle(o.belge("definition", yer(ORNEK, ORNEK.rindex("topla")))["range"]["start"]
                == konum(0, len("işlev ")), "Son tanım")
    denetle(i == 20000 and hatali > 0 and tam == i//97 and sorgular == i//5, (i, hatali, tam))
    print(f"{i} düzenleme, {hatali} tanılı, {sorgular} sorgu, {tam} tam karşılaştırma OK")


if __name__ == "__main__":
    kos([sys.argv[1], "--lsp"] if sys.argv[1:] else [sys.executable, "-B", "tools/lsp/sunucu.py"])
