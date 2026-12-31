"""İzlenen hiçbir dosyayı veya önceki ikiliyi bozma."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def dene(bozma, ileti):
    with tempfile.TemporaryDirectory(prefix="bozma163-", dir="build") as yer:
        kok = Path(yer).resolve()
        arac = kok / "tools/matris163"
        veri = kok / "tests/matris163"
        for kaynak, hedef in [("tools/matris163", arac), ("tests/matris163", veri)]:
            shutil.copytree(kaynak, hedef, ignore=shutil.ignore_patterns("__pycache__"))
        (kok / "belgeler").symlink_to(Path("belgeler").resolve(), target_is_directory=True)
        (kok / "build").mkdir()
        for ad in ("kemgu", "kdl_runtime.o"):
            (kok / "build" / ad).symlink_to(Path("build", ad).resolve())
        dosya = veri / "eksenler.json"
        if bozma == "kâhin":
            dosya = arac / "uret.py"
            metin = dosya.read_text(encoding="utf-8")
            satir = "    return olcu(t, a)\n"
            if metin.count(satir) != 1:
                sys.exit("kâhin bozma noktası değişmiş")
            metin = metin.replace(satir, '    return olcu(t, a) + int(d.ad == "yerel/tam8/oku")\n')
        elif bozma == "kayıt":
            dosya = veri / "acik.tsv"
            metin = dosya.read_text(encoding="utf-8")
            metin += "C163-999\tyerel/tam8/oku\t-O0\tyanlış değer\t-93 -93\t0 0\n"
        else:
            eksen = json.loads(dosya.read_text(encoding="utf-8"))
            if bozma == "eksen":
                del eksen["yer"]
            else:
                eksen["işlem"] = {}
            metin = json.dumps(eksen, ensure_ascii=False)
        dosya.write_text(metin, encoding="utf-8", newline="")
        sonuc = subprocess.run([sys.executable, "-B", "-X", "utf8", arac / "kapi.py"],
                               cwd=kok, capture_output=True, encoding="utf-8", timeout=100)
        if sonuc.returncode != 1 or ileti not in sonuc.stderr:
            sys.exit(f"{bozma} beklenmeyen sonuç: {sonuc.returncode} {sonuc.stdout} {sonuc.stderr}")
        print(bozma, sonuc.returncode, sonuc.stderr.strip(), flush=True)


if __name__ == "__main__":
    dene("eksen", "eksik eksen")
    dene("boş", "sıfır birleşim")
    dene("kâhin", "yeni sapma ('yerel/tam8/oku', '-O0') yanlış değer, beklenen '-92 -92', gelen '-93 -93'")
    dene("kayıt", "bayat açık satırı ('yerel/tam8/oku', '-O0')")
    print("MATRIS163 BOZMA OK 4/4")
    subprocess.run([sys.executable, "-B", "-X", "utf8", Path(__file__).with_name("llvm_bozma.py")],
                   check=True)
