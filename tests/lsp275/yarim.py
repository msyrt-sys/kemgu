"""Her öneki artımlı gönder, tam metinle sınayıp geçerli sürüme dön."""
from pathlib import Path
import sys

sys.path.insert(0, "tests/lsp255")
from olc import denetle, oturum, aralik
from duzenle import yer

ILK = 'işlev ölç() -> tam32 { ver 7; }\n'
SON = 'işlev main() -> tam32 { ver ölç(); }'
ORNEKLER = (
    'işlev f() { değişken x = ölç(); yazdir_tam(x); }',
    '/* iç /* 😀 */ dış */\nişlev f(){ yazdir("çığ😀"); }',
    'işlev f() -> seçimlik<tam32> { ver değer(ölç()); }',
    'yapı Kare { sayı: tam32; }\nişlev f(){ değişken k = Kare { sayı: ölç() }; }',
    'işlev f(){ yazdir(r##"😀satır\nson"##); }',
)


def dene(komut):
    say = hatali = 0
    with oturum(komut) as o:
        denetle(o.ac(ILK) == [], "başlangıç")
        surum = 1
        for ornek in ORNEKLER:
            s = ILK
            for harf in ornek:
                son = yer(s, len(s))
                s += harf
                surum += 1
                t = o.degistir(surum, dict(range=dict(start=son, end=son), text=harf))
                say += 1
                hatali += bool(t)
                p = yer(s, len(s))
                o.belge("completion", p)
                o.belge("signatureHelp", p)
                tanim = o.belge("definition", yer(s, s.index("ölç")))
                denetle(tanim and tanim["range"] == aralik(0, len("işlev "), len("ölç")), s)
                surum += 1
                denetle(o.degistir(surum, dict(text=s)) == t, ("tam metin", s, t))
            denetle(not t, (s, t))
            # Bu kez tam metinle araya girmeden geri sil ve baştan sona yaz.
            for ek in [""] * len(ornek) + list(ornek):
                sil = not ek
                a = len(s) - int(sil)
                fark = dict(range=dict(start=yer(s, a), end=yer(s, len(s))),
                            text=ek)
                s = s[:a] + fark["text"]
                surum += 1
                t = o.degistir(surum, fark)
            denetle(s == ILK + ornek and not t, ("geri silme", s, t))
            surum += 1
            denetle(o.degistir(surum, dict(text=ILK)) == [], "temizleme")
        tam = ILK + SON
        denetle(o.degistir(surum+1, dict(text=tam)) == [], "toparlanma")
        p = yer(tam, tam.rindex("ölç"))
        r = o.belge("references", p)
        denetle([x["range"]["start"] for x in r] == [yer(tam, tam.index("ölç")), p], r)
    denetle(say == sum(map(len, ORNEKLER)) and 0 < hatali < say, say)
    print(f"Yarım kod {say} önek, {hatali} tanılı, {3*say} sorgu, toparlanma OK")


if __name__ == "__main__":
    dene([sys.executable, "-B", "tools/lsp/sunucu.py"])
