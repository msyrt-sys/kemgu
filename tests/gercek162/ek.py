"""Her program için ek bir örnek. Beklenenler KEMGU çalıştırılmadan hesaplanır."""

import json
import math
import textwrap
from datetime import date, timedelta
from fractions import Fraction
from itertools import accumulate, groupby


def dizi(degerler, ayirac=" "):
    return ayirac.join(map(str, degerler))


def ornekler():
    gun = date(2100, 2, 28)
    yarin = gun + timedelta(days=1)
    bakiye = list(accumulate([100, -50, 25, -76, 150]))
    kesir = Fraction(999999, 1000000) - Fraction(999998, 999999)
    sayilar = list(range(40, 0, -1))
    ad = 'İzmir "A"\\B'
    yazi = "incir süt çilek ve çay"
    dizi_metni = "a" * 100 + "bb" + "a" * 10
    metinler = ["İğde", "çay", "su"]
    satirlar = "".join(f"{i}:{s}\n" for i, s in enumerate(metinler, 1))
    yukler = [8, 5, 9, 1, 2, 7]
    kes = min(range(1, len(yukler)), key=lambda i: abs(sum(yukler[:i]) - sum(yukler[i:])))
    duvar = [9, 0, 1, 5, 2, 7, 0, 1, 4]
    su = [min(max(duvar[:i+1]), max(duvar[i:])) - x for i, x in enumerate(duvar)]
    yol = 99999
    # Küçük sabitlerde çıktı elle hesaplandı. Girdi ile çıktı sırayla verilir.
    return {
        "defter": ("100,-50,25,-76,150", dizi([bakiye[-1], min(bakiye), 3])),
        "takvim": ("2100,2,28", dizi([gun.timetuple().tm_yday, yarin.year, yarin.month, yarin.day])),
        # Sağdan ters birim matrisle çarpmak sütunları ters çevirir.
        "matris": ("3,1,2,3,4,5,6,7,8,9,0,0,1,0,1,0,1,0,0", "3 2 1 6 5 4 9 8 7"),
        "cizge": ("4,0,0,0,1,1,2,2,1,3,0", "0 1 2 -1"),
        "oncelik": (dizi(sayilar + [0] * len(sayilar), ","), dizi(sorted(sayilar))),
        "ifade": ("99*99*99*99+7*8", str(99**4 + 56)),
        "sanal": ("6,4,-2,-4,-1,7,-3", str((6 - 4) * 2 * 7)),
        "sirala": (dizi(sayilar * 3, ","), dizi(sorted(sayilar * 3))),
        "kesir": ("999999,1000000,-999998,999999", str(kesir)),
        "benzetim": ("0,3,0,3,0,3,0,3", "12 18 0"),
        "kutu": ("0,-9999,9999", dizi([2, -9999 * 10**9, 3, 9999 * 10**9])),
        "tarife": ("1,7,33", dizi([math.floor(24 * 0.67)] * 3)),
        "boru": ("-2,1,-3,4,-8,1,2,3", "4 -1 -3"),
        "isbol": ("0,1000", str(sum(x*x for x in range(1001)))),
        "rezervasyon": ("5,-2,3,-1,2", "0 5 3"),
        "sayac": ("I i İ ı", "ı:2 i:2"),
        "sarma": ("9 " + yazi, "/".join(textwrap.wrap(yazi, width=9))),
        "buyuk": ("9" * 511 + ",1", str(10**511)),
        "sikistir": (dizi_metni, "".join(f"{len(list(g))}{k}" for k, g in groupby(dizi_metni))),
        "donustur": (ad + ",4", json.dumps({"ad": ad, "puan": 4}, ensure_ascii=False, separators=(",", ":"))),
        "dosya": (",".join(metinler), f"{len(satirlar.encode())} " + satirlar.replace("\n", "/")),
        "depo": ("k:1,k:2,?k,-k,?k,k:3,?k", "2 yok 3"),
        "oyun": ("3,1,7,4,5", "birinci"),
        "parantez": ("{[()]}[]", "3 4"),
        "paylas": ("101/7", dizi([15] * 3 + [14] * 4)),
        "turnike": ("10,0,-1,1,0,0", "2 1 0"),
        "fark": ("saturday,sunday", "3"),
        "esleme": ("8589934593,1,08589934593,8589934593", "2 3"),
        "poligon": ("-1,-1,1,-1,1,1,-1,1", "8 sol"),
        "aralik": ("1,3,1,2,2,5,7,9,8,10", "2 7"),
        "bozukluk": ("14,1,7,10", "2 7 7"),
        "ses": ("2,3,-10,-10,-10", "-10 -10 -10"),
        "oda": ("30,30,1,15,-30,2", "1 2 15"),
        "denge": (dizi(yukler, ","), dizi([kes, sum(yukler[:kes]), sum(yukler[kes:])])),
        "yagmur": (dizi(duvar, ","), dizi([sum(su), max(su)])),
        "rota": (f"{yol},3", dizi([math.ceil(yol/50), math.ceil(yol/200), math.ceil(yol/500) + 3])),
        "agac": ("*" * 4 + "99*99**99*99***99*99**99*99", f"{9**16} 5"),
        "halka": ("1,2,3,4,5,6,7", "5:5 6:6 7:7"),
        "asansor": ("20,-1,-2,0,-1,-2", "0 40 kapalı"),
        "labirent": ("/".join(["." * 16] * 16), str(math.comb(30, 15))),
    }
