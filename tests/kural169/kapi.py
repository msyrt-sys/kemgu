"""Kısa yazımları ölçüm tablosuyla, tam programları derleyiciyle karşılaştır."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ornekler import KITAP, NOT, gecisler, kayitlar, sina
from ornek_denetle import dene, oku


def belge(g, ders, notlar, dizin):
    ad = g.yol.name
    cift = f"{g.kod} `{g.eski}` → `{g.yeni}`"
    if notlar.count(cift) != 1:
        raise ValueError(f"Sürüm notunda {ad} için {g.kod} geçişi eksik veya yinelenmiş.")
    satir = next(s for s in notlar.splitlines() if cift in s)
    if not satir.startswith("- [") or f"](kitap/{g.ders.name})" not in satir:
        raise ValueError(f"Sürüm notunda {ad} için ders bağlantısı yanlış.")
    bas = f"| {g.kod} | `{g.eski}` | "
    son = f" | [`{g.yeni}`](../../{g.yol.as_posix()}) |"
    if sum(s.startswith(bas) and s.endswith(son) for s in ders.splitlines()) != 1:
        raise ValueError(f"{g.ders} içinde {ad} için {g.kod} satırı yanlış.")
    if f"]({g.ders.name})" not in dizin.get(g.kod, ""):
        raise ValueError(f"Tanı dizininde {g.kod} için {g.ders.name} eksik.")


def bloklar(dizin):
    for ders in sorted(KITAP.glob("[0-9]*.md")):
        satirlar = ders.read_text(encoding="utf-8").splitlines()
        for o in oku(ders):
            n = int(o.yer.rsplit(":", 1)[1])
            if n < 3 or not satirlar[n - 3].startswith("<!-- örnek "):
                continue
            if o.tur == "parca" or (o.tur == "ret" and satirlar[n - 3] != f"<!-- örnek {o.beklenen} -->"):
                raise ValueError(f"{o.yer} örnek etiketi tanıyla uyuşmuyor.")
            if o.tur == "ret" and f"]({ders.name})" not in dizin.get(o.beklenen, ""):
                raise ValueError(f"Tanı dizininde {o.beklenen} için {ders.name} eksik.")
            yield o


def kitap_ornegi(o):
    with tempfile.TemporaryDirectory(dir="build") as td:
        try:
            dene(o, "codegen", Path(td))
        except (ValueError, subprocess.SubprocessError) as hata:
            raise ValueError(f"{o.yer} örneği başarısız. {hata}") from hata


def calistir(*komut):
    return subprocess.run(komut, capture_output=True, timeout=10, encoding="utf-8")


def olc(k):
    """Kabul, tanı, çağrı genişliği, arayüz ve çalışan programı ayrı ayrı ölç."""
    der = shutil.which("build/codegen") or "build/codegen"
    yol = Path(k["örnek"])
    beklenen = k["şimdi"]
    if yol.parent.name == "check_korpus":
        r = calistir(der, "--check", yol)
        kodlar = re.findall(r"^hata\[(\w+)\]:", r.stdout + r.stderr, re.M)
        gelen = ",".join(dict.fromkeys(kodlar)) or "OK"
        if gelen != beklenen or r.returncode != int(beklenen != "OK"):
            raise ValueError(f"{yol} için {beklenen} bekleniyor. Gelen {gelen}, çıkış {r.returncode}.")
        return
    if k["değişim"] == "arayüz":
        r = calistir(der, "--arayuz", yol)
        if r.returncode or f"SABIT\tUST\tdtam64\t{beklenen}" not in r.stdout.splitlines():
            raise ValueError(f"{yol} arayüzünde {beklenen} yok.")
        return
    with tempfile.TemporaryDirectory(dir="build") as td:
        ir = Path(td) / "program.ll"
        ikili = Path(td) / "program.exe"
        with ir.open("wb") as f:
            subprocess.run([der, "--llvm", yol], stdout=f, check=True, timeout=10)
        if k["değişim"] == "IR":
            if not any("call " in s and "@dar(" in s and s.endswith(beklenen + ")")
                       for s in ir.read_text(encoding="utf-8").splitlines()):
                raise ValueError(f"{yol} çağrısında {beklenen} yok.")
            return
        subprocess.run(["clang", "-x", "ir", ir, "-x", "none", "build/kdl_runtime.o",
                        "-o", ikili], check=True, timeout=10)
        r = calistir(ikili)
        rc, cikti = beklenen.split(":", 1)
        metin = cikti.replace("|", "\n") + ("\n" if cikti else "")
        if int(rc) == -6:  # Tabloda Linux SIGABRT, konakta eşdeğer çıkış aranır.
            kabul = (127, 0xC0000409) if os.name == "nt" else (-signal.SIGABRT,)
            uygun = r.returncode in kabul and not r.stdout and r.stderr == metin
        else:
            uygun = (r.returncode, r.stdout, r.stderr) == (int(rc), metin, "")
        if not uygun:
            raise ValueError(f"{yol} için {beklenen} bekleniyor. Gelen {r.returncode}, {r.stdout!r}, {r.stderr!r}.")


def tani_dizini():
    metin = (KITAP / "tani-dizini.md").read_text(encoding="utf-8")
    return {s.split()[1]: s for s in metin.splitlines() if s.startswith("| ")}


def denetle():
    basla = time.monotonic()
    notlar = NOT.read_text(encoding="utf-8")
    # İzlenen dizinin bayatlığını calistir_uretilenler ayrıca denetler.
    dizin = tani_dizini()
    gecis = gecisler()
    for g in gecis:
        belge(g, g.ders.read_text(encoding="utf-8"), notlar, dizin)
    ornek = list(bloklar(dizin))
    diger = [k for k in kayitlar() if k["değişim"] != "ret"]
    if (len(gecis), len(ornek), len(diger)) != (58, 41, 45):
        raise ValueError("58 geçiş, 41 kitap örneği ve 45 ek ölçüm bekleniyor.")
    if {Path(k["örnek"]) for k in diger if k["örnek"].startswith("tests/")} != set(
            Path("tests/kural169/olcum").glob("*.kem")):
        raise ValueError("Ölçüm dosyaları tabloyla uyuşmuyor.")
    with ThreadPoolExecutor(max_workers=2) as isler:
        for denetim, girdiler in ((sina, gecis), (kitap_ornegi, ornek), (olc, diger)):
            list(isler.map(denetim, girdiler))
    print(f"Kural 169 geçti. {len(gecis)} geçiş, {len(ornek)} kitap örneği, "
          f"{len(diger)} ek ölçüm, {time.monotonic()-basla:.2f} sn.")


if __name__ == "__main__":
    try:
        denetle()
    except (ValueError, OSError, subprocess.SubprocessError) as hata:
        sys.exit(str(hata))
