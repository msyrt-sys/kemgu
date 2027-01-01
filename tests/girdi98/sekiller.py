"""Boyutu n ile doğrusal büyüyen geçerli programlar. Her biri tek bir ad ya da düğüm tablosunu büyütür."""


def ana(s):
    return "işlev main() -> tam32 {\n" + s + "ver 0;\n}\n"


def tekrar(n, bicim, ilk=0):
    return "".join(bicim.replace("#-", str(i - 1)).replace("#", str(i)) for i in range(ilk, ilk + n))


def bol(n):
    # Bir çeşit en çok 256 varyant bildirir (T052): n varyant dolu çeşitlere bölünür.
    return [(r, min(256, n - 256 * r)) for r in range((n + 255) // 256)]


def cesit(r, b, yuk=""):
    return f"çeşit R{r} {{ " + ", ".join(f"V{i}{yuk}" for i in range(b)) + " }\n"


SEKILLER = {
    # Tek işlevin yerelleri: bildirim, okuma, yazma, kardeş kapsamlar, gölge, kapanış, küresel ad.
    "yerel": lambda n: ana(tekrar(n, "değişken x# = #;\n")),
    "yerel-okuma": lambda n: ana("değişken x0: tam32 = 1;\n" + tekrar(n, "değişken x#: tam32 = x#- + x0;\n", 1)),
    "yerel-yazma": lambda n: ana(tekrar(n, "değişken x#: tam32 = 0;\n") + tekrar(n, "x# = x# + 1;\n")),
    "kardes-blok": lambda n: ana(tekrar(n, "{ değişken a: tam32 = #; a = a + 1; }\n")),
    "yerel-blok": lambda n: ana(tekrar(n, "değişken x#: tam32 = #;\n{ değişken a: tam32 = x#; a = a + 1; }\n")),
    "yerel-dongu": lambda n: ana(tekrar(n, "değişken x#: tam32 = 0;\niken x# < 1 { x# = x# + 1; }\n")),
    "yerel-metin": lambda n: ana(tekrar(n, "değişken x#: metin = \"a\";\nyazdir_metin(x#);\n")),
    "yerel-dizi": lambda n: ana(tekrar(n, "değişken x#: Dizi<tam32> = [#];\ndizi_ekle(x#, 1);\n")),
    "yerel-kapanis": lambda n: ana(tekrar(n, "değişken x# = |a: tam32| a + #;\nx#(1);\n")),
    "yerel-yapi": lambda n: "yapı A { v: tam32; }\n" + ana(tekrar(n, "değişken x#: A = A { v: # };\nx#.v = x#.v + 1;\n")),
    "yerel-secim": lambda n: ana(tekrar(n, "değişken x#: seçimlik<tam32> = değer(#);\neşleş x# { değer(v) => { yazdir_tam(v); } hiç => { } }\n")),
    "kuresel-okuma": lambda n: "sabit K: tam32 = 1;\nküresel değişken g: tam32 = 0;\n" + ana("güvensiz {\n" + tekrar(n, "değişken x#: tam32 = K + g;\n") + "}\n"),
    # Üst düzey adlar.
    "sabit": lambda n: tekrar(n, "sabit K#: tam32 = #;\n") + ana("değişken t: tam32 = 0;\n" + tekrar(n, "t = t + K#;\n")),
    "kuresel": lambda n: tekrar(n, "küresel değişken g#: tam32 = 0;\n") + ana("güvensiz {\n" + tekrar(n, "g# = g# + 1;\n") + "}\n"),
    "islev-cagri": lambda n: tekrar(n, "işlev f#() -> tam32 { ver #; }\n") + ana("değişken t: tam32 = 0;\n" + tekrar(n, "t = t + f#();\n")),
    "ortak-sonek": lambda n: tekrar(n, "işlev is_#_sonuc_degeri() -> tam32 { ver #; }\n") + ana("değişken t: tam32 = 0;\n" + tekrar(n, "t = t + is_#_sonuc_degeri();\n")),
    # G600: yazan yolun yanında n argüman; çakışma ve `noalias` tablosu argüman başına baştan aranmamalı.
    "yazan-yol": lambda n: "yapı S { a: tam32; }\nişlev f(s: &değişken S, " + ", ".join(f"a{i}: &S" for i in range(n))
        + ") -> tam32 { ver a0.a; }\nişlev main() -> tam32 {\ndeğişken s = S { a: 1 }; değişken r = S { a: 2 };\nver f(&değişken s, "
        + ", ".join(["&r"] * n) + ");\n}\n",
    "parametre": lambda n: "işlev f(" + ", ".join(f"a{i}: tam32" for i in range(n)) + ") -> tam32 {\nver " + "a0;\n}\n"
        + ana("f(" + ", ".join(str(i) for i in range(n)) + ");\n"),
    "metin": lambda n: ana(tekrar(n, "yazdir_metin(\"m#\");\n")),
    # Yapılar ve çeşitler.
    "alan": lambda n: "yapı A {\n" + tekrar(n, "x#: tam32;\n") + "}\n" + ana(""),
    "alan-erisim": lambda n: "yapı A {\n" + tekrar(n, "x#: tam32;\n") + "}\nişlev f(a: &A) -> tam32 {\ndeğişken t: tam32 = 0;\n"
        + tekrar(n, "t = t + a.x#;\n") + "ver t;\n}\n" + ana(""),
    "alan-literal": lambda n: "yapı A {\n" + tekrar(n, "x#: tam32;\n") + "}\n" + ana("değişken a: A = A { "
        + ", ".join(f"x{i}: {i}" for i in range(n)) + " };\n"),
    "yapi": lambda n: tekrar(n, "yapı A# { v: tam32; }\n") + ana(tekrar(n, "{ değişken a: A# = A# { v: # }; }\n")),
    "cesit": lambda n: "".join(cesit(r, b) for r, b in bol(n)) + ana(""),
    "cesit-esles": lambda n: "".join(cesit(r, b) + f"işlev f{r}(r: R{r}) -> tam32 {{\neşleş r {{\n"
        + tekrar(b, f"R{r}::V# => {{ ver #; }}\n") + "}\nver 0;\n}\n" for r, b in bol(n)) + ana(""),
    "cesit-yuk": lambda n: "".join(cesit(r, b, "(tam32)") + f"işlev f{r}(r: R{r}) -> tam32 {{\neşleş r {{\n"
        + tekrar(b, f"R{r}::V#(a) => {{ ver a; }}\n") + "}\nver 0;\n}\n" for r, b in bol(n)) + ana(""),
    "esles-tam": lambda n: "işlev f(r: tam32) -> tam32 {\neşleş r {\n" + tekrar(n, "# => { ver #; }\n") + "_ => { ver 0; }\n}\nver 0;\n}\n" + ana(""),
    "metot": lambda n: "yapı S { s: tam32; }\nuygula S {\n" + tekrar(n, "işlev m#(&kendin) -> tam32 { ver kendin.s; }\n") + "}\n"
        + ana("değişken s: S = S { s: 1 };\ndeğişken t: tam32 = 0;\n" + tekrar(n, "t = t + s.m#();\n")),
    "uygula": lambda n: "özellik P { işlev p(&kendin) -> tam32; }\n"
        + tekrar(n, "yapı A# { v: tam32; }\nuygula P için A# { işlev p(&kendin) -> tam32 { ver kendin.v; } }\n") + ana(""),
    # Deyimler ve ifadeler.
    "dizi-literal": lambda n: ana("değişken d: Dizi<tam32> = [" + ", ".join(str(i) for i in range(n)) + "];\n"),
    "eger": lambda n: ana("değişken t: tam32 = 0;\n" + tekrar(n, "eğer t == # { t = t + 1; }\n")),
    "generic": lambda n: "işlev f<T>(x: T) -> T { ver x; }\n" + tekrar(n, "yapı A# { v: tam32; }\n")
        + ana(tekrar(n, "f::<A#>(A# { v: # });\n")),
    "sabit-zincir": lambda n: "sabit S0: tam32 = 0;\n" + "".join(f"sabit S{i}: tam32 = S{i-1} + 1;\n" for i in range(1, n)) + ana(""),
    "generic-yapi": lambda n: "yapı K<T> { v: T; }\n" + tekrar(n, "yapı Y# { v: tam32; }\nişlev f#(k: K<Y#>) -> tam32 { ver k.v.v; }\n") + ana(""),
}
