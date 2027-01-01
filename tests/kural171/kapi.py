"""Dil kararlarının örneklerini bu ağacın derleyicisiyle sına."""
from dataclasses import dataclass, replace
from html import unescape
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

DIZIN = Path(__file__).resolve().parent
sys.path.insert(0, str(DIZIN.parent / "kural169"))
from ornekler import KITAP, NOT, gecisler
from ornek_denetle import oku
from dil_uret import anahtarlar
from ornek129 import ana
from gramer150 import BELGE, oku as gramer_oku
from tani150 import Tanima

DER = shutil.which("build/codegen") or "build/codegen"
TANIM = Path("belgeler/dil/KEMGU_Dil_Tanimi_1.0.md")


@dataclass(frozen=True)
class Ornek:
    ad: str
    kaynak: str
    tani: str = ""
    cikti: str = ""
    baslik: str = ""
    iz: bytes | None = None  # Panikten sonra kalması beklenen dosya.


# Sürüm notundaki kod da bozulabilir. Beklentiyi bağımsız tut.
TANILAR = {"4": "T022", "5": "M001", "6": "T024", "7": "T054", "7-alan": "T054", "7-oku": "T054", "7-bag": "T054",
           "9": "L001", "11": "P024", "12": "P353", "13": "P212", "15": "T007"}


def tasimalar():
    # Eski ölçüm raporu bu yola bağlanır. Tablo artık yalnız kaynak taşır.
    tablo = DIZIN / "bekleyen.tsv"
    baslik, *satirlar = tablo.read_text(encoding="utf-8").splitlines()
    kaynaklar = {}
    for satir in satirlar:
        ad, kaynak = satir.split("\t")
        if not kaynak.strip() or ad in kaynaklar:
            raise ValueError(f"{ad} yinelenen veya boş kaynak.")
        kaynaklar[ad] = kaynak.replace("\\n", "\n")
    if baslik != "karar\tprogram" or kaynaklar.keys() != TANILAR.keys() | {"7-indis", "15-yalın"}:
        raise ValueError("Taşıma programları veya sınır örnekleri eksik ya da fazla.")

    gramer = Tanima(gramer_oku(BELGE.read_text(encoding="utf-8")))
    notlar = NOT.read_text(encoding="utf-8")
    bolum = notlar.partition("### Uygulanan denetimler\n")[2].partition("\n##")[0]
    satirlar = re.findall(r"<tr><td><code>(.*?)</code></td><td><code>(.*?)</code></td>"
                          r"<td>(\w+)</td>", bolum)
    ciftler = [(unescape(a), unescape(b), kod) for a, b, kod in satirlar]
    for ad, tani in TANILAR.items():
        kaynak = kaynaklar[ad]
        uygun = [c for c in ciftler if c[0] in kaynak]
        if len(uygun) != 1:
            raise ValueError(f"{ad} için sürüm notunda tek taşıma olmalı.")
        once, sonra, kod = uygun[0]
        ciftler.remove(uygun[0])
        if kod != tani or once == sonra or kaynak.count(once) != 1:
            raise ValueError(f"{ad} taşıma yazımı veya tanısı yanlış.")
        oneri = kaynak.replace(once, sonra)
        if ad in {"11", "12", "13"} and (gramer.tani(kaynak) or not gramer.tani(oneri)):
            raise ValueError(f"{ad} dilbilgisi eski yazımı reddedip öneriyi kabul etmeli.")
        yield Ornek(ad + "-önce", kaynak, tani, baslik=r"\bpaket\b.*alanını tüketmek" if ad == "9" else "")
        yield Ornek(ad + "-sonra", oneri, cikti="2\n" if ad == "4" else "")
    if ciftler:
        raise ValueError(f"Örneksiz geçişler {ciftler}")
    yield Ornek("7-indis", kaynaklar["7-indis"])
    yield Ornek("15-yalın", kaynaklar["15-yalın"], "T007")


def ornekler():
    yield from tasimalar()
    for ad, ilk, atama, ust in (
        ("metin", 'm = "a"', 'm = "b"', ""),
        ("alan", "k = K { a: 1 }", "k.a = 5", "yapı K { a: tam32; }\n"),
        ("dizi", "d = [1]", "d = [5]", ""),
    ):
        yield Ornek("4-" + ad, ana(f"değişken {ilk}; değişken f = || {{ {atama}; }}; f();", ust), "T022")
    yield Ornek("4-öğe", ana("değişken d = [1]; değişken f = || { d[0] = 5; }; "
                             "f(); yazdir_tam(d[0]);"), cikti="5\n")
    yield Ornek("5-ad", ana("eşleş 2 { 1 => {} n => { yazdir_tam(n); } }"), cikti="2\n")
    yield Ornek("5-işaretsiz", ana("değişken n: dtam8 = 0; eşleş n { 0 => {} 255 => {} }"), "M001")
    sabit = "sabit A: tam32 = 1;\n"
    yield Ornek("6-yük", ana("eşleş değer(2) { değer(A) => {} _ => {} }", sabit), "T024")
    yield Ornek("6-örtülü", ana("değişken A = 4; eşleş 2 { A => { yazdir_tam(A); } }", sabit), cikti="2\n")
    yield Ornek("7-önek", ana("değişken k = K { a: 1 }; f(&değişken k, &değişken k.a);",
                "yapı K { a: tam32; }\nişlev f(a: &değişken K, b: &değişken tam32) {}\n"), "T054")
    yield Ornek("11-yapı", ana("", "yapı K<> { a: tam32; }\n"), "P024")
    yield Ornek("12-satır", ana("", "çeşit C { A(tam32)\n B }\n"), "P353")
    for ad in ("değer", "tamam", "hata"):
        yield Ornek("13-" + ad, ana(f"eşleş C::V {{ {ad}::V => {{}} _ => {{}} }}",
                                    "çeşit C { V }\n"), "P212")

    atama, = (o for o in oku(KITAP / "02-akis.md") if "a[0].n = 8;" in o.kaynak)
    if (atama.tur, atama.beklenen, atama.cikti) != ("kos", "0", "2\n1\n4\n3\n6\n5\n8\n8\n"):
        raise ValueError("Atama örneğinde yerel ve kaynak çıktıları değişti.")
    yield Ornek("1-atama", atama.kaynak, cikti=atama.cikti)
    yapi = "yapı K { n: tam32; }\n"
    yield Ornek("1-dizi", ana("değişken d: Dizi<tam32> = [1]; yaz(d); yazdir_tam(d[0]);",
                "işlev yaz(d: Dizi<tam32>) { d[0] = 2; d = [3]; yazdir_tam(d[0]); }\n"),
                cikti="3\n2\n")
    yield Ornek("1-kopya", ana("değişken d: Dizi<K> = [K { n: 3 }]; değişken p = &d[0].n; "
                "d[0].n = 4; yazdir_tam(*p); yazdir_tam(d[0].n);", yapi), cikti="3\n4\n")
    yield Ornek("1-yığın", ana("değişken d = [K { n: 3 }]; d[0].n = 4; yazdir_tam(d[0].n);",
                yapi), cikti="4\n")
    yield Ornek("1-okunur", ana("", yapi + "işlev yaz(d: &Dizi<K>) { d[0].n = 8; }\n"), "T022")
    for ad, islem in (("yaz", "x.n = 3;"), ("oku", "değişken a = x.n + 1;")):
        for tip, tani in (("<T>(x: T)", "T007"), ("(x: K)", "")):
            kaynak = ana("f(K { n: 1 });", yapi + f"işlev f{tip} {{ {islem} }}\n")
            yield Ornek(f"2-{ad}-{tip}", kaynak, tani)
    ust = yapi + "işlev f<T>(x: T) -> T { ver x + x; }\n"
    yield Ornek("2-toplam", ana("yazdir_tam(f(3));", ust), cikti="6\n")
    yield Ornek("2-yapı", ana("f(K { n: 1 });", ust), "T003")
    sira, = (o for o in oku(KITAP / "09-metin.md") if "'a' < 'b'" in o.kaynak)
    if (sira.tur, sira.beklenen) != ("ret", "T003"):
        raise ValueError("Karakter sıralaması örneğinde T003 bekleniyor.")
    yield Ornek("3-sıra", sira.kaynak, sira.beklenen)
    yield Ornek("3-eşitlik", ana("eğer 'a' != 'b' { yazdir_tam(1); }"), cikti="1\n")
    for ad, govde in (("iç", "güvensiz { ver *p; }"), ("dış", "ver *p;")):
        kaynak = ana("değişken n = 7; güvensiz { yazdir_tam(oku((&n) olarak *tam32)); }",
                     f"işlev oku(p: *tam32) -> tam32 {{ {govde} }}\n")
        yield Ornek("8-" + ad, kaynak, "G001" if ad == "dış" else "", "7\n")
    for ad, ek, iz in (("açık", "", b""), ("boşalt", 'dosya_yaz(f, "");', b"abc"),
                       ("tip", "dosya_yaz(f, 0);", None)):
        kaynak = ana(f'''değişken f = dosya_ac("iz", "yazma");
eğer dosya_yaz(f, "abc") != 3 {{ dosya_kapat(f); ver 1; }}
{ek}
değişken z = 0; yazdir_tam(1 / z);
dosya_kapat(f);''')
        yield Ornek("10-" + ad, kaynak, "T001" if iz is None else "", iz=iz)
    yield Ornek("14-ad", ana("değişken geneli = 3;"))
    yield Ornek("14-ayrılmış", ana("değişken genel = 3;"), "P046")

    # Aynı programın eski ve önerilen yazımını 169'un ölçümünden al.
    ciftler = {g.yol.stem: g for g in gecisler()}
    for no, ad, kod in ((16, "temkin", "G006"), (17, "agac", "T050"), (18, "yuk", "T014"),
                        (18, "ic_yuk", "T014"), (18, "belirsiz", "T014"), (19, "izin", "CP004"),
                        (20, "gizli", "CT001"), (20, "sabit", "CT001")):
        eski, yeni = ciftler[ad].metinler()
        yield Ornek(f"{no}-{ad}-eski", eski, kod)
        yield Ornek(f"{no}-{ad}", yeni, cikti=ciftler[ad].cikti + "\n")
    izin = ciftler["izin"]
    for n in (0, 65535, 65536):
        kaynak = izin.metinler()[1].replace(izin.yeni, f"yetki_olustur(3, {n})")
        yield Ornek(f"19-{n}", kaynak, "CP004" if n > 65535 else "", izin.cikti + "\n")


def kontrol(kaynak, dizin):
    yol = dizin / "ana.kem"
    yol.write_text(kaynak, encoding="utf-8", newline="")
    r = subprocess.run([DER, "--check", yol], capture_output=True, encoding="utf-8", timeout=10)
    ileti = r.stdout + r.stderr
    kodlar = re.findall(r"^hata\[(\w+)\]:", ileti, re.M)
    if r.returncode != int(bool(kodlar)):
        raise ValueError(f"Beklenmeyen derleyici çıkışı {r.returncode} {ileti}")
    return r.returncode, ",".join(kodlar), ileti


class BeklentiHatasi(ValueError):
    pass


def sina(o):
    with tempfile.TemporaryDirectory(dir="build") as td:
        d = Path(td).resolve()
        rc, kod, ileti = kontrol(o.kaynak, d)
        if (rc, kod) != (int(bool(o.tani)), o.tani):
            raise BeklentiHatasi(f"{o.ad} beklenen {o.tani or 'kabul'}, gelen {kod or 'kabul'}")
        if rc:
            # Kaynak çizimi de adı içerdiğinden yalnız tanı başlığını oku.
            if o.baslik and not re.search(rf"^hata\[{kod}\]: .*{o.baslik}", ileti, re.M):
                raise BeklentiHatasi(f"{o.ad} başlığı eksik. {ileti}")
            return
        ir, ikili = d / "ana.ll", d / "ana.exe"
        with ir.open("wb") as f:
            subprocess.run([DER, "--llvm", d / "ana.kem"], stdout=f, check=True, timeout=10)
        subprocess.run(["clang", "-x", "ir", ir, "-x", "none", "build/kdl_runtime.o",
                        "-o", ikili], check=True, timeout=10)
        r = subprocess.run([ikili], capture_output=True, cwd=d, timeout=10, encoding="utf-8")
        if o.iz is None:
            uygun = (r.returncode, r.stdout, r.stderr) == (0, o.cikti, "")
        else:
            panik = (127, 0xC0000409) if os.name == "nt" else (-signal.SIGABRT,)
            uygun = (r.returncode in panik and not r.stdout and r.stderr == "PANIK: sifira bolme\n"
                     and (d / "iz").read_bytes() == o.iz)
        if not uygun:
            iz = (d / "iz").read_bytes() if (d / "iz").exists() else None
            raise ValueError(f"{o.ad} beklenen çıktı {o.cikti!r}, dosya {o.iz!r}. "
                             f"Gelen {r.returncode}, {r.stdout!r}, {r.stderr!r}, dosya {iz!r}")


KARARLAR = set(range(1, 21))


def metni_sina():
    metin = TANIM.read_text(encoding="utf-8")
    envanter = Path("docs/drivers/codex171_kararlar.tsv")
    kayitlar = envanter.read_text(encoding="utf-8").splitlines()[1:]
    if len(kayitlar) != len(KARARLAR):
        raise ValueError("Yirmi karar ve örnekleri bire bir eşleşmeli.")
    for no, satir in enumerate(kayitlar, 1):
        sira, durum, capa, ifade, yol = satir.split("\t")
        if int(sira) != no or durum != "güncel":
            raise ValueError(f"{no} kararının sırası veya durumu yanlış.")
        bolum = metin.partition(f'<a id="{capa}"></a>')[2].partition("<a id=")[0]
        if not ifade or ifade not in " ".join(bolum.split()) or not Path(yol).is_file():
            raise ValueError(f"{no} kararının metni veya başvurusu eksik. {capa}")
    print("171 B geçti. 20 kararda metin, durum ve başvuru doğrulandı.")


def guncel():
    sozcukler = anahtarlar()
    if len(sozcukler) != 46 or len(dict(sozcukler)) != 46:
        raise ValueError("Üreticiden 46 farklı anahtar sözcük bekleniyor.")
    for yol in (TANIM, KITAP / "01-baslangic.md"):
        if "46 anahtar sözcük" not in yol.read_text(encoding="utf-8"):
            raise ValueError(f"{yol} anahtar sözcük sayısı yanlış.")
    hedef = Path("belgeler/KEMGU_1.0_Hedefi.md").read_text(encoding="utf-8")
    esikler = re.findall(r"H2\.2 · Anahtar sözcük dizini · = (\d+)", hedef)
    if esikler != [str(len(sozcukler))]:
        raise ValueError("H2.2 eşiği ile derleyicinin sözcük sayısı farklı.")
    liste = list(ornekler())
    for ret in (True, False):
        if {int(o.ad.split("-")[0]) for o in liste if bool(o.tani) == ret} != KARARLAR:
            raise ValueError("Her güncel karara hem ret hem kabul örneği gerekir.")
    for o in liste:
        sina(o)
        # Beklentiyi tersine çevirip aynı kaynağı ayrı bir dizinde yeniden dene.
        try:
            sina(replace(o, tani="" if o.tani else "T001"))
        except BeklentiHatasi:
            continue
        raise ValueError(f"{o.ad} için ters beklenti yakalanmadı.")
    print(f"171 A geçti. {len(liste)} örnek, {sum(bool(o.tani) for o in liste)} ret, "
          f"{len(liste)} ters beklenti kırmızı, {len(sozcukler)} anahtar sözcük.")


if __name__ == "__main__":
    basla = time.monotonic()
    try:
        guncel()
        metni_sina()
    except (OSError, ValueError, subprocess.SubprocessError) as hata:
        sys.exit(str(hata))
    print(f"Kural 171 geçti. {time.monotonic() - basla:.2f} sn.")
