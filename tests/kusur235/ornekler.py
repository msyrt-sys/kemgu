"""Yanlış kaynak, çalışan karşılığı, ilk kod, işaret edilen yer ve ileti parçaları."""


def govde(s):
    return "işlev f(){ " + s + " }"


# Konumu, kaynakta işaretlenen parçanın önündeki UTF-8 baytlarından hesapla.
ORNEK = {
    "esles": (govde("değişken x = eşleş 1 { _ => {} };"), govde("eşleş 1 { _ => {} }"),
              "P010", "eşleş", ("'eşleş' deyimi değer üretmez", "kollara taşıyın")),
    "ham": (govde("r#;"), govde('r#"a"#;'), "L013", "#", ("Ham metin", "çift tırnak", "aynı sayıda")),
    "kapanis": (govde("|x| x;"), govde("|x: tam32| x;"), "P013", "| x;", ("Kapanış", "|x: tam32| x")),
    "ver": ("ver;", govde("ver;"), "P001", "ver", ("'ver' dosya düzeyinde", "işlevin içine")),
    "blok": ("işlev f(){", "işlev f(){}", "P071", "", ("Blok kapanmadı", "'}'")),
    "ad": ("işlev uygula() {}", "işlev calistir() {}", "P046", "uygula", ("'uygula'", "ayrılmıştır")),
    "dongu": (govde("iken doğru { kır; }"), govde("değişken i = 0; iken i < 1 { i = i + 1; }"),
              "T002", "kır", ("'kır' bir döngü komutu değildir", "koşulunu 'iken'")),
    "uye": ("kullan stdlib::ag::{dinle};", "kullan stdlib::ag::{baglan};",
            "T002", "kullan", ("dinle", "stdlib::ag", "genel adlarını")),
    "deger": (govde("değişken x = ;"), govde("değişken x = 1;"), "P010", ";", ("'='", "değer", "';'")),
    "degilse": (govde("eğer doğru { } else {}"), govde("eğer doğru { } değilse {}"),
                "P101", "}", ("'else'", "'değilse'")),
    "taban": (govde("değişken x = 0x;"), govde("değişken x = 0x2A;"),
              "L013", "0x", ("onaltılık", "0x2A")),
    "us": (govde("değişken x = 1e+;"), govde("değişken x = 1e+2;"),
           "L013", "1e+", ("Üs", "rakam", "1e+2")),
    "nokta": (govde("değişken x = 1"), govde("değişken x = 1;"), "P082", "}", ("bildirimi", "';'")),
    "tip": (govde('değişken x: tam32 = "a";'), govde("değişken x: tam32 = 1;"),
            "T001", "değişken", ("beklenen tam32", "bulunan metin")),
    "donus": ("işlev f() -> tam32 { 42; }", "işlev f() -> tam32 { ver 42; }",
              "T047", "}", ("f değer döndürmeden", "'ver'")),
    "kosul": (govde("iken 1 {}"), govde("iken yanlış {}"), "T021", "iken", ("mantıksal", "karşılaştırma")),
    "cagri": ("işlev g(x: tam32) {} " + govde("g();"), "işlev g(x: tam32) {} " + govde("g(1);"),
              "T010", "();", ("g için argüman", "1 değer")),
    "bos": (govde("değişken d = [];"), govde("değişken d: Dizi<tam32> = [];"),
            "T014", "[]", ("Tip belirlenemedi", "tip yazın")),
    "dizi": (govde('değişken d = [1, "a"];'), govde("değişken d = [1, 2];"),
             "T013", '"a"', ("farklı tipte", "aynı tipi")),
    "ver_tipi": ('işlev f() -> tam32 { ver "a"; }', "işlev f() -> tam32 { ver 1; }",
                 "T020", "ver", ("beklenen tam32", "bulunan metin")),
}

# Yakın yazımlar ve yanlış önerinin görünmemesi gereken bağlamlar.
EK = {
    "ikili": (govde("0B_;"), govde("0B10;"), "L013", "0B", ("0 veya 1", "0b10")),
    "sekizli": (govde("0o8;"), govde("0o7;"), "L013", "0o", ("0 ile 7", "0o17")),
    "dal_cagri": (govde("eğer doğru {} else { yazdir_tam(1); }"),
                  govde("eğer doğru {} değilse { yazdir_tam(1); }"),
                  "P131", "(1)", ("'else'", "'değilse'")),
    "dal_kosul": (govde("eğer doğru {} else eğer yanlış {}"),
                  govde("eğer doğru {} değilse eğer yanlış {}"),
                  "P101", "eğer yanlış", ("'else'", "'değilse'")),
    "ayri": (govde("r #;"), govde("değişken r = 1; r;"), "L013", "#", ("Beklenmeyen karakter", "#")),
    "yalin": (govde("kır;"), govde("değişken kır = 0; kır;"),
              "T002", "kır", ("kır bu kapsamda",)),
    "ic": (govde("iken doğru { değişken f = || { kır; }; }"),
           govde("iken yanlış { değişken f = || { ver; }; }"), "T002", "kır", ("kır bu kapsamda",)),
    "islev": (govde("iken doğru { kır(); }"), "işlev kır() {} " + govde("iken yanlış { kır(); }"),
              "T002", "kır", ("kır bu kapsamda",)),
    "dal_atama": (govde("eğer doğru {} else { x = 3; }"),
                  govde("değişken x = 0; eğer doğru {} değilse { x = 3; }"),
                  "P131", "= 3", ("'else'", "'değilse'")),
    "iki_sozcuk": (govde("eğer doğru {} else if yanlış {}"),
                   govde("eğer doğru {} değilse eğer yanlış {}"),
                   "P101", "if", ("'else if'", "'değilse eğer'")),
    "fazla": (govde("eğer doğru {};"), govde("eğer doğru {}"),
              "P010", ";", ("Bloktan sonra", "Fazladan ';'")),
    "parametre": ("işlev f(x) {}", "işlev f(x: tam32) {}", "P013", ")", ("Ad ile tip", "':'")),
}
