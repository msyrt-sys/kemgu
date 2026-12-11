"""Bootstrap'un C ile üretilen ilk IR dosyasını girdi özetine göre yeniler."""

from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from kilitli import kilit_al

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "test"))
from cekirdek_modulleri import modul_ozeti


def ozet(yol):
    with yol.open("rb") as dosya:
        return file_digest(dosya, "sha256").hexdigest()


def girdi_ozeti(derleyici, kaynak):
    ortam = {ad: deger for ad, deger in os.environ.items() if ad.startswith("KEMGU_BOLGE_KAPALI_")}
    girdiler = ["--llvm", kaynak.as_posix(), ozet(kaynak), modul_ozeti(kaynak), ozet(derleyici), ortam]
    return sha256(json.dumps(girdiler, sort_keys=True).encode("utf-8")).hexdigest()


def var_olan(urun, damga):
    try:
        bilgi = json.loads(damga.read_text(encoding="utf-8"))
        return bilgi, ozet(urun)
    except (OSError, ValueError):
        return None, None


def guncelle(derleyici, kaynak, urun):
    damga = urun.with_suffix(urun.suffix + ".json")
    with kilit_al(urun.with_suffix(urun.suffix + ".lock")):
        girdi = girdi_ozeti(derleyici, kaynak)
        once, onceki_ir = var_olan(urun, damga)
        if onceki_ir is not None and once == {"girdi": girdi, "ir": onceki_ir}:
            print(f"BOOTSTRAP IR isabet {girdi[:12]}")
            return
        with TemporaryDirectory(prefix=".cgboot-", dir=urun.parent) as dizin:
            ara = Path(dizin) / "stage0.ll"
            with ara.open("wb") as ir:
                subprocess.run([str(derleyici.resolve()), "--llvm", str(kaynak)], stdout=ir, check=True)
            if not ara.stat().st_size:
                raise ValueError("Bootstrap ilk IR dosyası boş")
            if girdi_ozeti(derleyici, kaynak) != girdi:
                raise ValueError("Bootstrap ilk IR derlenirken girdiler değişti")
            yeni_ir = ozet(ara)
            if onceki_ir != yeni_ir:
                ara.replace(urun)
            damga_ara = Path(dizin) / "stage0.json"
            damga_ara.write_text(json.dumps({"girdi": girdi, "ir": yeni_ir}) + "\n", encoding="utf-8")
            damga_ara.replace(damga)
        print(f"BOOTSTRAP IR derlendi {girdi[:12]}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Kullanım: bootstrap_onbellek.py DERLEYİCİ KAYNAK IR")
    try:
        guncelle(*(Path(ad) for ad in sys.argv[1:]))
    except (OSError, ValueError, subprocess.CalledProcessError) as hata:
        raise SystemExit(f"Bootstrap ilk IR üretilemedi: {hata}") from hata
