"""On yanlış örneğin ilk iletisini ve küçük birer onarımı doğrudan kitapta sına."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path("tools/belge").resolve()))
from ornek_denetle import kaynaklari_yaz, oku

# Onarımlar, tanıdan bağımsız elle seçildi. Tek değişiklik aynı kaynağa uygulanır.
ONARIM = [
    (("beklenen tam32", "bulunan metin"), '"17"', "17"),
    (("tepsi", "1 değer"), "tepsi()", "tepsi(8)"),
    (("Kalem.sayi",), "k.sayi", "k.adet"),
    (("'tamam'", "'değer'", "sonuç"), "tamam(2)", "değer(2)"),
    (("'kullan'", "saklayın"), "yazdir_tam(kullan(fis));\n    yazdir_tam(kullan(fis));",
     "değişken n = kullan(fis);\n    yazdir_tam(n);\n    yazdir_tam(n);"),
    (("T için", "'fiyat'", "özellik"), "fiyat<T>(x: T)", "fiyat(x: Mal)"),
    (("kapalı", "'genel'"), "işlev teklif()", "genel işlev teklif()"),
    (("Alan", "kanalı"), "alan(k)", "k"),
    (("DosyaTutamacı", "metin"), 'dosya_kapat("duyuru.txt");', 'değişken d = dosya_ac("duyuru.txt", "okuma"); dosya_kapat(d);'),
    (("mantıksal", "karşılaştırma"), "eğer hatalar", "eğer hatalar > 0"),
]


def dene(cg, o, izler, eski, yeni):
    with TemporaryDirectory(dir="build") as td:
        def kos(s, kip, rc):
            yol = kaynaklari_yaz(s, Path(td))
            p = subprocess.run([cg, kip, yol], capture_output=True, encoding="utf-8", timeout=8)
            if p.returncode != rc or (not rc and p.stderr):
                raise ValueError(f"{o.yer} {kip} {p.returncode} {p.stderr}")
            return p

        hata = kos(o.kaynak, "--check", 1).stderr
        satirlar = hata.split("\n\n", 1)[0].splitlines()
        ilk = "\n".join([satirlar[0], *(s for s in satirlar if s.startswith("  Yardım:"))])
        if not ilk.startswith(f"hata[{o.beklenen}]:") or o.kaynak.count(eski) != 1:
            raise ValueError(f"{o.yer} kod veya düzeltme yeri farklı {ilk}")
        s = o.kaynak.replace(eski, yeni)
        if o.beklenen == "T007":
            s = "yapı Mal { fiyat: tam32; }\n" + s
        kos(s, "--check", 0)
        if "define " not in kos(s, "--llvm", 0).stdout:
            raise ValueError(f"{o.yer} düzeltmede IR yok")
        return all(iz in ilk for iz in izler)


def denetle(cg):
    ret = [o for o in oku(Path("belgeler/kilavuz/README.md")) if o.tur == "ret"]
    if len(ret) != 10 or len(ONARIM) != 10:
        raise ValueError("On kılavuz örneği bekleniyor")
    eksik = [i for i, (o, onar) in enumerate(zip(ret, ONARIM), 1) if not dene(cg, o, *onar)]
    print(f"Kılavuz · {10-len(eksik)}/10 ipucu, 10 onarım, eksik {eksik}")
    if eksik:
        raise ValueError("Kılavuzda gerekli ipucu eksik")


if __name__ == "__main__":
    denetle(sys.argv[1])
