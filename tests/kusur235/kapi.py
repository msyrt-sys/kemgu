"""İlk hata, kaynak konumu ve düzeltilmiş programı üç kipte denetle."""
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ornekler import EK, ORNEK, govde


def kos(cg, kip, kaynak, rc):
    p = sp.run([cg, kip, "-"], input=kaynak + "\n", encoding="utf-8", capture_output=True, timeout=5)
    if p.returncode != rc:
        raise ValueError(f"{kip} rc={p.returncode}, beklenen {rc}, {kaynak!r} {p.stderr[:200]}")
    return p.stdout, p.stderr


def ileti(duz, bek, iz):
    kod, sat, sut = bek
    s = duz.splitlines()
    if len(s) < 2 or not s[0].startswith(f"hata[{kod}]: ") or s[1].strip() != f"--> <stdin>:{sat}:{sut}":
        raise ValueError(f"İlk kod veya konum farklı {bek} {s[:2]}")
    if not all(i in s[0] for i in iz):
        raise ValueError(f"İleti eksik {iz} {s[0]}")


def sinama(cg, yanlis, dogru, kod, yer, iz):
    # Her kaynak tek satır ve sonda LF var. Boş işaret dosya sonudur.
    bek = [kod, "1", str(len(yanlis[:yanlis.rindex(yer)].encode("utf-8")) + 1)] if yer else [kod, "2", "1"]
    _, insan = kos(cg, "--check", yanlis, 1)
    ileti(insan, bek, iz)
    dokum, hata = kos(cg, "--checkdump", yanlis, 0)
    ir, red = kos(cg, "--llvm", yanlis, 1)
    if hata or ir or dokum.split()[:3] != bek or red.split()[:3] != bek:
        raise ValueError(f"Kiplerde ilk tanı farklı {bek} {dokum!r} {red!r}")
    ok, uyari = kos(cg, "--check", dogru, 0)
    if uyari or not ok.startswith("OK:") or kos(cg, "--checkdump", dogru, 0) != ("OK\n", ""):
        raise ValueError(f"Düzeltmede tanı {dogru}")
    ir, hata = kos(cg, "--llvm", dogru, 0)
    if hata or not ir.startswith("target triple") or "define " not in ir:
        raise ValueError(f"Düzeltmede IR yok {dogru}")


def tekrar(cg):
    # Tek ham metin başlangıcı tek insan tanısıdır. Döküm her baytı korur.
    for girdi, adet in [("r###;", 1), ("r## #;", 2), ("x##;", 2), ("r###; r##;", 2)]:
        s = govde(girdi)
        _, insan = kos(cg, "--check", s, 1)
        dokum, _ = kos(cg, "--checkdump", s, 0)
        _, red = kos(cg, "--llvm", s, 1)
        bek = [["L013", "1", str(i + 1)] for i, b in enumerate(s.encode()) if b == ord("#")]
        if [l.split() for l in dokum.splitlines()] != bek or [l.split() for l in red.splitlines()] != bek:
            raise ValueError(f"Makine çıktısı kayboldu {s}")
        if insan.count("hata[") != adet or insan.count("Ham metin") != girdi.count("r#"):
            raise ValueError(f"Tekrar sayısı farklı {s} {insan}")


def kurtarma(cg, bozuk):
    # Hatalı desen bloğu erken kapatır. 'ver' aslında işlevin içindedir.
    _, s = kos(cg, "--check", govde("eşleş 1 { K { 5 } => 1; } ver;"), 1)
    if "hata[P214]" not in s or "hata[P001]" not in s or ("Dönüş deyimini işlevin içine" in s) != bozuk:
        raise ValueError(f"Kurtarma tanısı yanlış {s}")
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        giris = d / "ana.kem"

        def yaz(ad, metin):
            (d / ad).write_text(metin + "\n", encoding="utf-8", newline="")

        def dene(rc):
            p = sp.run([cg, "--check", giris], capture_output=True, encoding="utf-8", timeout=5)
            if p.returncode != rc or (rc and not p.stderr.startswith("hata[T002]")):
                raise ValueError(f"İçe aktarma rc={p.returncode} {p.stderr}")
            return p.stderr

        yaz("ana.kem", "kullan bir::{f};")
        yaz("bir.kem", "genel kullan iki::{f};")
        yaz("iki.kem", "genel kullan bir::{f};")
        s = dene(1)
        iz = "BOZUK" if bozuk else "f için içe aktarma döngüsü"
        if s.count(iz) != 2:
            raise ValueError(f"İki ayrı çevrim konumu bekleniyor {s}")
        yaz("iki.kem", "genel işlev f() {}")
        dene(0)

        # 105 bayt sınırında kısa biçim adı korur. Uzun biçim 40 bayta kadar sığar.
        ad = "x" * (105 - len(" modülde bulunamadı. İçe aktardığınız adı denetleyin.".encode()))
        yaz("ana.kem", "kullan bir::{" + ad + "};")
        s = dene(1)
        if (ad in s.splitlines()[0]) == bozuk:
            raise ValueError(f"Uzun üye adı denetimi {s}")
        yaz("bir.kem", "genel işlev " + ad + "() {}")
        dene(0)


def deyim_kapsami(cg):
    # İlk gün sözlüğünden bağımsız deyim iletilerinin tümünü gerçek
    # tanılarla karşılaştır. Yeni bir ileti tanıksız kalmamalı.
    s = Path("selfhost/codegen.kem").read_text(encoding="utf-8")
    govde = s.split("işlev deyim_iletisi(")[1].split("\n}")[0]
    tablo = re.findall(r'ver "([^"]+)";', govde)
    gelen = []
    for ad in ("deger", "fazla", "iki_sozcuk"):
        ornek = (ORNEK | EK)[ad]
        _, hata = kos(cg, "--check", ornek[0], 1)
        gelen.append(hata.splitlines()[0].partition("]: ")[2])
    if sorted(tablo) != sorted(gelen):
        raise ValueError(f"Deyim tanığı eksik {set(tablo) ^ set(gelen)}")


def denetle(cg):
    if len(ORNEK) != 20 or ORNEK.keys() & EK.keys():
        raise ValueError("Başlangıç kümesi eksik veya anahtar yinelenmiş")
    for ad, ornek in (ORNEK | EK).items():
        try:
            sinama(cg, *ornek)
        except ValueError as hata:
            raise ValueError(f"{ad} {hata}") from hata
    deyim_kapsami(cg)
    tekrar(cg)
    kurtarma(cg, False)
    print(f"KUSUR235 OK · {len(ORNEK)} başlangıç ve {len(EK)} komşu çift · üç kip")


# Aynı geçici ikilide bağımsız ileti parçalarını boz. Her tanığın kendi
# iletisi yüzünden düştüğünü ayrı doğrula. Ret veya derleme hatası sayılmaz.
BOZ = {
    "esles": "'eşleş' deyimi değer üretmez",
    "ham": "Ham metin için r ve #",
    "kapanis": "Örneğin '|x: tam32| x'",
    "ver": "'ver' dosya düzeyinde",
    "dongu": "'kır' bir döngü komutu değildir",
    "uye": " modülünde yok. Modülün genel adlarını denetleyin.",
    "deger": "'=' işaretinden sonra değer eksik",
    "degilse": "'else' koşulun ikinci dalını başlatmaz",
    "taban": "onaltılık rakam bekleniyor",
    "ikili": "0b önekinden sonra 0 veya 1",
    "sekizli": "0o önekinden sonra 0 ile 7",
    "us": "Üs eksik.",
    "fazla": "Bloktan sonra tek başına",
    "iki_sozcuk": "'else if' ikinci koşulu",
}


def boz(cg):
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        kaynak = Path("selfhost/codegen.kem")
        s = kaynak.read_bytes().decode("utf-8")
        for iz in BOZ.values():
            if s.count(iz) != 1:
                raise ValueError(f"Bozma yeri tek değil {iz}")
            # Uzun ad geri dönüşünü etkilememek için bayt sayısını koru.
            s = s.replace(iz, "BOZUK" + "x" * (len(iz.encode()) - 5))
        # Tekrar kuralını da kapat. İlk uyarının metni bu ikilide zaten bozuk.
        kosul = 've metin_esit(lex_i(p, t - 1), "#")'
        if s.count(kosul) != 1:
            raise ValueError("Tekrar kuralı bulunamadı")
        s = s.replace(kosul, "ve yanlış")
        for a, b in [
            ("için içe aktarma döngüsü var", "BOZUK"),
            ('sim_mi(p, "VER") ve (dizi_boyut(p.ph_kod) == 0)', 'sim_mi(p, "VER")'),
            ("metin_uzunluk(ileti) > 105", "metin_uzunluk(ileti) > 500"),
        ]:
            if s.count(a) != 1:
                raise ValueError(f"Bozma yeri tek değil {a}")
            s = s.replace(a, b)
        (d / "selfhost").mkdir()
        shutil.copyfile("selfhost/konak.kem", d / "selfhost/konak.kem")
        (d / kaynak).write_text(s, encoding="utf-8", newline="")
        ll = d / "bozuk.ll"
        exe = d / ("bozuk.exe" if sys.platform == "win32" else "bozuk")
        with ll.open("wb") as cikti:
            sp.run([cg, "--llvm", "--tahliye", d / kaynak], stdout=cikti, check=True, timeout=180)
        sp.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=180)
        try:
            deyim_kapsami(exe)
        except ValueError as hata:
            if not str(hata).startswith("Deyim tanığı eksik") or "BOZUK" not in str(hata):
                raise
        else:
            raise ValueError("Deyim kapsamı bozmayı kaçırdı")
        for ad in [*BOZ, "dal_kosul", "dal_cagri", "dal_atama"]:
            try:
                sinama(exe, *(ORNEK | EK)[ad])
            except ValueError as hata:
                if not str(hata).startswith("İleti eksik") or "BOZUK" not in str(hata):
                    raise
            else:
                raise ValueError(f"Sessiz bozma {ad}")
        _, insan = kos(exe, "--check", govde("r###;"), 1)
        if insan.count("hata[L013]") != 3:
            raise ValueError("Tekrar bozması üç ayrı L013 vermedi")
        kurtarma(exe, True)
        print(f"KUSUR235 · {len(BOZ)+4} bozma, {len(BOZ)+7} ayrı tanık kırmızı")


if __name__ == "__main__":
    denetle(sys.argv[1])
    boz(sys.argv[1])
