"""İki ikiliyle 264 ret dökümünü ve 64 onarımın IR çıktısını karşılaştır."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from puan import BURADA, katalog, kos, onar, satirlar, yaz
from sina import llvm_ret


def eslik(eski, yeni):
    if Path(eski).samefile(yeni):
        raise ValueError("İki ayrı ikili gerekli")
    kat = katalog()
    yerler = {a: yer for _, a, tur, _, yer in satirlar(Path("docs/drivers/codex239_sonuc.tsv"))
              if tur == "ret"}
    duzelt = {a: (e, y) for a, *_, e, y in [*satirlar(BURADA / "onarim.tsv"),
                                             *satirlar(BURADA / "ek_onarim.tsv")]}
    once, sonra = [{a: list(map(int, puan)) for a, _, _, *puan in
                    satirlar(Path(f"docs/drivers/codex269_{ad}.tsv"))} for ad in ("once", "sonra")]
    if (len(once) != 264 or yerler.keys() != once.keys() or once.keys() != sonra.keys() or len(duzelt) != 64
            or duzelt.keys() != {a for a in once if sum(sonra[a]) > sum(once[a])}):
        raise ValueError("Onarımlar puanı yükselen örneklerle eşleşmiyor")
    for a in once:
        with TemporaryDirectory(dir=Path("build").resolve()) as td:
            d = Path(td)
            yol = yaz(d, kat[a])
            for kip, rc in [("--checkdump", 0), ("--llvm", 1)]:
                karsilastir(a, eski, yeni, yol, kip, yerler[a], rc)
            if a in duzelt:
                onar(yeni, a, yol, d, *duzelt[a])
                karsilastir(a, eski, yeni, d / "duz.kem", "--check", b"OK:", 0)
                karsilastir(a, eski, yeni, d / "duz.kem", "--llvm", b"target triple", 0)
    print(f"{len(once)} aynı ret dökümü ve LLVM reddi, {len(duzelt)} aynı kabul ve IR")


def karsilastir(ad, eski, yeni, yol, kip, bas, rc):
    x, y = (kos(cg, kip, yol) for cg in (eski, yeni))
    if x.returncode != rc or (x.returncode, x.stdout, x.stderr) != (y.returncode, y.stdout, y.stderr):
        raise ValueError(f"{ad} {kip} çıkış veya çıktı farkı {x.returncode} {y.returncode}")
    if kip == "--checkdump":
        # 239'daki tek ek T022 satırı da yukarıda bayt bayt karşılaştırılır.
        uygun = ([":".join(s.split("\t")) for s in x.stdout.decode().splitlines()] == bas.split(",")
                 and (not x.stderr or (ad == "oge-ret" and x.stderr.startswith(b"T022: "))))
    elif rc == 1:
        llvm_ret(x, bas)
        return
    else:
        uygun = x.stdout.startswith(bas) and not x.stderr
    if not uygun:
        raise ValueError(f"{ad} {kip} beklenmeyen çıktı {x.stdout[:100]!r} {x.stderr[:100]!r}")


if __name__ == "__main__":
    eslik(*sys.argv[1:])
