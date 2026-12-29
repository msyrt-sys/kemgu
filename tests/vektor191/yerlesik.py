"""Başvuru işlevlerini eklemeden derleyicinin gerçekten tanıdığı işlemleri ölç."""
import re
import subprocess as sp

from islemler import vek


def dene(td, derleyici):
    t, u, b, m = vek("tam32", 4), vek("tam64", 4), vek("dtam8", 16), vek("mantıksal", 16)
    ornekler = [
        (t, u, "a olarak "+u),
        (u, t, "a olarak "+t),
        (vek("kesirli32", 4), t, "a olarak "+t),
        (t, vek("tam32", 2), "vektor_alt(a)"),
        (t, vek("tam32", 2), "vektor_ust(a)"),
        (t, vek("tam32", 8), "vektor_birlestir(a, a)"),
        (t, t, "vektor_karistir(a, 3, 2, 1, 0)"),
        (b, b, "vektor_tablo(a, a)"),
        (m, "dtam64", "vektor_maske(a)"),
        (m, "tam32", "vektor_bit_say(a)"),
        (m, "mantıksal", "vektor_ve_azalt(a)"),
        (m, "mantıksal", "vektor_veya_azalt(a)"),
    ]
    eksik = 0
    for kaynak, hedef, ifade in ornekler:
        yol = td / "yerlesik.kem"
        kod = f"işlev dene(a: {kaynak}) -> {hedef} {{ ver {ifade}; }}\n"
        yol.write_text(kod, encoding="utf-8", newline="")
        sonuc = []
        for kip in ("--check", "--llvm"):
            p = sp.run([derleyici, kip, yol], capture_output=True, timeout=10)
            if p.returncode == 0:
                if kip == "--llvm" and b"@dene(" not in p.stdout:
                    raise ValueError(kod)
                sonuc.append("OK")
            else:
                tani = re.findall(rb"\b[A-Z]+[0-9]{3}\b", p.stderr)
                if p.returncode != 1 or not tani:
                    raise ValueError((kod, kip, p.returncode, p.stderr))
                sonuc.append(tani[0].decode("ascii"))
        if sonuc[0] != sonuc[1]:
            raise ValueError((kod, sonuc))
        print(sonuc[0], kaynak, ifade)
        eksik += sonuc[0] != "OK"
    if eksik:
        raise SystemExit(f"Yerleşik desteği eksik. {len(ornekler)} örneğin {eksik} tanesi reddedildi.")


if __name__ == "__main__":
    from pathlib import Path
    import tempfile
    with tempfile.TemporaryDirectory(dir="build", prefix="yerlesik191-") as dizin:
        dene(Path(dizin), "build/kemgu")
