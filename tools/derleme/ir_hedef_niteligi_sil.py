#!/usr/bin/env python3
"""[H0] LLVM IR'dan işlev düzeyi hedef niteliklerini ("target-cpu", "target-features", "tune-cpu") siler.

Neden: KEMGU derleyicisinin ürettiği IR işlevleri hedef niteliği taşımaz; clang'ın C'den ürettiği
çalışma zamanı işlevleri taşır. LLVM içe gömücüsü, çağrılanın özellik kümesi çağıranınkinin alt
kümesi değilse içe gömmez → LTO'ya rağmen her dizi erişimi/dizgi karşılaştırması bir kdl_* çağrısı
kalıyordu (ölçüldü: 2095 `bl kdl_dizi_al_ptr`). Nitelikler silinince iki taraf da hedef makinenin
varsayılanını kullanır ve küçük çalışma zamanı işlevleri içe gömülür (kabuk --llvm 1,57 → 1,02 sn,
çıktı bayt bayt aynı). Anlam değişmez: yalnız kod üretimi varsayılan hedef özelliklerine döner.

kullanım: ir_hedef_niteligi_sil.py <giriş.ll> <çıkış.ll>
"""
import re
import sys


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    metin = open(sys.argv[1], encoding='utf-8', errors='surrogateescape').read()
    yeni, n = re.subn(r' "(?:target-cpu|target-features|tune-cpu)"="[^"]*"', '', metin)
    if n == 0:
        print('ir_hedef_niteligi_sil: hiç nitelik bulunamadı (beklenmedik IR biçimi)', file=sys.stderr)
        return 1
    open(sys.argv[2], 'w', encoding='utf-8', errors='surrogateescape', newline='').write(yeni)
    return 0


if __name__ == '__main__':
    sys.exit(main())
