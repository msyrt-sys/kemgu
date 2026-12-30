"""Yanlış kaynak, çalışan karşılığı, ilk kod, işaret edilen yer ve ileti parçaları."""


def govde(s):
    return "işlev f(){ " + s + " }"


# Konumu, kaynakta işaretlenen parçanın önündeki UTF-8 baytlarından hesapla.
ORNEK = {
    "esles": (govde("değişken x = eşleş 1 { _ => {} };"), govde("eşleş 1 { _ => {} }"),
              "P010", "eşleş", ("'eşleş' bir deyimdir", "kollara taşıyın")),
}
