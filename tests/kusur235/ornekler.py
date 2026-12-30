"""Yanlış kaynak, çalışan karşılığı, ilk kod, işaret edilen yer ve ileti parçaları."""


def govde(s):
    return "işlev f(){ " + s + " }"


# Konumu, kaynakta işaretlenen parçanın önündeki UTF-8 baytlarından hesapla.
ORNEK = {
    "esles": (govde("değişken x = eşleş 1 { _ => {} };"), govde("eşleş 1 { _ => {} }"),
              "P010", "eşleş", ("'eşleş' bir deyimdir", "kollara taşıyın")),
    "ham": (govde("r#;"), govde('r#"a"#;'), "L013", "#", ("Ham metin", "çift tırnak", "aynı sayıda")),
    "kapanis": (govde("|x| x;"), govde("|x: tam32| x;"), "P013", "| x;", ("Kapanış", "|x: tam32| x")),
    "ver": ("ver;", govde("ver;"), "P001", "ver", ("'ver' dosya düzeyinde", "işlevin içine")),
    "blok": ("işlev f(){", "işlev f(){}", "P071", "", ("Blok kapanmadı", "'}'")),
    "ad": ("işlev uygula() {}", "işlev calistir() {}", "P046", "uygula", ("'uygula'", "ayrılmıştır")),
    "dongu": (govde("iken doğru { kır; }"), govde("değişken i = 0; iken i < 1 { i = i + 1; }"),
              "T002", "kır", ("'kır' bir döngü komutu değildir", "koşulunu 'iken'")),
    "uye": ("kullan stdlib::ag::{dinle};", "kullan stdlib::ag::{baglan};",
            "T002", "kullan", ("dinle", "stdlib::ag", "genel adlarını")),
}
