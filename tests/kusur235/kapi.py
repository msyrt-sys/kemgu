"""İlk hata, kaynak konumu ve düzeltilmiş programı üç kipte denetle."""
from pathlib import Path
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ornekler import EK, ORNEK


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


def denetle(cg):
    if len(ORNEK) != 20 or ORNEK.keys() & EK.keys():
        raise ValueError("Başlangıç kümesi eksik veya anahtar yinelenmiş")
    for ad, ornek in (ORNEK | EK).items():
        try:
            sinama(cg, *ornek)
        except ValueError as hata:
            raise ValueError(f"{ad} {hata}") from hata
    print(f"KUSUR235 OK · {len(ORNEK)} başlangıç ve {len(EK)} komşu çift · üç kip")


# Aynı geçici ikilide bağımsız ileti parçalarını boz. Her tanığın kendi
# iletisi yüzünden düştüğünü ayrı doğrula. Ret veya derleme hatası sayılmaz.
BOZ = {
    "esles": "'eşleş' bir deyimdir",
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
}


def boz(cg):
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        kaynak = Path("selfhost/codegen.kem")
        s = kaynak.read_bytes().decode("utf-8")
        for iz in BOZ.values():
            if s.count(iz) != 1:
                raise ValueError(f"Bozma yeri tek değil {iz}")
            s = s.replace(iz, "BOZUK")
        (d / "selfhost").mkdir()
        shutil.copyfile("selfhost/konak.kem", d / "selfhost/konak.kem")
        (d / kaynak).write_text(s, encoding="utf-8", newline="")
        ll = d / "bozuk.ll"
        exe = d / ("bozuk.exe" if sys.platform == "win32" else "bozuk")
        with ll.open("wb") as cikti:
            sp.run([cg, "--llvm", "--tahliye", d / kaynak], stdout=cikti, check=True, timeout=30)
        sp.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=25)
        for ad in [*BOZ, "dal_kosul", "dal_cagri"]:
            try:
                sinama(exe, *(ORNEK | EK)[ad])
            except ValueError as hata:
                if not str(hata).startswith("İleti eksik") or "BOZUK" not in str(hata):
                    raise
            else:
                raise ValueError(f"Sessiz bozma {ad}")
        print(f"KUSUR235 · {len(BOZ)} ileti bozuldu, {len(BOZ)+2} ayrı tanık kırmızı")


if __name__ == "__main__":
    denetle(sys.argv[1])
    boz(sys.argv[1])
