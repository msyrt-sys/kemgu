"""H3.2 sabotajı: dokuz taahhüdün kuralını derleyicinin build/ altındaki kopyasında gerçekten kapat.

`tools/kural/isaretle.py` selfhost/codegen.kem'in kopyasına anahtar koyar, kopya bir kez derlenir. Her taahhüt için o
tanının bütün noktaları kapatılır ve `dil_kaniti.BAGLAR`daki ihlal programı yeniden denetlenir. Kural kapalıyken tablo
hâlâ tutuyorsa o satır kuralı ölçmüyordur ve kapı kırmızı olur. Kanıtladığı yalnız budur: bağlı program kurala duyarlıdır.
Kuralın bütün ihlalleri yakaladığını göstermez (geniş tarama calistir_kural_sabotaj ve calistir_bozma_taramasi'ndadır).
"""
from pathlib import Path
import os
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / y) for y in ("tools/kabul", "tools/kural", "tools/derleme", "tools/altin")]
import dil_kaniti as dil
import garanti
import isaretle

ASIL = KOK / "build/codegen"
# Tanı kodunu değişkenden veren noktalar (işlev, işaretleyicinin yazdığı ad): yetkide L001/L002/L004'ün yerine CP005 çıkar.
EK = {"L001": {("lin_gecici", "sekil_hata")}, "CP005": {("lin_tuket_islem", "kod"), ("tekli_kontrol", "L004")}}


def tanilar(der, yol, kapali=()):
    """Denetleyicinin `KOD:satır` kümesi. Çökme ya da bozuk döküm kanıt değildir."""
    kural = ["--kural", "," + ",".join(map(str, kapali)) + ","] if kapali else []
    p = subprocess.run([der, *kural, "--checkdump", yol.name], cwd=yol.parent, capture_output=True, timeout=120)
    dokum = p.stdout.decode()
    if p.returncode not in (0, 1) or not re.fullmatch(r"OK\n|(?:[A-Z]+\d+[a-z]?\t\d+\t\d+\n)+", dokum):
        raise ValueError(f"{yol.name} kapalı={len(kapali)} rc={p.returncode} {p.stderr[-200:]!r}")
    return {":".join(s.split("\t")[:2]) for s in dokum.splitlines() if s != "OK"}


def kosum(der, yol, td, kapali=()):
    """Programı üret, bağla ve koştur; panik iletisi geldi mi."""
    kural = ["--kural", "," + ",".join(map(str, kapali)) + ","] if kapali else []
    ir = subprocess.run([der, *kural, "--llvm", yol], capture_output=True, check=True, timeout=120).stdout
    (td / "p.ll").write_bytes(ir)
    subprocess.run(["clang", "-w", "-O0", td / "p.ll", KOK / "build/kdl_runtime.o", "-lm", "-lpthread", "-o", td / "p.exe"],
                   check=True, timeout=300)
    p = subprocess.run([td / "p.exe"], capture_output=True, timeout=60)
    return bool(p.returncode) and b"PANIK" in p.stdout + p.stderr


def dene(bag, der, noktalar, td):
    """Kural açıkken tablo tutmalı, kapalıyken aynı program artık yakalanmamalı."""
    ad, _, ornek, tani, dosya, hukum = bag
    inceleme = KOK / "test/inceleme" / (dosya + ".kem")
    if hukum == "panik":
        kapali = [n for n, p in noktalar.items() if p.kod == "DIZI_AL"]
        olcum = lambda k=(), d=der: kosum(d, inceleme, td, k)
        if not kapali or not olcum(d=ASIL) or not olcum():
            raise ValueError(f"{ad}: sınır paniği kural açıkken yok")
        if olcum(kapali):
            raise ValueError(f"{ad}: denetim kapalıyken program yine panikliyor")
        return f"{ad} · sınır denetimi ({len(kapali)} nokta) kapalı → {dosya} paniksiz"
    yol = td / "ihlal.kem"
    yol.write_text(garanti.programlar()["ihlal\t" + ornek], encoding="utf-8")
    kapali = [n for n, p in noktalar.items() if p.tur == "tanı" and (p.kod == tani or (p.islev, p.kod) in EK.get(tani, ()))]
    sonuc = []
    for y, hedef in [(yol, tani)] + ([(inceleme, hukum)] if hukum.startswith(tani + ":") else []):
        once = tanilar(ASIL, y)
        var = lambda k: any(t == hedef or t.startswith(hedef + ":") for t in k)
        if once != tanilar(der, y) or not var(once):
            raise ValueError(f"{ad}: kural açıkken {hedef} yok ya da kopya asıldan farklı")
        sonra = tanilar(der, y, kapali)
        if not kapali or var(sonra):
            raise ValueError(f"{ad}: {tani} kapalıyken {hedef} hâlâ çıkıyor")
        sonuc.append("KABUL" if not sonra else ",".join(sorted(sonra)))
    return f"{ad} · {tani} ({len(kapali)} nokta) kapalı → {ornek}: {sonuc[0]}"


def main():
    if os.name == "nt":
        print("ATLANDI (Windows: derleyici kopyasının ek bağlaması): kural sabotajı; aynı kopya Linux ve ARM64'te ölçülür")
        return
    os.chdir(KOK)
    with TemporaryDirectory(dir="build", prefix="kural156-") as tmp:
        td = Path(tmp).resolve()
        der, noktalar = isaretle.kur(td, ASIL)
        satirlar = [dene(b, der, noktalar, td) for b in dil.BAGLAR]
        # Ölçenin kendi sınaması: yanlış kural kapatılırsa kırmızı olmalı.
        ters = {n: p for n, p in noktalar.items() if p.kod != "G006"}
        try:
            dene(next(b for b in dil.BAGLAR if b[3] == "G006"), der, ters, td)
        except ValueError:
            pass
        else:
            raise ValueError("Kapatılmayan kural fark edilmedi")
    print(*satirlar, f"KURAL156 OK {len(satirlar)}", sep="\n")


if __name__ == "__main__":
    main()
