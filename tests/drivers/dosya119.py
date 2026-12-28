"""Dalga 117 ile dört standart kitaplık işlevini iki ayrı QEMU konuğunda sına."""

import argparse
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from ag104 import (CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle,
                   imajlar, kabuk_ac, seri_komut)
from surec_elf import derle
from surec_imaj import kurulu_esp
from yas115 import bellek_bekle


def kaynak(arm):
    # 117'de kdl_dosya_var_mi genel ELF'e girmiyor. Var olan gövdeyi al.
    arac = Path("runtime/mimari/x86_64/kullanici/kem_kullanici_arac.kem").read_text(encoding="utf-8")
    var_mi, = re.findall(r"^[^\n]*işlev kdl_dosya_var_mi\(.*?^}", arac, re.M | re.S)
    kod = Path("stdlib/dosya.kem").read_text(encoding="utf-8")
    # Parça yazma 117'de eşzamanlı. bosalt_kapat içindeki boş metin
    # yazma yerine geçerli tutamaçla sıfır bayt gönder.
    bosalt = 'değişken r: tam32 = dosya_yaz(h, "");'
    assert kod.count(bosalt) == 1
    kod = kod.replace(bosalt, "değişken r: tam32 = dosya_parca_yaz(h, [0 olarak dtam8], 0, 0);")
    # Dizini listeleme ve metin geçerliliği bu ELF'te yok. Bu deneye
    # yalnız mevcut deneme dosyaları girer. Dizin yolu başarısız olsun.
    liste, = re.findall(r"^genel işlev dizin_listele\(.*?^}", kod, re.M | re.S)
    kod = kod.replace(liste, liste.split("{")[0] + '{ ver hata("dizin okunamadi"); }')
    test = Path("test/stdlib/dalga119/konuk.kem.in").read_text(encoding="utf-8")
    test = test.replace("/ram/", "/ev/" if arm else "/diskler/usb0p2/")
    return "\n".join((var_mi, kod, test))


def kos(w, arm):
    k = w/"d119.kem"
    k.write_text(kaynak(arm), encoding="utf-8")
    elf = w/"d119.elf"
    derle("build/codegen", k, elf, arm=arm)
    dosya = {elf.name: elf.read_bytes()}
    if arm:
        with kabuk_ac(w/"vm", Path("build/kem_os.img").resolve(), dosyalar={"bin": dosya}) as (s, _, _):
            b = s.komut("baslat d119", sure=60)
            kod = s.komut("sonuc")
            assert kod == b"42\n", (kod, b)
    else:
        cekirdek_derle(w, "build/codegen", CEKIRDEK)
        usb, nvme, sata = imajlar(w, dosya)
        kurulu_esp(usb[0])
        with boot(w, usb[0], nvme, sata, klavye="ps2", seri_stdio=True,
                  ag_aygitlari=("-nic", "none"), smp=1) as (q, p, ser):
            SurecConsole(w, q, p, ser)
            with ser.open("rb") as f:
                f.seek(0, 2)
                s = SeriAkis(p, f)
                b = seri_komut(s, "bagla --yazilabilir usb0p2")
                assert b"HATA" not in b, b
                b = seri_komut(s, "baslat d119")
                assert b" cikis=42]" in b, b
    print("arm64" if arm else "x86_64", "dosya119 dört işlev OK, çıkış 42")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mimari", choices=("arm", "x86"))
    a = p.parse_args()
    for ad in ("arm", "x86"):
        if not a.mimari or ad == a.mimari:
            bellek_bekle()
            with TemporaryDirectory(dir="build", prefix="d119-") as td:
                kos(Path(td).resolve(), ad == "arm")
