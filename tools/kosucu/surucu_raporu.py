"""Bağımsız sürücü koşumunda tarif satırlarını kapı başına birleştir."""
from collections import defaultdict
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
from make_tarifleri import tarifleri_oku
from kayit_denetimi import kapi


def rapor(iz, hedefler, tarifler):
    satirlar = defaultdict(list)
    for satir in iz.read_text(encoding="utf-8").splitlines():
        ad, bas, son, rc = satir.split("\t")
        satirlar[ad].append((float(bas), float(son), int(rc)))

    def olcumler(ad):
        if ad in satirlar:
            return satirlar[ad]
        # Birleştirilen kapılar ayrı tarif çalıştırmaz. Süreleri ortak
        # önkoşullarının ilk başlangıcı ile son bitişi arasındadır.
        t = tarifler.get(ad)
        if not t or t.komut:
            return []
        alt = [olcumler(on) for on in t.onkosullar]
        if any(not v for v in alt):
            return []
        return [satir for grup in alt for satir in grup]

    yield "hedef\trc\tsure_sn\tdurum"
    # Şemsiyeyi durduran ortak derleme/denetim hatası da adıyla görünsün.
    for ad in sorted(set(hedefler) | {ad for ad in satirlar if kapi(ad)}):
        veriler = olcumler(ad)
        if veriler:
            rc = next((kod for _, _, kod in veriler if kod), 0)
            sure = max(b for _, b, _ in veriler) - min(a for a, _, _ in veriler)
            durum = "tarif" if ad in satirlar else "ortak"
        else:
            rc, sure, durum = 2, 0, "çalışmadı"
        yield f"{ad}\t{rc}\t{sure:.3f}\t{durum}"


def main(iz, cikti, kod, *hedefler):
    iz = Path(iz)
    os.environ["KEMGU_TARIF_EK"] = "D84_BIRLIKTE=1 D84_ARM_HAZIR=1 D84_KOPRU_HAZIR=1"
    tarifler = tarifleri_oku(Path.cwd(), "Makefile", "tests/drivers/Makefile.drivers")
    satirlar = list(rapor(iz, hedefler, tarifler))
    metin = "\n".join(satirlar) + "\n"
    gecici = iz.with_name(iz.name + ".tsv")
    gecici.write_text(metin, encoding="utf-8")
    gecici.replace(cikti)
    print(metin, end="")
    iz.unlink()
    iz.with_name(iz.name + ".kilit").unlink(missing_ok=True)
    return int(kod) or int(any(s.split("\t")[1] != "0" for s in satirlar[1:]))


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
