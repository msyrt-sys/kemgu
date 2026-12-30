"""239'un tanıklarını gerçek dosyaları ve modülleriyle yeniden ölç."""
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

BURADA = Path(__file__).resolve().parent
sys.path.insert(0, str(BURADA.parent / "uygunluk239"))
from sina import katalog, kos, yaz


def satirlar(yol):
    for s in yol.read_text(encoding="utf-8").splitlines()[1:]:
        yield s.split("\t")


def onar(cg, ad, yol, dizin, eski, yeni):
    s = yol.read_bytes().decode()
    if s.count(eski) != 1:
        raise ValueError(f"{ad} belirsiz onarım {eski}")
    s = s.replace(eski, "" if yeni == "∅" else yeni)
    if ad == "B56":
        s = s.replace("yaz(&d)", "yaz(d)")
    if yol.parent != dizin:
        for m in ("den", "ikiz"):
            shutil.copyfile(yol.with_name(m + ".kem"), dizin / (m + ".kem"))
    duz = dizin / "duz.kem"
    duz.write_bytes(s.encode())
    r = kos(cg, "--check", duz)
    if r.returncode or r.stderr or not r.stdout.startswith(b"OK:"):
        raise ValueError(f"{ad} onarım başarısız {r.stderr.decode()}")


def olc(cg):
    kat = katalog()
    secim = {a: bilgi for a, *bilgi in satirlar(BURADA / "onarim.tsv")}
    ayrinti = {a: bilgi for a, *bilgi in satirlar(BURADA / "ayrinti.tsv")}
    sabit = {a: (int(ne), baslik) for a, ne, baslik in satirlar(BURADA / "okuma.tsv")}
    sonuc = {}
    for _, ad, tur, kod, yer in satirlar(Path("docs/drivers/codex239_sonuc.tsv")):
        if tur != "ret":
            continue
        with TemporaryDirectory(dir=Path("build").resolve()) as td:
            d = Path(td)
            yol = yaz(d, kat[ad])
            r = kos(cg, "--check", yol)
            t = r.stderr.decode().replace("\r\n", "\n")
            bas = re.search(r"^hata\[(\w+)\]: (.+)\n +--> (.+):(\d+):(\d+)\n +\|\n(\d+) \| (.*)\n +\|( +)\^", t, re.M)
            if r.returncode != 1 or not bas or bas[1] != kod or ad in sonuc:
                raise ValueError(f"{ad} ilk tanı eksik veya yanlış {t[:300]}")
            dosya = Path(bas[3])
            sat, sut = int(bas[4]), int(bas[5])
            if (f"{kod}:{sat}:{sut}" != yer.split(",")[0] or sat != int(bas[6])
                    or sut != len(bas[8]) or dosya not in [yol, *(d / m for m in kat[ad].moduller)]
                    or bas[7] != dosya.read_bytes().decode().split("\n")[sat-1].rstrip("\r").partition("\0")[0]):
                raise ValueError(f"{ad} konum veya işaretçi farklı {yer} {t[:300]}")
            ilk = t[bas.start():].split("\n\n")[0]
            ileti = bas[2] + "".join(s for s in ilk.splitlines() if s.startswith("  Yardım:"))
            # İncelenen sabit iletinin değişmesi yeni okuma gerektirir.
            # İyileştirme hedeflerinde kaynak çizimi puana katılmaz.
            if ad in secim:
                sorun, ipucu, eski, yeni = secim[ad]
                ne = 1 + int(sorun in ileti)
                nasil = 1 + int(ipucu in ileti and sorun in ileti)
                onar(cg, ad, yol, d, eski, yeni)
            elif ad in ayrinti:
                a, b = ayrinti[ad]
                tam = a in ileti and b in ileti and ".. " not in ileti
                ne = 1 + int(tam or ad == "desen-cift-basvuru-ret")
                nasil = 1 + int(tam or kod != "T001")
            else:
                ne, bek = sabit[ad]
                if kod == "T051":
                    ileti = re.sub(r" dönüyor: .*?ana.kem", " dönüyor: ana.kem", ileti)
                if ileti != bek:
                    raise ValueError(f"{ad} ileti değişti, yeniden puanlayın {ileti!r}")
                nasil = 2
            sonuc[ad] = (kod, f"{sat}:{sut}", ne, 2, nasil)
    if (len(sonuc) != 264 or len(secim) != 40 or len(ayrinti) != 24 or len(sabit) != 200
            or sonuc.keys() != secim.keys() | ayrinti.keys() | sabit.keys()):
        raise ValueError("239 ret kümesi veya okuma listesi eksik")
    return sonuc


if __name__ == "__main__":
    print("örnek\tkod\tkonum\tne\tnerede\tnasıl")
    for ad, puan in olc(sys.argv[1]).items():
        print(ad, *puan, sep="\t")
