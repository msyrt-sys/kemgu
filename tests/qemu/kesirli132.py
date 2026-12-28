"""Gerçek çekirdek tarifine KEMGU dönüşüm ve yazmaç nöbeti ekle."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import gorev_bellek_kahin as gb


def konuk(w, ad, metin):
    yol = w / "deney.kem"
    ortak = Path("tests/qemu/gorev_bellek_konuk.kem").read_text(encoding="utf-8")
    yol.write_text(ortak.split("// --- HEAP ---")[0] + metin, encoding="utf-8", newline="")
    return gb.derle(w, ad, konuk=yol.resolve())


def sse():
    with TemporaryDirectory(dir="build", prefix="sse132-") as dizin:
        w = Path(dizin).resolve()
        kod = Path("test/kesirli132/sse.kem").read_text(encoding="utf-8")
        elf = konuk(w, "x86", kod)
        cikti, tani, sure = gb.calistir(w, "x86", elf, shift=1, sure=30)
        print(cikti, tani, round(sure, 2))
        m = re.fullmatch(r"SSE ana=0 gorev=0 tik=(\d+)\nGB SON\n", cikti)
        if tani or not m or int(m[1]) < 6:
            raise ValueError("SSE görev geçişi veya kesme ölçümü başarısız")


if __name__ == "__main__":
    sse()
