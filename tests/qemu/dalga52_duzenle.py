"""Düzenleyicide F7 tanısını ve tıklama konumunu QMP pikselleriyle sınar."""

import gorunum139
import argparse
from pathlib import Path
import re
import subprocess

from calisma_dizini import calisma_dizini
from dalga41_yedek_qemu import fat_oku
from dalga12_kahin import boot, screendump
from dalga41_kur_qemu import acilis_konsolu, veri_yukle, imaj
from dalga42_masaustu_kahin import dugme_bekle, uygulama_hucre
from dalga43_masaustu import KOMUT, baslat, kapat, tikla
from dalga33_pencere_kahin import git
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import kurulu_imaj
from bekle import bekle
from psf_kahin import font_yukle, glif_ciz

ACILIS = dict(klavye="ps2", ag_aygitlari=("-nic", "none"))
HATALI = 'işlev main() -> tam32 {\n    ver "hata";\n}\n'
SAGLAM = "işlev main() -> tam32 {\n    ver 52;\n}\n"
IR_SAGLAM = ('işlev kare(x: tam32) -> tam32 { ver x * x; }\n'
             'işlev artır(x: tam32) -> tam32 { ver x + 1; }\n'
             'işlev main() -> tam32 { ver artır(kare(7)); }\n')
SABLON = "işlev main() -> tam32 {\n    ver 0;\n}\n"


def olcum_denetle(c, y):
    x0, _ = gorunum139.hucre(3)
    # Yeni kullanıcı adres aralığı 14 MiB, ek olarak on sayfa tablo.
    on = f"Çıkış 42  {14 * 1024 + 10 * 4} KiB  "
    _, dump = uygulama_hucre(c, x0, y, on, arka=gorunum139.ALT)
    # Tık değişebildiği için her rakamı ayrı üretilen glifle karşılaştır.
    font = font_yukle()
    glif = {}
    for harf in '0123456789 ':
        renk = [gorunum139.ALT] * 128
        glif_ciz(renk, 8, 16, font, 0, 0, ord(harf), gorunum139.ON, gorunum139.ALT)
        glif[b''.join(v.to_bytes(3, 'big') for v in renk)] = harf
    gen, _, veri = screendump(c.q.f, dump, c.q.response)
    sayi = ''
    for i in range(5):
        x = x0 + (len(on) + i) * 8
        hucre = b''.join(veri[(sat * gen + x) * 3:(sat * gen + x + 8) * 3] for sat in range(y, y + 16))
        if glif[hucre] == ' ':
            break
        sayi += glif[hucre]
    assert sayi and int(sayi) % 10 == 0 and 0 <= int(sayi) <= 3100, sayi
    uygulama_hucre(c, x0, y, on + sayi + ' ms', arka=gorunum139.ALT)


def kos(w, derleyici, kaynak, ekran, sablon_ekran, ir=False, ir_ekran=None, f5=False, f5_ekran=None, ornekler=False):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masaustu, kemgu = w / "masaustu.elf", w / "kemgu.elf"
    derle(derleyici, kaynak, masaustu)
    derle(derleyici, Path("test/kullanici/kemgu.kem"), kemgu)
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    hatali_metin = HATALI.replace('    ver', '    /* ü */ ver') if f5 else HATALI
    belge = {"hata.kem": hatali_metin.encode(), "iyi.kem": (IR_SAGLAM if ir else SAGLAM).encode()}
    araclar = {"masaustu.elf": masaustu.read_bytes(), "kemgu.elf": kemgu.read_bytes()}
    if f5:
        derle(derleyici, Path("test/kullanici/parcalar/ir_elf.kem"), w / "ir.elf")
        araclar["ir.elf"] = (w / "ir.elf").read_bytes()
        belge["iyi.kem"] = ('işlev kare(x: tam32) -> tam32 { ver x * x; }\n'
                             'işlev main() -> tam32 {\n    yazdir_metin("Sonuç");\n'
                             '    yazdir_tam(kare(7));\n    ver 42;\n}\n').encode()
        belge["ret.kem"] = 'işlev main() -> tam32 { ver arg_sayi(); }'.encode()
    if ornekler:
        belge = {}
    veri_yukle(w, veri, {
        "ayarlar": {"sistem.cfg": b"ekran=1280x800\n", "menu": b"dosyalar\nterminal\nkapat\n"},
        "metin": belge,
        "": araclar,
    })
    hatali = w / "hata.kem"
    hatali.write_bytes(hatali_metin.encode())
    kod, satir, sutun = subprocess.check_output(
        ["build/codegen", "--checkdump", "--mimari", "x86_64-none", hatali],
        text=True, encoding="utf-8",
    ).strip().split("\t")
    assert kod.startswith("T") and int(satir) == 2

    with boot(w, nvme, nvme, sata, acilis="nvme", xhci=False, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        if ornekler:
            for _ in range(2):
                def dogrula(ham):
                    assert re.fullmatch(rb'KEMGU ORNEKLER HAZIR\n\[kemgu.elf pid=\d+ cikis=0\]\n', ham), ham
                c.run("calistir /ev/kemgu.elf --ornekler /ev/metin", dogrula)
        konum = baslat(c)
        c.vurus("f1", "alt")
        c.vurus("ret")
        fx, fy = gorunum139.dosya()
        sx, sy = gorunum139.simge(satir=2)
        dx, dy = gorunum139.durum(3)
        bx, by = gorunum139.belge()
        y, _ = uygulama_hucre(c, fx, fy, "METIN/", on=gorunum139.DIZIN, satirlar=7)
        tikla(c, fx+16, y + 6)
        c.vurus("ret")

        def dosya_sec(ad):
            y, _ = uygulama_hucre(c, fx, fy, ad, satirlar=(dy-by)//16-1)
            tikla(c, fx+16, y + 6)
            c.vurus("ret")

        if ornekler:
            programlar = {"ebob": 6, "faktor": 120, "fib": 55, "kare": 81, "toplam": 55,
                          "ulke": ["Peru", "Türkiye"][-1], "yazi": "KEM" + "GU", "zaman": f"{30+15} dk",
                          "kesir": (3.0 + 4.5) / 2, "lambda": 35+7}
            for ad, sonuc in programlar.items():
                # On örnek de yeni dosya penceresinin görünür satırlarında.
                dosya_sec(ad + ".kem")
                c.vurus("f5")
                y, dump = uygulama_hucre(c, dx, dy-16, str(sonuc) + " ", arka=0x28374d, numara_ayraci=True)
                uygulama_hucre(c, dx, y + 16, "Çıkış 0", arka=gorunum139.ALT)
                if f5_ekran and ad in ("fib", "ulke", "yazi", "zaman", "kesir", "lambda"):
                    from PIL import Image
                    with Image.open(dump) as resim:
                        resim.save(f5_ekran if ad == "fib" else f5_ekran.with_name("11_" + ad + ".png"))
                c.vurus("f4", "alt")
            c.vurus("esc", "ctrl", "shift")
            kapat(c, konum, esc=False)
            c.shutdown()
            for ad, sonuc in programlar.items():
                veri_kem = fat_oku(veri, ("metin", ad + ".kem"))
                assert veri_kem.startswith(b"// ") and f"F5 ile {sonuc} yazar.".encode() in veri_kem
                if ad == 'kesir':
                    assert b'kesirli_metin(ort)' in veri_kem
                if ad == 'lambda':
                    assert b'|x: tam32| x + pay' in veri_kem
            print("DALGA55 ÖRNEK OK", derleyici, len(programlar))
            return
        dosya_sec("hata.kem")
        c.vurus("f5" if f5 else "f7")
        y, dump = uygulama_hucre(c, dx, dy-16, f"{kod}  {satir}:{sutun}",
                                  arka=0x28374d, numara_ayraci=True)
        uygulama_hucre(c, dx, y + 16, "Denetim tanıları", arka=gorunum139.ALT)
        # F5 ilk tanıya kendiliğinden, F7 tıklayınca gitmeli.
        if not f5:
            tikla(c, dx+6, y + 6)
        sat = hatali_metin.splitlines()[int(satir) - 1]
        once = sat.encode()[:int(sutun)-1].decode()
        assert sat[len(once):].startswith('ver ') and (not f5 or 'ü' in once)
        x = bx + 8 * len(once)
        satir_y = (by + 16 * (int(satir) - 1))
        def imlec():
            gen, _, px = screendump(c.q.f, dump, c.q.response)
            ilk = ((satir_y + 15) * gen + x + 7) * 3
            return px[ilk:ilk+3]
        bekle("F5 ilk tanı" if f5 else "Tanıya tıklayınca imleç", imlec, lambda durum: durum == gorunum139.ODAK.to_bytes(3, "big"), surec=p)
        if ekran:
            from PIL import Image

            with Image.open(dump) as resim:
                resim.save(ekran)
        c.vurus("f4", "alt")
        dosya_sec("iyi.kem")
        c.vurus("f7")
        uygulama_hucre(c, dx, dy, "Denetim tamam", arka=gorunum139.ALT)
        if f5:
            c.vurus("f5")
            y, dump = uygulama_hucre(c, dx, dy-32, "Sonuç", arka=0x28374d, numara_ayraci=True)
            uygulama_hucre(c, dx, y + 16, "49", arka=0x28374d, numara_ayraci=True)
            olcum_denetle(c, y + 32)
            if f5_ekran:
                from PIL import Image
                with Image.open(dump) as resim:
                    resim.save(f5_ekran)
            c.vurus("f5", "shift")
            uygulama_hucre(c, dx, dy, "Masaüstüne eklendi", arka=gorunum139.ALT)
            uygulama_hucre(c, sx, sy+32, "F5 ELF", arka=gorunum139.duvar_rengi(sy+32))
            c.vurus("f5", "shift")
            uygulama_hucre(c, dx, dy, "f5uyg.elf zaten var", arka=gorunum139.ALT)
            git(c, sx+28, sy+12)
            for _ in range(2):
                dugme_bekle(c, True)
                dugme_bekle(c, False)
            git(c, 1180, 640)
            uygulama_hucre(c, *gorunum139.baslik(4), "Terminal 4", arka=gorunum139.ODAK)
            uygulama_hucre(c, *gorunum139.hucre(4), "Sonuç")
            _, simge = uygulama_hucre(c, *gorunum139.hucre(4, satir=1), "49")
            if f5_ekran:
                from PIL import Image
                with Image.open(simge) as resim:
                    resim.save(f5_ekran.with_suffix('.simge.png'))
            c.vurus("f4", "alt")
            c.vurus("x")
            c.vurus("f5")
            uygulama_hucre(c, dx, dy, "Denetim için önce kaydedin", arka=gorunum139.ALT)
            c.vurus("f4", "alt")
            c.vurus("e")
            dosya_sec("ret.kem")
            c.vurus("f5")
            uygulama_hucre(c, dx, dy-16, "  %2 = call i32 @kdl_arg_sayi()", arka=0x28374d, numara_ayraci=True)
        if ir:
            iyi = w / "iyi.kem"
            iyi.write_bytes(belge["iyi.kem"])
            llvm = subprocess.check_output(
                ["build/codegen", "--llvm", "--mimari", "x86_64-none", iyi],
                text=True, encoding="utf-8",
            )
            baslik, = (s for s in llvm.splitlines() if s.startswith("target triple = "))
            adlar = [tirnakli or yalin for tirnakli, yalin in
                     re.findall(r'^define [^@\n]*@(?:"([^"]+)"|([^\n(]+))\(', llvm, re.M)]
            assert {'kare', 'artır', 'main'} <= set(adlar) and '@"artır"(' in llvm, adlar
            c.vurus("f7", "shift")
            ix, iy = gorunum139.yalin(4)
            y, _ = uygulama_hucre(c, ix, iy, f'IR satır sayısı: {len(llvm.splitlines())}')
            uygulama_hucre(c, ix, y + 16, 'İşlevler:')
            for i, ad in enumerate(adlar, 2):
                uygulama_hucre(c, ix, y + i * 16, ad)
            _, dump = uygulama_hucre(c, ix, y + (len(adlar) + 3) * 16, baslik, satirlar=4)
            if ir_ekran:
                from PIL import Image
                with Image.open(dump) as resim:
                    resim.save(ir_ekran)
            c.vurus('x')
            c.vurus('s', 'ctrl')
            uygulama_hucre(c, ix, iy, f'IR satır sayısı: {len(llvm.splitlines())}')
            c.vurus("f4", "alt")
        c.vurus("n", "ctrl", "shift")
        _, dump = uygulama_hucre(c, dx, dy, "Yeni KEMGU dosyası", arka=gorunum139.ALT)
        if sablon_ekran:
            from PIL import Image

            with Image.open(dump) as resim:
                resim.save(sablon_ekran)
        if ir:
            c.vurus("f7", "shift")
            uygulama_hucre(c, dx, dy, "LLVM IR için .kem gerekli", arka=gorunum139.ALT)
        c.vurus("n", "ctrl", "shift")
        uygulama_hucre(c, dx, dy, "Önce belgeyi kaydedin", arka=gorunum139.ALT)
        c.vurus("s", "ctrl")
        c.input("/ev/metin/yeni.kem")
        uygulama_hucre(c, dx, dy, "Kaydedildi", arka=gorunum139.ALT)
        c.vurus("esc", "ctrl", "shift")
        kapat(c, konum, esc=False)
        c.shutdown()
    assert fat_oku(veri, ("metin", "yeni.kem")) == SABLON.encode()
    assert fat_oku(veri, ("metin", "iyi.kem")) == belge["iyi.kem"]
    if f5:
        assert fat_oku(veri, ("f5uyg.elf",)).startswith(b'\x7fELF')
        # Bellekte kalmış simgeyi gerçek disk kaydından ayır.
        with boot(w, nvme, nvme, sata, acilis="nvme", xhci=False, **ACILIS) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            konum = len(c.output())
            c.input(KOMUT)
            uygulama_hucre(c, sx, sy+32, "F5 ELF", arka=gorunum139.duvar_rengi(sy+32))
            c.vurus("esc", "ctrl", "shift")
            kapat(c, konum, esc=False)
            c.shutdown()
        print(f"DALGA55 F5 OK {derleyici}, tanı, çıktı, süre, bellek, kalıcı simge ve ret", flush=True)
        return
    print(f"DALGA52 F7 OK {derleyici}, tip tanısı + imleç + temiz dosya + şablon", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("--kaynak", type=Path, default=Path("test/kullanici/masaustu.kem"))
    p.add_argument("--ekran", type=Path)
    p.add_argument("--sablon-ekran", type=Path)
    p.add_argument("--ir", action="store_true")
    p.add_argument("--ir-ekran", type=Path)
    p.add_argument("--f5", action="store_true")
    p.add_argument("--f5-ekran", type=Path)
    p.add_argument("--ornekler", action="store_true")
    args = p.parse_args()
    with calisma_dizini(prefix="d52d-") as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.ekran, args.sablon_ekran, args.ir, args.ir_ekran, args.f5 or args.ornekler, args.f5_ekran, args.ornekler)
