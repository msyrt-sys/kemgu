"""Uç değerler için bağımsız kabul ve çıktı denetimi."""

import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from ortak import derle, kos, kutuphane

JSON = """
işlev main() -> tam32 {
    değişken s: metin = dosya_oku("girdi");
    eğer metin_esit(s, "sonsuz") {
        // D-1326: taşan metin sıfır verir. Yazıcıya gerçekten sonsuz değer gönder.
        eğer metin_kesirli_gecerli("1e999") veya metin_kesirli("1e999") != 0.0 { ver 1; }
        değişken sonsuz: kesirli64 = 1.0e308 * 2.0;
        eğer sonsuz <= 1.7976931348623157e308 { ver 2; }
        değişken d: Dizi<JsonDeger> = [JsonDeger::Ondalik(sonsuz)];
        yazdir_metin(yaz(JsonDeger::Dizi(d)));
        ver 0;
    }
    eşleş json_ayristir(s) {
        hata(h) => { yazdir_metin("RED"); }
        tamam(x) => { yazdir_metin(yaz(x)); }
    }
    ver 0;
}
"""
MEDYAN = """
işlev main() -> tam32 {
    değişken alt: tam32 = -2147483647 - 1;
    değişken ust: tam32 = 2147483647;
    değişken bos: Dizi<tam32> = [];
    değişken tek: Dizi<tam32> = [alt];
    değişken ikili: Dizi<tam32> = [ust, alt];
    değişken tekrar: Dizi<tam32> = [ust, ust];
    dene(bos); dene(tek); dene(ikili); dene(tekrar);
    yazdir_tam(ust + 1);
    ver 0;
}
işlev dene(d: Dizi<tam32>) {
    eşleş MEDYAN(d) {
        hiç => { yazdir_metin("yok"); }
        değer(v) => { yazdir_tam(v); }
    }
}
"""


def kontrol(td, tah):
    ikili = derle(td, kutuphane("json") + JSON, tah, tah)
    iyi = [-(2**63), 2**63 - 1, "ı", "a\b\f\u0001", [], [1], {"İ": ["😀", "ğ"]}]
    red = [
        b"",
        b"01",
        b"-01",
        b"00.1",
        b"NaN",
        b"Infinity",
        b"-Infinity",
        b"1e9999",
        b"-1e9999",
        str(2**63).encode(),
        str(-(2**63) - 1).encode(),
        b'"a\x01"',
        b'"\xc4"',
        b'"\xc0\x80"',
        b'"\xed\xa0\x80"',
        b'"\xf4\x90\x80\x80"',
        b'"\x80"',
        b'"\xf0\x80\x80\x80"',
        b'"\xe0\x80\x80"',
        b"[" * 10000 + b"0" + b"]" * 10000,
    ]

    def sonuc(girdi):
        (td / "girdi").write_bytes(girdi)
        return kos(ikili).removesuffix(b"\n")

    for v in iyi:
        gelen = sonuc(json.dumps(v, ensure_ascii=False).encode())
        if json.loads(gelen) != v:
            raise ValueError((v, gelen))
    if sonuc(b"sonsuz") != b"":
        raise ValueError("Sonsuz değer yazıldı")
    if sonuc(b"-0.0") != b"-0":
        raise ValueError("Eksi sıfırın işareti kayboldu")
    for girdi in red:
        if sonuc(girdi) != b"RED":
            raise ValueError(f"Red bekleniyordu {girdi[:40]!r}")
    for n in [128, 129]:
        d = b"[" * n + b"0" + b"]" * n
        if sonuc(d) != (d if n == 128 else b"RED"):
            raise ValueError(f"Derinlik sınırı {n}")
    for mod, ad in [("istatistik", "ist_medyan"), ("temel/sayisal", "medyan")]:
        e = derle(td, kutuphane(mod) + MEDYAN.replace("MEDYAN", ad), tah, tah)
        alt, ust = -(2**31), 2**31 - 1
        bek = f"yok\n{alt}\n{int((alt+ust)/2)}\n{ust}\n{alt}\n".encode()
        g = kos(e)
        if bek != g:
            raise ValueError((ad, bek, g))
    for mod, islev in [
        ("istatistik", "ist_kok_tam"),
        ("temel/sayisal", "karekok"),
        ("temel/matematik", "kok_tam"),
    ]:
        kaynak = (
            kutuphane(mod)
            + """
işlev main() -> tam32 {
    yazdir_tam(KOK(2147483647));
    yazdir_tam(KOK(0));
    yazdir_tam(KOK(2));
    ASAL
    ver 0;
}
""".replace("KOK", islev).replace(
                "ASAL",
                "eğer değil asal_mi(2147483647) { ver 1; }" if mod == "temel/matematik" else "",
            )
        )
        # 2**31-1 için bölünebilirliği bağımsız denetle.
        if any((2**31 - 1) % i == 0 for i in range(2, math.isqrt(2**31 - 1) + 1)):
            raise ValueError("Asallık beklentisi yanlış")
        if kos(derle(td, kaynak, tah, tah)) != f"{math.isqrt(2**31-1)}\n0\n1\n".encode():
            raise ValueError(islev)
    print(f"Uç değerler {len(iyi)+len(red)+4} JSON ve 20 sayı, tahliye={tah}")


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        for tah in (False, True):
            kontrol(Path(td), tah)
