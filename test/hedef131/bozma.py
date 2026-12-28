"""Gerçek tariflerin ve üretilen IR'ın özel kopyalarında olumsuz denetimler."""
from dataclasses import replace
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "tools/kapi")
import hedef131 as h


def kirmizi(ad, dene, *beklenen):
    try:
        dene()
    except ValueError as hata:
        for parca in beklenen:
            if parca not in str(hata):
                raise AssertionError(f"{ad} tanısında {parca} yok\n{hata}") from None
        print(ad, "→ kırmızı", next((s for s in str(hata).splitlines() if beklenen[-1] in s), ""))
    else:
        raise AssertionError(f"{ad} sessiz kaldı")


def degistir(ir, eski, yeni):
    if eski not in ir:
        raise AssertionError(f"Bozma uygulanmadı {eski}")
    return ir.replace(eski, yeni, 1)


def dene(d):
    tarif = h.tarifleri_oku(".")
    abi, _ = h.sozlesme()
    arm = h.cekirdek(tarif, h.ARM)
    bios = h.cekirdek(tarif, h.BIOS)
    ad = "kdl_metin_baytlari_r"
    regex = "stdlib/regex.kem"
    bas = arm.kaynak.index("çıplak işlev " + ad + "(")
    son = arm.kaynak.index("çıplak işlev kdl_metin_baytlari(", bas)
    sil = replace(arm, kaynak=arm.kaynak[:bas]+arm.kaynak[son:])
    kirmizi("28.12 tanımı sil", lambda: h.olc(sil, d, abi), ad, h.ARM, regex)
    # Eski biçimde sarmal da yoktu. Normal tip denetimi geçmeli.
    son = arm.kaynak.index("\n", son)
    eski = replace(arm, kaynak=arm.kaynak[:bas]+arm.kaynak[son:])
    ir = eski.ir(d)
    kirmizi("28.12 bağlama", lambda: h.denetle(eski, ir, abi), ad, h.ARM, regex)

    a = arm.ir(d)
    b = bios.ir(d)
    h.denetle(arm, a, abi)
    h.denetle(bios, b, abi)
    for tur, yeni in (("weak", "weak ptr"), ("iç tanım", "internal ptr"), ("dönüş", "i32")):
        bozuk = degistir(a, f"define ptr @{ad}(", f"define {yeni} @{ad}(")
        kirmizi(tur, lambda: h.denetle(arm, bozuk, abi), h.ARM, ad)
    bozuk = degistir(a, f"call ptr @{ad}(ptr ", f"call ptr @{ad}(i64 ")
    kirmizi("çağrı parametresi", lambda: h.denetle(arm, bozuk, abi), "imza", ad, regex)
    bozuk = degistir(a, f"declare ptr @{ad}(ptr, ptr)", f"declare ptr @{ad}(ptr)")
    kirmizi("bildirim", lambda: h.denetle(arm, bozuk, abi), "imza", ad)
    dis = dict(bios.dis)
    del dis["kdl_yazdir_metin"]
    kirmizi("yalnız BIOS nesnesi", lambda: h.denetle(replace(bios, dis=dis), b, abi),
            h.BIOS, "kdl_yazdir_metin")
    t = tarif["_kem_os_x86_derle"]
    tarif["_kem_os_x86_derle"] = replace(t, komut=t.komut.replace("build/bm_x86_yazdir.o", ""))
    yeni = h.cekirdek(tarif, h.BIOS)
    kirmizi("ld tarifi", lambda: h.olc(yeni, d, abi), h.BIOS, "kdl_yazdir_metin")
    ek = d / "yeni.kem"
    ek.write_text("\nişlev yeni_istek() -> tam32 { ver arg_sayi(); }\n", encoding="utf-8")
    tarif["_kem_os_x86_derle"] = replace(t, komut=degistir(t.komut, " > build/kem_os_x86_comb.kem",
                                                         f" {ek} > build/kem_os_x86_comb.kem"))
    yeni = h.cekirdek(tarif, h.BIOS)
    kirmizi("yeni kaynak", lambda: h.olc(yeni, d, abi), "yeni.kem", "kdl_arg_sayi")
    u = next(h.kullanici(tarif, d, False))
    kod = u.ir(d)
    h.denetle(u, kod, abi)
    bozuk = degistir(kod, "define i32 @kdl_dizi_boyut(", "define i32 @yok(")
    kirmizi("ELF'e çekirdek tanımı sızmasın", lambda: h.denetle(u, bozuk, abi), u.hedef, "kem_dosya_parca.kem", "kdl_dizi_boyut")
    print("HEDEF131 BOZMA OK")


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="boz131-") as td:
        dene(Path(td))
