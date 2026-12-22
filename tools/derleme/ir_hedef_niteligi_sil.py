#!/usr/bin/env python3
"""[H0] LLVM IR'dan işlev düzeyi hedef niteliklerini ("target-cpu", "target-features", "tune-cpu") siler.

Neden: KEMGU derleyicisinin ürettiği IR işlevleri hedef niteliği taşımaz; clang'ın C'den ürettiği
çalışma zamanı işlevleri taşır. LLVM içe gömücüsü, çağrılanın özellik kümesi çağıranınkinin alt
kümesi değilse içe gömmez → LTO'ya rağmen her dizi erişimi/dizgi karşılaştırması bir kdl_* çağrısı
kalıyordu (ölçüldü: 2095 `bl kdl_dizi_al_ptr`). Nitelikler silinince iki taraf da hedef makinenin
varsayılanını kullanır ve küçük çalışma zamanı işlevleri içe gömülür (kabuk --llvm 1,57 → 1,02 sn,
çıktı bayt bayt aynı). Anlam değişmez: yalnız kod üretimi varsayılan hedef özelliklerine döner.

[D-1009] Bölge açma/kapama ayrıca `alwaysinline` işaretlenir: gömülünce LLVM, yaprak işlevlerin hiç kullanmadığı
bölge başlığının malloc/free çiftini tümüyle siler (self derleyicide bölge başına ~160 talimat, 12 milyon bölge).
Gömme eşiğe bırakılınca çalışma zamanındaki küçük bir değişiklik bunu sessizce kaybettiriyordu (ölçüldü: talimat +%45).

kullanım: ir_hedef_niteligi_sil.py <giriş.ll> <çıkış.ll>
"""
import re
import sys


GOMULU = ('kdl_bolge_olustur', 'kdl_bolge_serbest')


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    metin = open(sys.argv[1], encoding='utf-8', errors='surrogateescape').read()
    yeni, n = re.subn(r' "(?:target-cpu|target-features|tune-cpu)"="[^"]*"', '', metin)
    if n == 0:
        print('ir_hedef_niteligi_sil: hiç nitelik bulunamadı (beklenmedik IR biçimi)', file=sys.stderr)
        return 1
    for ad in GOMULU:
        yeni, k = re.subn(rf'^(define [^\n]*@{ad}\([^\n]*?)( #\d+)? \{{$', r'\1 alwaysinline\2 {', yeni, flags=re.M)
        if k != 1:
            print(f'ir_hedef_niteligi_sil: {ad} tanımı {k} kez bulundu (1 beklenir)', file=sys.stderr)
            return 1
    open(sys.argv[2], 'w', encoding='utf-8', errors='surrogateescape', newline='').write(yeni)
    return 0


if __name__ == '__main__':
    sys.exit(main())
