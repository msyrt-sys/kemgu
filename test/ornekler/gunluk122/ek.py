"""Ek havuz için tekrarlanabilir küçük girdiler. Beklentiler yine Python'dan."""
import itertools
import random
import string

import kahin as k


def üret():
    r = random.Random(122)
    for n in range(1, 25):
        def dizi(alt, üst):
            return [r.randint(alt, üst) for _ in range(n)]

        def kelime(alfabe):
            return "".join(r.choices(alfabe, k=n))

        yield "hesap", k.hesap, f"{n}*(12-3)/5+{n}*7"
        yield "ini", k.ini, f"[çay]|fiyat={n}|ürün=Iğdır, sıcak"
        yield "sar", k.sar, f"{n}|bir iki üç İstanbul"
        yield "sayac", k.sayaç, kelime(" aaabaş,çğı-")
        yield "takvim", k.takvim, f"{1899+n*4},{n%12+1},28"
        yield "defter", k.defter, k.liste([2**33+n]+dizi(-9999, 9999))
        yield "stok", k.stok, f"1,{n},17,1,1,21,1,-{n},19"
        yield "plan", k.plan, k.liste(itertools.chain.from_iterable(zip(dizi(0, 3), dizi(1, 99))))
        yield "rota", k.rota, f"3,0,2,0,1,{n},1,2,4,0,2,17"
        yield "sudoku", k.sudoku, "".join(r.choice([x, "0"]) for x in "1234341221434321")
        yield "satranc", k.satranç, f"{r.choice('NBRQK')},{r.choice('abcdefgh')}{n%8+1}"
        yield "yasam", k.yaşam, f"{n}|"+"/".join(kelime("01") for _ in range(5))
        yield "matris", k.matris, f"2,1,{n},1,1,{n+1},0"
        yield "buyuk", k.büyük, f"-{n**n}*{n+123}"
        yield "kesir", k.kesir, f"1,{n},-1,{n+1},2,3"
        yield "huffman", k.huffman, kelime("abcİÖ")
        yield "lz", k.lz, kelime("aaaba")
        yield "turnike", k.turnike, kelime("PGAT")
        yield "kuyruk", k.kuyruk, ",".join(f"{i//3},{t}" for i, t in enumerate(dizi(1, 10)))
        yield "sanal", k.sanal, f"it {n} it 3 çıkar kopya çarp"
        yield "desen", k.desen, "a?b.*a|"+kelime("ab")
        yield "sablon", k.şablon, "{x}"*n+"|x=İ"
        yield "duz", k.düz, str(n)+". **"+kelime(string.ascii_letters)+"**"
        yield "pgm", k.pgm, f"P2 {n} 1 255 "+k.satır(dizi(0, 255))
        yield "ses", k.ses, k.liste([r.randint(0, 800)]+dizi(-32768, 32767))
        yield "rapor", k.rapor, k.liste(dizi(-1000, 1000))
        yield "havuz", k.havuz, k.liste(dizi(1, 3000))
        yield "kap", k.kap, k.liste([n//2+1]+dizi(-2**50, 2**50))
        yield "ciz", k.çiz, f"{r.choice('KÜ')},{n}"
        yield "csv", k.dönüştür, f'ad,ürün|"{n},a","Çay"'
