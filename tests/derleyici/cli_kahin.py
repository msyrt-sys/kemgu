"""CLI sözleşmesi: çıkış, stdout ve stderr ayrı ayrı dondurulur."""
import argparse
import json
import hashlib
import platform
import os
from pathlib import Path
import subprocess
import tempfile

KORPUS = Path("test/cli_korpus")


def hazirla(dizin):
    for dosya in KORPUS.glob("*.kem*"):
        (dizin / dosya.name).write_bytes(dosya.read_bytes().replace(b"\r\n", b"\n"))
    ornek = (dizin / "ornek.kem").read_bytes()
    (dizin / "ölçü boşluk.kem").write_bytes(ornek)
    (dizin / "bos.kem").write_bytes(b"")
    (dizin / "bom.kem").write_bytes(b"\xef\xbb\xbf" + ornek)
    (dizin / "crlf.kem").write_bytes(ornek.replace(b"\n", b"\r\n"))
    (dizin / "buyuk.kem").write_bytes(b" " * (1024 * 1024) + ornek)


def calistir(ikili, dizin, senaryo):
    yol = str(Path(ikili).resolve())
    girdi = (dizin / senaryo["stdin"]).read_bytes() if "stdin" in senaryo else b""
    p = subprocess.run([yol, *senaryo["argv"]], cwd=dizin, capture_output=True,
                       input=girdi, timeout=20)
    def metin(veri):
        # Windows argümanı ANSI sayfasında verir: yol içeren ileti UTF-8 olmayabilir (o senaryolar aşağıda atlanır).
        # Program adı yardım çıktısında argv[0] olarak bulunur.
        return veri.replace(os.fsencode(yol), b"$EXE").replace(b"\r\n", b"\n").decode("utf-8", "backslashreplace")
    return [p.returncode, metin(p.stdout), metin(p.stderr)]


def olc(ikili):
    with tempfile.TemporaryDirectory(dir="build") as td:
        dizin = Path(td)
        hazirla(dizin)
        veri = json.loads((KORPUS / "senaryo.json").read_text(encoding="utf-8"))
        return {ad: calistir(ikili, dizin, s) for ad, s in veri.items()}


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--derleyici", required=True)
    a.add_argument("--aday", required=True)
    a.add_argument("--yenile", action="store_true",
                   help="kayıtlı satırların alan ve karmasını tazele, kapananları sil (yeni fark EKLEMEZ)")
    sec = a.parse_args()
    sabit = json.loads((KORPUS / "beklenen.json").read_text(encoding="utf-8"))
    izin = {}
    for satir in (KORPUS / "fark.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        ad, alan, karma, neden = satir.split("\t")
        if ad in izin or not neden.strip():
            raise ValueError(satir)
        izin[ad] = alan, karma
    c = olc(sec.derleyici)
    aday = olc(sec.aday)
    if not c or c.keys() != sabit.keys() or aday.keys() != c.keys() or izin.keys() - c.keys():
        raise SystemExit("Eksik, fazla veya bayat CLI satırı")
    hatalar = 0
    olculen = {}
    for ad, sonuc in c.items():
        if os.name == "nt" and ad in {"dizin", "yol"}:
            print(f"ATLANDI: {ad} için Windows C fopen davranışı dondurulmadı")
            continue
        if sonuc != sabit[ad]:
            print(ad, "C değişti", str(sonuc)[:180])
            hatalar += 1
        fark = ",".join(k for k, b, g in zip(("rc", "stdout", "stderr"), sabit[ad], aday[ad])
                        if b != g)
        # Varsayılan LLVM hedefi makineye bağlı. Yalnız beklenen konak
        # üçlüsünü kabul et. Açık --mimari satırlarını asla dönüştürme.
        kayit = aday[ad].copy()
        if ad == "varsayilan":
            arch = "aarch64" if platform.machine().lower() in ("arm64", "aarch64") else "x86_64"
            konak = arch + ("-pc-windows-gnu" if os.name == "nt" else
                           "-unknown-linux-gnu" if arch == "aarch64" else "-pc-linux-gnu")
            kayit[1] = kayit[1].replace(f'target triple = "{konak}"',
                                        'target triple = "aarch64-unknown-linux-gnu"', 1)
        ozet = hashlib.sha256(json.dumps(kayit, ensure_ascii=False).encode()).hexdigest()
        if fark:
            olculen[ad] = fark, ozet
        if not fark and ad not in izin:
            continue
        # "-": içerik IR'dir; her üretici değişikliğinde karma tazelemek ölçüm değil. Alanlar yine izlenir,
        # IR'ın kendisini codegen_diff/yapi_diff denetler.
        if izin.get(ad, ("", ""))[1] == "-":
            ozet = "-"
        if izin.get(ad) != (fark, ozet):
            print(ad, "yeni/değişen fark" if fark else "bayat fark", izin.get(ad), "→", fark)
            hatalar += 1
    if sec.yenile:
        yol = KORPUS / "fark.tsv"
        bas, *satirlar = yol.read_text(encoding="utf-8").splitlines()
        yeni = [bas]
        for satir in satirlar:
            ad, _, karma, neden = satir.split("\t")
            if ad in olculen:
                yeni.append("\t".join((ad, olculen[ad][0], "-" if karma == "-" else olculen[ad][1], neden)))
        yol.write_text("\n".join(yeni) + "\n", encoding="utf-8")
        print(f"fark.tsv: {len(satirlar)} → {len(yeni) - 1} satır")
        return 0
    print(f"CLI {len(c)} senaryo, {len(izin)} kayıtlı fark, {hatalar} hata")
    return int(bool(hatalar))


if __name__ == "__main__":
    raise SystemExit(main())
