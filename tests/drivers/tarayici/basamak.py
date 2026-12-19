"""Önem, kaynak, özgüllük ve sıra ile son paragrafın 13 alanı."""
from itertools import product

for kipler in product(range(3), repeat=4):
    kaynak = []
    aday = [(0, 0, 0, 0, "black")]
    for i, (kip, renk) in enumerate(zip(kipler, ("red", "green", "blue", "navy"))):
        kat = (1, 2, 2, 3)[i]
        sec = "#x" if i == 0 else "p"
        deger = ("gecersiz", renk, renk+" ! IMPORTANT ")[kip]
        bildirim = f"color:{deger}"
        kaynak.append(f"{sec}{{{bildirim}}}" if i < 3 else bildirim)
        if kip:
            aday.append((kip, kat, 10000 if i == 0 else 1, i, renk))
    dis, a, b, satir = kaynak
    html = f"<style>{a}</style><style>{b}</style><p id=x style='{satir}'>"
    print(html, dis, f"block|{max(aday)[-1]}|transparent|16px|normal|normal|start|0|0|0|auto|normal|disc", sep="\t")
