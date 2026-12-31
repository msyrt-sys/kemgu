"""269'da ayrıntı eksiği kalan üç tanı için iki ek tur."""
from tani import ALAN

IKINCI = [
    ("T012", "yapı Ölçü { en: tam32; yük: tam32; boy: tam32; } işlev f() { değişken k = Ölçü { boy: 1, en: 2 }; }",
     "Ölçü.yük alanına değer verin.", "en: 2", "en: 2, yük: 3"),
    ("T049", "özellik Ölç { işlev en(kendin) -> tam32; } yapı S { n: tam32; } uygula Ölç için S {}",
     "Ölç.en yöntemini ekleyin.", "S {}", "S { işlev en(kendin) -> tam32 { ver 0; } }"),
    ("M001", "işlev f(x: seçimlik<sonuç<tam32,tam32>>) { eşleş x { hiç => {} değer(hata(_)) => {} } }",
     "değer → tamam dalı eksik.", "hata(_)", "_"),
]

UCUNCU = [
    ("T012", ALAN.replace("K", "Öğe").replace("b:", "güç:"),
     "Öğe.güç alanını desene ekleyin.", "Öğe { a }", "Öğe { a, güç }"),
    ("T049", "özellik P { işlev yaz(&kendin, x: tam32, y: tam32); } yapı S { n: tam32; } "
     "uygula P için S { işlev yaz(&kendin, x: tam32, y: tam64) {} }",
     "P.yaz için parametre tipi, sıra 3 farklı.", "y: tam64", "y: tam32"),
    ("M001", "işlev f(x: seçimlik<seçimlik<mantıksal>>) { eşleş x { hiç => {} "
     "değer(hiç) => {} değer(değer(yanlış)) => {} } }",
     "değer → değer → doğru dalı eksik.", "yanlış", "_"),
]
