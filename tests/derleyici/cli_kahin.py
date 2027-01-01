"""CLI sözleşmesi: çıkış, stdout ve stderr ayrı ayrı dondurulur."""
import argparse
import json
import os
from pathlib import Path
import re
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
        s = veri.replace(os.fsencode(yol), b"$EXE").replace(b"\r\n", b"\n").decode("utf-8", "backslashreplace")
        # IR'ın kendisi burada donmaz (her üretici değişikliğinde bayatlar): hedef üçlüsü ve tanımlanan adlar yeter.
        if "target triple" in s:
            s = "\n".join(x if x.startswith("target") else re.sub(r"\(.*", "", x)
                          for x in s.split("\n") if x.startswith(("target triple", "define ")))
        return s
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
    a.add_argument("--yenile", action="store_true", help="beklenen.json'u ölçülenle yaz (farkı git diff ile incele)")
    sec = a.parse_args()
    dosya = KORPUS / "beklenen.json"
    olculen = olc(sec.derleyici)
    if sec.yenile:
        dosya.write_text(json.dumps(olculen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return 0
    sabit = json.loads(dosya.read_text(encoding="utf-8"))
    if not olculen or olculen.keys() != sabit.keys():
        raise SystemExit("Eksik, fazla veya bayat CLI satırı")
    hatalar = 0
    for ad, sonuc in olculen.items():
        if os.name == "nt" and ad in {"dizin", "yol"}:
            print(f"ATLANDI (Windows dosya açma davranışı dondurulmadı): cli_kahin {ad}")
            continue
        for alan, b, g in zip(("rc", "stdout", "stderr"), sabit[ad], sonuc):
            if b != g:
                print(f"🔴 {ad} {alan}: beklenen {str(b)[:200]!r}, gelen {str(g)[:200]!r}")
                hatalar += 1
    print(f"CLI {len(olculen)} senaryo, {hatalar} hata")
    return int(bool(hatalar))


if __name__ == "__main__":
    raise SystemExit(main())
