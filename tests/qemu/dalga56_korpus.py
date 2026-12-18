"""Dalga 55 disk ve clang kâhinini yeni kabul edilen programlara uygula."""
from pathlib import Path
import sys

from dalga55_korpus import KORPUS, kos

YENI = [
    'cg_secimlik', 'cg_sonuc', 'cg_c008_sonuc_donus', 'cg_sonuc_mantiksal_yuva',
    'cg7b_alan_sira', 'cg7b_donus', 'cg7b_karisik', 'cg7b_nokta', 'cg7b_uc_alan',
    'cg7c_coklu', 'cg7c_mutasyon', 'cg7c_nested', 'cg7c_ref_oku', 'cg8_struct_ref',
    'cg_c6_001_ic_ice', 'cg_c6_001_alan', 'cg_c6_001_parametre', 'cg_c011_tam32_alan',
    'cg8_temel', 'cg8_indeks', 'cg8_indeks_yaz', 'cg8_literal', 'cg8_boyut', 'cg8_metin',
    'cg_dar_eleman_kapasite',
    'cg7a_birlestir', 'cg7a_esit', 'cg7a_metin_donus', 'cg7a_param_bayt',
    'cg7a_turkce', 'cg7a_uzunluk',
]
EK = {
    # Gizli bölge ve altı tam sayıdan sonra iki sözcüklük yapı X7'ye sığmaz.
    'yigin': '''yapı Ikili { x: tam64; y: tam64; }
işlev topla(a: tam32, b: tam32, c: tam32, d: tam32, e: tam32, f: tam32, g: Ikili, h: tam32) -> tam32 {
    ver a + b + c + d + e + f + (g.x olarak tam32) + (g.y olarak tam32) + h;
}
işlev main() -> tam32 {
    ver topla(1, 2, 3, 4, 5, 6, Ikili { x: 7, y: 8 }, 6);
}''',
    'diziyapi': '''yapı H { a: tam32; b: tam64; }
işlev main() -> tam32 {
    değişken d: Dizi<H> = [];
    dizi_ekle(d, H { a: 1, b: 9 });
    dizi_yaz(d, 0, H { a: 10, b: 32 });
    değişken h: H = dizi_al(d, 0);
    ver h.a + (h.b olarak tam32);
}''',
    'kopya': '''yapı Y { a: tam32; b: tam64; c: tam32; }
işlev artir(y: Y) -> Y { ver Y { a: y.a + 1, b: y.b, c: y.c + 1 }; }
işlev main() -> tam32 {
    değişken ilk: Y = Y { a: 19, b: 8589934592, c: 21 };
    değişken son: Y = artir(ilk);
    ilk.a = 9;
    eğer son.b != 8589934592 { ver 0; }
    ver son.a + son.c;
}''',
    'genis': '''işlev main() -> tam32 {
    değişken a: Dizi<tam64> = [];
    dizi_ekle(a, 1);
    a[0] = 8589934592;
    değişken s: Dizi<metin> = ["eski"];
    s[0] = "yeni";
    yazdir_metin(s[0]);
    eğer a[0] == 8589934592 { ver 42; }
    ver 0;
}''',
    'metin': '''işlev main() -> tam32 {
    değişken m: metin = metin_birlestir("Türk", "çe");
    yazdir_metin(m);
    yazdir_metin(metin_kes(m, 1, 2));
    yazdir_metin(metin_kes(m, -1, 40));
    yazdir_metin(metin_kes(m, 55, 3));
    eğer metin_esit(m, "Türk") { ver 1; }
    ver metin_uzunluk(m);
}''',
    'tekfloat': 'işlev main() -> tam32 { değişken x: kesirli32 = 0.5; ver 0; }',
    'dizif': '''işlev main() -> tam32 {
    değişken d: Dizi<kesirli32> = [0.5];
    ver dizi_boyut(d);
}''',
    'sonucf': '''işlev deger() -> sonuç<kesirli32, tam32> { ver hata(3); }
işlev main() -> tam32 { değişken x: sonuç<kesirli32, tam32> = deger(); ver 0; }''',
    'secfloat': '''işlev sec() -> seçimlik<kesirli32> { ver hiç; }
işlev main() -> tam32 { değişken x: seçimlik<kesirli32> = sec(); ver 0; }''',
    'floatalan': 'yapı F { x: kesirli32; } işlev main() -> tam32 { değişken f: F = F { x: 0.5 }; ver 0; }',
}
RED = {
    'kirp': 'işlev main() -> tam32 { ver metin_uzunluk(metin_kirp(" abc ")); }',
}


def kaynaklar(w):
    assert len(set(YENI)) == len(YENI) >= 25
    assert set(YENI).isdisjoint(p.stem for p in KORPUS)
    yollar = [Path('test/cg_korpus', ad + '.kem') for ad in YENI]
    for ad, metin in EK.items():
        yol = w / (ad + '.kem')
        yol.write_text(metin, encoding='utf-8')
        yollar.append(yol)
    return yollar


def korpus_kos(w, d):
    kos(w, d, kaynaklar(w), RED)


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    korpus_kos(w, Path(sys.argv[2]))
