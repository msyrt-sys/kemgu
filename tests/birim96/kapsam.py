"""Korpusun kapsamını derleyiciden bağımsız say."""
from collections import Counter
from itertools import combinations

from uret import SAYI, SEKILLER, uret


def denetle():
    beklenen = {s for k in (1, 2) for s in combinations(SEKILLER, k)}
    say = Counter()
    boy = set()
    tekil = set()
    for i in range(SAYI):
        p = uret(i)
        if p != uret(i) or p == uret(i, 1):
            raise ValueError(f"Tohum ayrımı yok: {i}")
        if p.kaynak["ana"].count(p.once) != 1 or p.once == p.sonra:
            raise ValueError(f"Tek değişiklik değil: {i}")
        say[p.sekiller] += 1
        boy.add(len(p.kaynak))
        tekil.add(tuple(sorted(p.kaynak.items())))
    if set(say) != beklenen or min(say.values()) < 10 or boy != set(range(2, 7)):
        raise ValueError(f"Şekil/dosya eksiği: {beklenen - set(say)}, {boy}")
    if len(tekil) != SAYI or SAYI < 3000:
        raise ValueError(f"Tekil program sayısı: {len(tekil)}")
    print(f"{len(tekil)} program, {len(say)} tekli/ikili, 2–6 dosya")


if __name__ == "__main__":
    denetle()
