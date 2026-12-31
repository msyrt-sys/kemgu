"""Genel işlev envanteri, kaynak satırları ve şablon çağrıları."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path("tools/belge").resolve())]
sys.path.append(str(Path("tests/stdlib").resolve()))
from ortak import kutuphane, derle, kos
from kitap import kirmizi
from stdlib import imzalar, oku, temizle, testler

REHBER = Path("belgeler/stdlib/Cagrilar.md")


def envanter():
    for p in sorted(Path("stdlib").rglob("*.kem*")):
        if p.name.endswith((".kem", ".kem.in")):
            for tur, ad, _ in imzalar(temizle(oku(p))):
                if tur == "işlev":
                    yield p.as_posix(), ad


def satirlar(s, beklenen):
    maliyet = {}
    for satir in oku("tools/belge/sozlesme.tsv").splitlines():
        k, _, hata, sure = satir.split("\t")
        maliyet[k] = (sure, "panik" in hata)
    baglar = set()
    gorulen = set()
    ek = {}
    modul = ""
    for satir in s.splitlines():
        if satir.startswith("## ["):
            modul = unquote(satir.split("](../../")[1][:-1])
        if not re.match(r"^`\w+` \|", satir):
            continue
        isim, anlam, sure, panik, ornek = satir.split(" | ")
        ad = isim.strip("`")
        kimlik = (modul, ad)
        if kimlik in gorulen or kimlik not in beklenen:
            raise ValueError(f"Geçersiz işlev {kimlik}")
        gorulen.add(kimlik)
        if (not anlam.endswith((".", "?")) or not re.search(r"\w", anlam)
                or not re.fullmatch(r"O\([\w·√²+() ]+\)", sure) or not panik.strip()):
            raise ValueError(f"Eksik açıklama {kimlik}")
        if modul.endswith(".in"):
            ek[ad] = ornek.strip("`")
            if not ek[ad].startswith(ad + "("):
                raise ValueError(f"Şablon çağrısı farklı {ad}")
            continue
        bedel, durur = maliyet[Path(modul).stem + "." + ad]
        if bedel != sure or (durur and panik == "—"):
            raise ValueError(f"Maliyet veya panik farklı {kimlik}")
        m = re.fullmatch(r"\[`(.+?)`\]\(\.\./\.\./(.+)\) · satır (\d+)", ornek)
        if not m or Path(m[2]) not in dict(testler(modul)):
            raise ValueError(f"Örnek yolu farklı {kimlik}")
        baglar.add(Path(m[2]))
        metin = oku(m[2]).splitlines()
        c = m[1].replace(r"\|", "|")
        no = int(m[3]) - 1
        if (not c.startswith(ad + "(") or not c.endswith(")") or not 0 <= no < len(metin)
                or not re.search(rf"\b{ad}\(", metin[no].split("//")[0])
                or c not in " ".join(" ".join(metin[no:no+20]).split())):
            raise ValueError(f"Örnek çağrısı farklı {kimlik}")
    if gorulen != beklenen:
        raise ValueError(f"İşlev kapsamı farklı {sorted(beklenen - gorulen)}")
    return ek, baglar


def ornek_derle(p, yol, metin):
    # Dalga 90 ile aynı modül bileşimi. Ağ örneği yalnız derlenir.
    ad = yol.stem.removeprefix("test_")
    if ad.startswith("kripto"):
        ad = "kripto"
    p.write_bytes((kutuphane(ad) + "\n" + metin.replace("PORT90", "12345")).encode())
    r = subprocess.run(["build/codegen", "--llvm", p], timeout=30, capture_output=True)
    if r.returncode or not r.stdout.startswith(b"target triple"):
        raise ValueError(f"Bağlı örnek derlenmedi {yol} {r.stderr[:120]!r}")


def bagli_ornekler(baglar):
    with tempfile.TemporaryDirectory(dir="build") as td:
        p = Path(td) / "ornek.kem"
        for yol in sorted(baglar):
            ornek_derle(p, yol, oku(yol))
        ag = Path("tests/stdlib/ek/ag.kem")
        bozuk = oku(ag).replace('gonder(b, "X")', 'gonder(b)')
        kirmizi(lambda: ornek_derle(p, ag, bozuk), "Bağlı örnek derlenmedi")


def sablonlar(ek):
    # Her dizi çağrısı başlangıç değerini alır. Tablo işlemleri sırayla yürür.
    a = [2, 1, 2, 3]
    b = [1, 0, 0, 1]
    carpim = [sum(a[2*i+k] * b[2*k+j] for k in range(2)) for i in range(2) for j in range(2)]
    esle = [x*x + 2 for x in a]
    diziler = {
        "grup_benzersiz": list(dict.fromkeys(a)), "mat_carp_paralel": carpim,
        "sirala_tam": sorted(a), "sirala_paralel": sorted(a),
        "suz_buyuk": [x for x in a if x > 1], "paralel_bol": a[1:3], "paralel_esle": esle,
    }
    tablo = {"grup_olustur", "grup_koy", "grup_bul", "grup_var", "grup_sil"}
    if ek.keys() != tablo | diziler.keys() | {"paralel_indirge"}:
        raise ValueError("Şablon çıktısı tanımsız")
    with tempfile.TemporaryDirectory(dir="build") as td:
        dizin = Path(td)
        satirlar = []
        for p in sorted(Path("stdlib").glob("*.kem.in")):
            shutil.copyfile(p, dizin / p.stem)
            satirlar.append("kullan " + Path(p.stem).stem + "::*;")
        satirlar.extend([
            "işlev main() -> tam32 {", "değişken t = " + ek["grup_olustur"] + ";",
            "yazdir_tam(" + ek["grup_koy"] + ");",
            "eşleş " + ek["grup_bul"] + " { değer(v) => { yazdir_tam(v); } hiç => { ver 1; } }",
            "eğer değil " + ek["grup_sil"] + " { ver 2; }",
            "eğer " + ek["grup_var"] + " { ver 3; }",
            f"değişken a: Dizi<tam32> = {a};", f"değişken b: Dizi<tam32> = {b};",
        ])
        beklenen = [1, 9]
        for ad, degerler in diziler.items():
            satirlar.extend([f"a = {a};", "değişken d_" + ad + " = " + ek[ad] + ";",
                            f"yazdir_tam(dizi_boyut(d_{ad}));",
                            "için x: d_" + ad + " { yazdir_tam(x); }"])
            beklenen.extend([len(degerler), *degerler])
        satirlar.extend([f"a = {a};", "yazdir_tam64(" + ek["paralel_indirge"] + ");", "ver 0; }"])
        beklenen.append(sum(esle))
        sonuc = kos(derle(dizin, "\n".join(satirlar)))
        if sonuc.replace(b"\r\n", b"\n") != "".join(f"{x}\n" for x in beklenen).encode():
            raise ValueError(f"Şablon sonucu farklı {sonuc!r}")


if __name__ == "__main__":
    s = oku(REHBER)
    anahtarlar = set(envanter())
    ek, baglar = satirlar(s, anahtarlar)
    bagli_ornekler(baglar)
    print(len(baglar), "bağlı kaynak derlendi")
    sablonlar(ek)
    print(len(anahtarlar) - len(ek), "bağlı çağrı,", len(ek), "koşulan şablon çağrısı")
    kirmizi(lambda: satirlar(s, anahtarlar | {("stdlib/ag.kem", "yeni")}), "İşlev kapsamı")
    for eski, yeni, iz in [
        ("TCP bağlantısı açar.", "", "Eksik açıklama"),
        ("TCP bağlantısı açar. | O(n)", "TCP bağlantısı açar. | O(1)", "Maliyet veya panik"),
        ("n > 46 |", "— |", "Maliyet veya panik"),
        ('gonder(b, "X")', 'gonder(b, "Z")', "Örnek çağrısı"),
        ("grup_bul(t, 7)", "grup_var(t, 7)", "Şablon çağrısı"),
    ]:
        if s.count(eski) != 1:
            raise ValueError(eski)
        kirmizi(lambda: satirlar(s.replace(eski, yeni), anahtarlar), iz)
    kirmizi(lambda: sablonlar({**ek, "suz_buyuk": "suz_buyuk(a, 2)"}), "Şablon sonucu")
    kirmizi(lambda: sablonlar({**ek, "yeni": "yeni(a)"}), "Şablon çıktısı")
