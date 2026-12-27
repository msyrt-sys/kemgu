"""Dalga 57 konuk zinciri ve clang karşılaştırması."""
from pathlib import Path
import sys

from dalga55_korpus import kos

YENI = ['cg_yetki', 'cg_bitop_kaydirma', 'cg6_tam16', 'cg_metin_esitlik',
        'cg_kanal_temel', 'cg_kanal_tam64', 'cg_kanal_param',
        'cg_kapanis_temel', 'cg_islev_deger_ic_ice', 'cg_kapanis_env_bolge',
        'cg_kapanis_yakalanan_dizi', 'cg_kapanis_yapi_alani', 'cg_kapanis_dizi', 'cg_kapanis_metin',
        'cg_kesirli_double', 'cg_kesirli32_negatif_literal', 'cg_kesirli_dizi',
        'cg_kesirli_metin', 'cg_kesirli_ustel', 'cg_kesirli_tam_doyar']
EK = {
    'yalin': '''çıplak işlev fark(a: tam64, b: tam64) -> tam64 { ver a-b; }
işlev main() -> tam32 {
    değişken f: işlev(tam64, tam64) -> tam64 = fark;
    ver f(45, 3) olarak tam32;
}''',
    'kesir': '''işlev main() -> tam32 {
    değişken i: tam32 = 7;
    değişken a: kesirli64 = i olarak kesirli64;
    değişken b: kesirli32 = 7.0;
    yazdir_metin(kesirli_metin(a / 3.0));
    ver (b * 6.0) olarak tam32;
}''',
    'kesir_nan': '''işlev main() -> tam32 {
    değişken s: kesirli64 = 0.0;
    değişken n: kesirli64 = s / s;
    değişken d: kesirli32 = 0.0;
    değişken m: kesirli32 = d / d;
    değişken b: tam32 = 0;
    eğer n != n { b = b + 1; }
    eğer n == n { b = b + 64; }
    eğer m != m { b = b + 2; }
    eğer n != 1.0 { b = b + 4; }
    eğer n < 1.0 { b = b + 64; }
    eğer s != 0.0 { b = b + 64; }
    eğer s != 1.0 { b = b + 8; }
    ver b + 27;
}''',
    'yazmac': '''işlev main() -> tam32 {
    değişken a: tam32 = 42;
    değişken b: tam64 = 4294967338;
    a = ((a + 127 - 128 + 1) ^ 3 | 2) & 63;
    b = b + 4095 - 4095 + 4096 - 4096;
    eğer b != 4294967338 { ver 0; }
    ver a ^ 1;
}''',
    'dilim': '''işlev main() -> tam32 {
    değişken x: kesirli64 = 0.0;
    değişken i: tam32 = 0;
    iken i < 500000 { x = x + 0.25; i = i + 1; }
    yazdir_metin(kesirli_metin(x));
    ver (x / 3125.0) olarak tam32;
}''',
}


def kaynaklar(w):
    yollar = [Path('test/cg_korpus', ad + '.kem') for ad in YENI]
    for ad, kaynak in EK.items():
        p = w / (ad + '.kem')
        p.write_text(kaynak, encoding='utf-8')
        yollar.append(p)
    return yollar


def korpus_kos(w, d):
    kos(w, d, kaynaklar(w), {})


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    korpus_kos(w, Path(sys.argv[2]))
