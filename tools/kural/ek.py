"""H3 çift kapatma ve H2 konum duyarlılığı. Hazır izler tekrar kullanılır."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import json
from random import Random

from yuzey import Deney, cikti, dil_denetle, sonuc


def ciftler(der, temel, durum, isci):
    # İki tekil ölçümde de ret korunmuş olmalı. En az biri bütün yüzeyde
    # gizli kalmış olmalı ve bu girdide de aynı satırda başka tanı olmalı.
    gizli = set()
    iz = defaultdict(list)
    for n, deneyler in durum.items():
        if "yakalandı" not in deneyler.values() and "gizli" in deneyler.values():
            gizli.add(n)
        for d, h in deneyler.items():
            if d.kip == "--checkdump" and temel[d] and h != "yakalandı":
                iz[d].append((n, h))
    aday = defaultdict(list)
    for d, ates in iz.items():
        for a, b in combinations(sorted(ates), 2):
            if any(n in gizli and h == "gizli" for n, h in (a, b)):
                aday[a[0], b[0]].append((d, a[1], b[1]))
    tohum = Random(95)
    secim = [(n, m, *tohum.choice(sorted(aday[n, m], key=lambda x: x[0].ad)))
             for n, m in tohum.sample(sorted(aday), 500)]

    def dene(s):
        n, m, d, h, k = s
        _, c, _ = d.kos(der, f",{n},{m},")
        yeni = tuple(tuple(x.split(b"\t")) for x in c.splitlines() if x != b"OK")
        durum = "kabul" if not yeni else ("aynı ret" if yeni == temel[d] else "farklı ret")
        return f"{n}\t{m}\t{d.ad}\t{h}\t{k}\t{durum}"

    with ThreadPoolExecutor(isci) as havuz:
        satir = list(havuz.map(dene, secim))
    print("Çift kapatma", dict(Counter(s.split("\t")[-1] for s in satir)))
    return "ilk\tikinci\tgirdi\ttek_1\ttek_2\tbirlikte\n" + "\n".join(satir) + "\n"


def konumlar(asli, der, temel, korpus, isci, dokumler):
    # Dökümü donduran, insan iletisini donduran ve yalnız satıra bakan
    # testlerin kendi karşılaştırmalarını uygula. Önce özgün sonucu doğrula.
    bek = defaultdict(dict)
    for satir in cikti.TABLO.read_text(encoding="utf-8").splitlines()[1:]:
        ad, kip, _, rc, ozet, _ = satir.split("\t")
        if kip in ("tanı", "insan"):
            bek[ad][kip] = (int(rc), ozet)
    for satir in sonuc.TABLO.read_text(encoding="utf-8").splitlines()[1:]:
        ad, _, kip, _, _, dizi, yapi = satir.split("\t")
        if kip in ("tanı", "modül", "ret") and dizi != "-":
            bek[ad]["sonuç"] = json.loads(dizi)
        elif yapi != "-" and isinstance(y := json.loads(yapi), dict) and "tanı" in y:
            bek[ad]["sonuç"] = y["tanı"]
    for ad, ornekler in dil_denetle.oku(dil_denetle.TANIM.read_text(encoding="utf-8")).items():
        for i, (o, s) in enumerate(ornekler):
            if s:
                bek[f"dil/{ad}-{i}"]["dil"] = f"{o.beklenen}\t{s}\t"
    for yol, karar, _ in korpus:
        bek[yol.as_posix()]["kural"] = [karar]

    def dene(d):
        def fark(eksen):
            rc, c, _ = d.kos(der, eksen) if eksen else dokumler[d]
            satirlar = c.decode("utf-8").splitlines()
            if eksen:
                konum = 1 if eksen == "satir" else 2
                kaymis = ["\t".join(str(int(v) + 1) if i == konum else v.decode()
                                    for i, v in enumerate(t)) for t in temel[d]]
                if kaymis != satirlar:
                    raise ValueError(f"Kaydırma yanlış {d.ad} {eksen}")
            kizan = set()
            for k, b in bek[d.ad].items():
                if k == "insan":
                    insan = Deney(d.ad, d.yol, "--check")
                    h, y, hata = insan.kos(der, eksen)
                    if not eksen and (h, y, hata) != insan.kos(asli):
                        raise ValueError(f"İleti eşitliği bozuk {d.ad}")
                    uyum = (h, cikti.ozet(y + hata)) == b
                elif k == "tanı":
                    uyum = (rc, cikti.ozet(c)) == b
                elif k == "sonuç":
                    uyum = [s.replace("\t", ":") for s in satirlar] == b
                elif k == "dil":
                    uyum = any(s.startswith(b) for s in satirlar)
                else:
                    uyum = satirlar == b
                if not uyum:
                    kizan.add(k)
            return kizan

        once = fark("")
        if once:
            raise ValueError(f"Konum tabanı uyuşmuyor {d.ad} {once}")
        return d.ad, fark("satir"), fark("sutun")

    isler = sorted((d for d in temel if d.kip == "--checkdump" and temel[d] and d.ad in bek),
                   key=lambda d: d.ad)
    if not isler:
        raise ValueError("Konum deneyi boş")
    with ThreadPoolExecutor(isci) as havuz:
        liste = list(havuz.map(dene, isler))
    for i, ad in [(1, "Satır"), (2, "Sütun")]:
        print(ad, sum(bool(s[i]) for s in liste), dict(Counter(k for s in liste for k in s[i])))
    satir = [f"{ad}\t{','.join(sorted(a)) or '-'}\t{','.join(sorted(b)) or '-'}" for ad, a, b in liste]
    return "girdi\tsatır\tsütun\n" + "\n".join(satir) + "\n"
