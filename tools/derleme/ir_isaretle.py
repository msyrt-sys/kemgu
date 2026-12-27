#!/usr/bin/env python3
"""LLVM IR'daki bütün `define`lara denetleyici niteliği ekler (yerinde): ir_isaretle.py address|thread dosya.ll...

Dizi erişimi satır içidir (G211): nitelik olmadan clang'ın `-fsanitize` bayrağı IR girdisindeki yükleri DENETLEMEZ,
serbest bırakılmış diziyi okuyan program temiz görünür. Bir tanım bile işaretsiz kalırsa hata verir.
"""
import re
import sys


def isaretle(ir, nitelik="address"):
    ek = "sanitize_" + nitelik
    yeni, n = re.subn(r"(?m)^(define [^\r\n]+?) *\{(\r?)$", rf"\1 {ek} {{\2", ir)   # Windows'ta satır sonu \r\n olabilir
    if not n or n != len(re.findall(r"(?m)^define ", ir)):
        raise ValueError(f"işaretlenen tanım sayısı: {n}")
    return yeni


if __name__ == "__main__":
    for ad in sys.argv[2:]:
        with open(ad, encoding="utf-8", newline="") as f:
            ir = f.read()
        with open(ad, "w", encoding="utf-8", newline="") as f:
            f.write(isaretle(ir, sys.argv[1]))
