"""KEMGU kullanıcı ELF'inin çıktısını konak derleyicisiyle karşılaştırır."""

import argparse
import os
from pathlib import Path
import re
import subprocess
from time import perf_counter_ns

from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_kahin import boot, Console
from surec_elf import derle, KEMGU_ARAC_RT
from surec_imaj import imajlar

PROGRAM = "/diskler/usb0p2/bin/kemgu.elf"
ORNEK_KOMUTLAR = {
    "--token": "calistir /diskler/usb0p2/bin/kemgu.elf --token /ev/ornek.kem",
    "--parse": "calistir /diskler/usb0p2/bin/kemgu.elf --parse /ev/ornek.kem",
    "--check": "calistir /diskler/usb0p2/bin/kemgu.elf --check /ev/ornek.kem",
}
ORNEK_DIZINI = "calistir /diskler/usb0p2/bin/kemgu.elf --ornekler /ev/ornekler"
ORNEK_TEMEL = "// Programdan başarı kodu döndürür.\nişlev main() -> tam32 {\n    ver 0;\n}\n"
ORNEK_SAYAC = "işlev main() -> tam32 {\n    değişken sayaç: tam32 = 0;\n    iken sayaç < 3 {\n        sayaç = sayaç + 1;\n    }\n    ver sayaç;\n}\n"
KAYNAKLAR = {
    "ornek.kem": "// Birinci örnek\nişlev main() -> tam32 { ver 52; }\n".encode(),
    "turkce.kem": "işlev main() -> tam32 { değişken ölçü: tam32 = 52; ver ölçü; }\n".encode(),
    "bos.kem": b"",
}
DENETIM = {
    "ondalik.kem": "işlev main() -> tam32 { değişken e: kesirli64 = 1.2300e-5; ver 0; }\n".encode(),
    "tip.kem": 'işlev main() -> tam32 { ver "hata"; }\n'.encode(),
    "sentaks.kem": "işlev main() -> tam32 { ver 0 }\n".encode(),
    "hane.kem": "işlev main() -> tam32 { değişken e: kesirli64 = 1.2345678901234567; ver 0; }\n".encode(),
    "uc.kem": (
        "işlev main() -> tam32 { değişken a: kesirli64 = 5.0e-324; "
        "değişken b: kesirli64 = 1.7976931348623157e308; "
        "değişken c: kesirli64 = -0.0; ver 0; }\n"
    ).encode(),
}


KAPALI = b"PANIK: kapatilmis tutamac kullanildi\n"
OLCUM_KAYNAGI = {
    "orta.kem": ("// Kaynak araçları ölçümü\n" + "".join(
        f"işlev deneme_{i}() -> tam32 {{ değişken değer: tam32 = {i}; ver değer; }}\n"
        for i in range(72)
    )).encode(),
}


def konuk(w, derleyici, rt, olc, tekrar):
    hedef = w / "kemgu.elf"
    if olc:
        kod = rt.read_text(encoding="utf-8")
        bayrak = "sabit KEM_ARAC_OLC: mantıksal = yanlış;"
        assert kod.count(bayrak) == 1
        rt = w / "kemgu_olc.kem"
        rt.write_text(kod.replace(bayrak, "sabit KEM_ARAC_OLC: mantıksal = doğru;"), encoding="utf-8")
    derle(derleyici, Path("test/kullanici/kemgu.kem"), hedef, kemgu_arac_rt=rt)
    tutamac = w / "tutamac.elf"   # [D-1205] nesilli dosya tutamacı
    derle(derleyici, Path("test/kullanici/dosya_tutamac.kem"), tutamac, kemgu_arac_rt=rt)
    subprocess.run(["bash", "test/bm_x86_uefi_harness.sh"], check=True, env={
        **os.environ, "UEFI_YALNIZ_DERLE": "1", "UEFI_DERLEYICI": derleyici,
        "UEFI_CALISMA_DIZINI": str(w), "UEFI_KAYNAK": "test/ornekler/kem_os_x86_kabuk.kem",
    })
    kaynaklar = KAYNAKLAR | DENETIM
    if olc:
        kaynaklar.update(OLCUM_KAYNAGI)
    veri = {ad: icerik for ad, icerik in kaynaklar.items() if ad != "ornek.kem"}
    usb, nvme, sata = imajlar(w, {e.name: e.read_bytes() for e in (hedef, tutamac)}, dosyalar=veri,
                              ek_dizinler={"": {"ornek.kem": KAYNAKLAR["ornek.kem"]}})
    for ad, veri in kaynaklar.items():
        (w / ad).write_bytes(veri)
    with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = Console(w, q, p, ser)
        pid = 1
        orta = tuple(OLCUM_KAYNAGI) if olc else ()
        for kip, adlar in (("--token", (*KAYNAKLAR, *orta)),
                            ("--parse", ("ornek.kem", "turkce.kem", "ondalik.kem", "hane.kem", "uc.kem", *orta)),
                            ("--check", ("ornek.kem", "turkce.kem", "tip.kem", "sentaks.kem"))):
            for ad in adlar:
                adet = tekrar if olc and kip != "--check" and ad in ("ornek.kem", "orta.kem") else 1
                for _ in range(adet):
                    bas = perf_counter_ns()
                    # Konuktaki --check düzenleyicinin düz tanı biçimini kullanır.
                    konak_kipi = "--checkdump" if kip == "--check" else kip
                    beklenen = subprocess.check_output(["build/codegen", konak_kipi, "--mimari", "x86_64-none", w / ad])
                    konak_ms = (perf_counter_ns() - bas) / 1_000_000
                    assert beklenen.endswith(b"\n"), (kip, ad, beklenen)
                    if kip == "--token":
                        assert b"DOSYA_SONU\t" in beklenen
                    if ad in ("tip.kem", "sentaks.kem"):
                        assert re.fullmatch(rb"(?:[TP][0-9]+\t[0-9]+\t[0-9]+\n)+", beklenen)
                    cikis = f"[kemgu.elf pid={pid} cikis=0]\n".encode()
                    dizin = "/ev" if ad == "ornek.kem" else "/ev/veri"
                    komut = f"calistir {PROGRAM} {kip} {dizin}/{ad}"
                    if ad == "ornek.kem":
                        komut = ORNEK_KOMUTLAR[kip]
                    if olc:
                        def olcum(cikti):
                            desen = re.escape(beklenen) + rb"KEMGU OLCUM heap-bayt ve tik\n(\d+)\n(\d+)\n" + re.escape(cikis)
                            veri = re.fullmatch(desen, cikti)
                            assert veri, (kip, ad, cikti[:500])
                            heap, tik = map(int, veri.groups())
                            assert 0 < heap <= 8388608
                            print(f"DALGA52 OLCUM {derleyici} {kip} {ad} {heap} B {tik} tik {konak_ms:.3f} ms", flush=True)
                        c.run(komut, olcum)
                    else:
                        c.run(komut, beklenen + cikis)
                    pid += 1
        for arg, tani, kod in (
            ("--token /ev/yok.kem", b"kemgu: kaynak okunamadi (sinir 1 MiB)\n", 1),
            ("--yok /ev/ornek.kem",
             b"Kullanim: kemgu [--token|--parse|--check|--llvm] <kaynak.kem> veya kemgu --ornekler <dizin> veya kemgu derle [--ayikla] <kaynak.kem>\n", 2),
        ):
            c.run(f"calistir {PROGRAM} {arg}", tani + f"[kemgu.elf pid={pid} cikis={kod}]\n".encode())
            pid += 1
        c.run(ORNEK_DIZINI, f"KEMGU ORNEKLER HAZIR\n[kemgu.elf pid={pid} cikis=0]\n".encode())
        c.run("cat /ev/ornekler/temel.kem", ORNEK_TEMEL.encode())
        c.run("cat /ev/ornekler/sayac.kem", ORNEK_SAYAC.encode())
        c.run("sil /ev/ornekler/temel.kem")
        c.run("yaz /ev/ornekler/temel.kem kullanici-surumu")
        c.run(ORNEK_DIZINI, f"KEMGU ORNEKLER HAZIR\n[kemgu.elf pid={pid + 1} cikis=0]\n".encode())
        c.run("cat /ev/ornekler/temel.kem", b"kullanici-surumu\n")
        c.run(f"calistir {PROGRAM} --ornekler /ev/yok/dizin",
              f"kemgu: ornek dizini olusturulamadi\n[kemgu.elf pid={pid + 2} cikis=1]\n".encode())
        for ornek, cikti, kod in ((0, KAPALI, 134), (1, KAPALI, 134), (2, b"", 0)):
            pid += 1
            c.run(f"calistir /diskler/usb0p2/bin/tutamac.elf {ornek} /ev/ornek.kem",
                  cikti + f"[tutamac.elf pid={pid + 2} cikis={kod}]\n".encode())
        c.shutdown()
    fat = Fat(usb[1].read())
    kok = next(ad for ad in fat.directory(fat.root) if ad.casefold() == "ornekler")
    adlar = {ad.casefold(): ad for ad in fat.get(kok)}
    assert fat.get(f"{kok}/{adlar['sayac.kem']}") == ORNEK_SAYAC.encode()
    assert fat.get(f"{kok}/{adlar['temel.kem']}") == b"kullanici-surumu"
    assert fat.get("ornek.kem") == KAYNAKLAR["ornek.kem"]
    print(f"DALGA52 KEMGU OK {derleyici}, token + AST + tanı + sınır + örnekler", flush=True)


if __name__ == "__main__":
    ayr = argparse.ArgumentParser(description=__doc__)
    ayr.add_argument("derleyici", choices=("build/codegen", "build/codegen.exe"))
    ayr.add_argument("--runtime", type=Path, default=KEMGU_ARAC_RT)
    ayr.add_argument("--olc", action="store_true")
    ayr.add_argument("--tekrar", type=int, default=1)
    args = ayr.parse_args()
    if args.tekrar < 1 or (args.tekrar != 1 and not args.olc):
        ayr.error("--tekrar pozitif olmalı ve --olc ile kullanılmalı")
    with calisma_dizini(prefix="d52k-") as tmp:
        konuk(Path(tmp), args.derleyici, args.runtime, args.olc, args.tekrar)
