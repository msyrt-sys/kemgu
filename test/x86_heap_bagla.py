"""Birleşik SMP çekirdeğinin malloc/free girişlerini aynı algoritmanın kilitli sürümüne bağla."""

import sys
from pathlib import Path


def bagla(yol, *, arm=False):
    metin = yol.read_text(encoding="utf-8")
    for islem in ("ayir", "iade"):
        kaynak = f"kem_heap_{islem}"
        hedef = f"smp_heap_{islem}"
        imza = ("çıplak işlev malloc(n: tam64) -> *tam8 { ver " + kaynak + "(n); }"
                if islem == "ayir" else "çıplak işlev free(p: *tam8) { " + kaynak + "(p); }")
        if metin.count(imza) != 1 or f"çıplak işlev {hedef}(" not in metin:
            raise ValueError(f"{yol}: {islem} için tek heap girişi ve SMP sarmalı gerekli")
        metin = metin.replace(imza, imza.replace(kaynak, hedef))
    for islem in ("yaz", "oku"):   # [D-1065] dil kanalı
        eski, yeni = f"{{ ver kem_kanal_dene_{islem}(taban, ", f"{{ ver smp_kanal_{islem}(taban, "
        if metin.count(eski) != 1 or f"çıplak işlev smp_kanal_{islem}(" not in metin:
            raise ValueError(f"{yol}: kanal {islem} için tek giriş ve SMP sarmalı gerekli")
        metin = metin.replace(eski, yeni)
    if arm:
        yol.write_text(metin, encoding="utf-8")
        return
    # Ortak görev/kanal paniği de SMP açılışından sonra aynı sahip seçimine girer.
    panik = "çıplak işlev kem_panik(m: metin) {"
    if metin.count(panik) != 1:
        raise ValueError(f"{yol}: ortak panik girişi bulunamadı")
    metin = metin.replace(panik, panik + "\n    eğer kis_panik_lapic!=0 { kdl_panik(m); ver; }")
    yol.write_text(metin, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--arm"]:
        bagla(Path(sys.argv[2]), arm=True)
    else:
        bagla(Path(sys.argv[1]))
