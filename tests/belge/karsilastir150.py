"""Tanıyıcıyı ayırt edici örnekler, tek simgelik değişiklikler ve depo ile karşılaştır."""
from collections import Counter
from pathlib import Path
import random
import subprocess
import sys


KISA = (
    "test/check_korpus/tc79_32_param_sondaki_virgul.kem",
    "docs/drivers/codex123/T123_1_ara.kem", "docs/drivers/codex123/T123_1_bozuk.kem",
    "drivers/blok/kurtarma.kem", "stdlib/bariyer.kem", "examples/orta/duzen/cevir.kem",
    "test/cg_korpus/cg1_sabit.kem", "selfhost/lexer.kem",
)


def korpus(der, tani, uzun):
    yollar = KISA
    if uzun:
        yollar = subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).decode().split("\0")[:-1]
    if not yollar or (uzun and "selfhost/codegen.kem" not in yollar):
        raise ValueError("Depo taraması eksik")
    farklar = []
    red = bagimli = 0
    for sira, yol in enumerate(yollar, 1):
        if uzun and sira % 500 == 0:
            print(f"Depo {sira}/{len(yollar)}", file=sys.stderr)
        kaynak = Path(yol).read_bytes().decode("utf-8")
        kodlar = der.tani(yol)
        hata = kodlar & der.soz
        # İçe aktarılan bozuk modül de P kodu basabilir. Girişin aynı
        # baytlarını komşu modüller olmadan yeniden ayrıştır.
        if hata and "T040" in kodlar:
            hata = der.dene(kaynak)
            bagimli += int(not hata)
        red += bool(hata)
        if tani.tani(kaynak) == bool(hata):
            farklar.append((yol, sorted(hata), tani.hata))
    print(f"Depo: {len(yollar)} dosya, {len(yollar)-red} kabul, {red} ret, "
          f"{bagimli} modül tanısı ayrıldı, {len(farklar)} fark.", file=sys.stderr)
    if farklar:
        raise ValueError(farklar)


def degisikler(tani, programlar, uzun):
    rast = random.Random(150)
    # Sözcük sınırlarını tarayıcı belirler. Metin ve çok karakterli
    # işleçler birer birimdir, bitişik iki sözcük kaynaşmaz.
    diziler = [[s for _, s in tani.tara(x)] for x in programlar if x]
    havuz = sorted({s for d in diziler for s in d})
    gorulen = set()
    for tur in ("sil", "ekle", "değiştir", "yinele"):
        hedef = 750 if uzun else 50
        for _ in range(hedef * 30):
            d = rast.choice(diziler).copy()
            i = rast.randrange(len(d))
            if tur == "sil":
                del d[i]
            elif tur == "ekle":
                d.insert(rast.randrange(len(d)+1), rast.choice(havuz))
            elif tur == "değiştir":
                if i+1 == len(d) or d[i] == d[i+1]:
                    continue
                d[i], d[i+1] = d[i+1], d[i]
            else:
                d.insert(i, d[i])
            x = " ".join(d)
            if x in gorulen:
                continue
            gorulen.add(x)
            yield tur, x
            hedef -= 1
            if not hedef:
                break
        if hedef:
            raise ValueError(f"Yetersiz değişik: {tur}")


def degistir(der, tani, programlar, uzun):
    say = Counter()
    farklar = []
    gruplar = Counter()
    for tur, x in degisikler(tani, programlar, uzun):
        red = der.dene(x)
        kabul = tani.tani(x)
        say[tur, not red] += 1
        if kabul == bool(red):
            # Yalnız varyantlar arasına bir virgül koymak tanıyıcının
            # kararını düzeltiyorsa C150-008. Diğer farkları gizleme.
            d = x.split()
            if not red and d[0] == "çeşit" and d[2:3] == ["{"] and any(
                    tani.tani(" ".join(d[:i] + [","] + d[i:]))
                    for i in range(4, len(d)-1) if d[i].isidentifier() and d[i-1] != ","
                    and d[:i].count("(") == d[:i].count(")")):
                gruplar["C150-008", tur] += 1
                print("C150-008", tur, x, file=sys.stderr)
            else:
                farklar.append((tur, x, sorted(red)))
    print("Değişikler (işlem, derleyici kabulü):", dict(say), "bilinen farklar:", dict(gruplar), file=sys.stderr)
    if farklar:
        raise ValueError(farklar)
