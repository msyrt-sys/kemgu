"""Küçük QEMU konuklarında LLVM'nin göremediği girişleri koruyarak ölü kodu at."""
from pathlib import Path
import re
import shutil
import subprocess

# Son üç çağrıyı LLVM iyileştirme sırasında kendisi üretebilir.
KOKLER = {"main", "kem_tik", "kem_bump", "kem_bos", "memcpy", "memmove", "memset"}


def kucult(ir, nesneler, ek=()):
    # Başlangıcın zayıf tanımı yerine .kem'deki güçlü tanım bağlanmalı.
    nm = shutil.which("llvm-nm") or "llvm-nm"
    simgeler = subprocess.check_output([nm, *nesneler]).decode("utf-8")
    dis = set(re.findall(r"\b[UWwVv] (\S+)", simgeler)) | KOKLER | set(ek)
    opt = shutil.which("opt") or "opt"
    metin = Path(ir).read_text(encoding="utf-8")
    # Bir önceki turun sildiği gövdenin asm'i de başka bir işlevi canlı tutabilir.
    once = None
    while True:
        tanim = set(re.findall(r"^(?:define [^@\n]*)?@([\w.$]+)(?:\(| = )", metin, re.M))
        asm = " ".join(re.findall(r'\basm\b[^"\n]*"([^"]*)"', metin))
        # LLVM dizgi kaçışlarını ayır. Örn. satır başında \\0Ahedef biçimi.
        asm = re.sub(r"\\[0-9a-fA-F]{2}", " ", asm)
        koru = tanim & (dis | set(re.findall(r"[\w.$]+", asm)))
        if once == koru:
            break
        once = koru
        # Geçici dizin adı source_filename'a ve nesneye girmesin.
        metin = subprocess.check_output(
            [opt, "-S", "-passes=internalize,globaldce",
             "-internalize-public-api-list=" + ",".join(sorted(koru)), "-"],
            input=metin.encode("utf-8")).decode("utf-8")
    # IR'da -fno-builtin tek başına malloc + memset → calloc dönüşümünü önlemez.
    metin, n = re.subn(r'^(define .*\)(?: #\d+)?) \{$', r'\1 "no-builtin-calloc" {', metin, flags=re.M)
    if not n:
        raise ValueError("LLVM özniteliğini taşıyacak tanım yok")
    Path(ir).write_bytes(metin.encode("utf-8"))
