"""Beklenti hesabı: python3 -B tools/belge/sayi129.py (modüler aritmetik)."""
from ornek129 import Ornek, ana, cift


def sayi():
    yield Ornek("yalin-kaydirma", "CAL.1.7", ana(
        "değişken a: tam8 = 1;\ndeğişken n: tam64 = 256;\nyazdir_tam((a << n) olarak tam32);"),
        hata="PANIK: kaydirma miktari gecersiz\n", kip=(0,2))
    yield Ornek("yalin-kaydirma-ret", "CAL.1.7", ana(
        "değişken a: tam8 = 1;\nyazdir_tam((a << 256) olarak tam32);"), ret="T043:3")
    for bit in (8, 16, 32, 64):
        for isaret in (True, False):
            tip = ("tam" if isaret else "dtam") + str(bit)
            alt = -(1 << (bit-1)) if isaret else 0
            ust = (1 << (bit-isaret)) - 1
            yaz = "yazdir_tam64" if isaret else "yazdir_isaretsiz_tam64"
            genis = "tam64" if isaret else "dtam64"
            # Bölme ve kalan sıfıra doğru, sağ kaydırma işaret genişleterek.
            def sar(n):
                return (n-alt) % (1 << bit) + alt

            islemler = [
                ("a", alt), ("b", ust), ("z", 0), ("b+1", alt), ("a-1", ust),
                ("b*2", sar(2*ust)), ("z-1", sar(-1)), ("b/2", ust//2),
                ("b%2", ust%2), ("birim << son", sar(1 << (bit-1))),
                ("b >> son", ust >> (bit-1)), ("b << z", ust), ("b & birim", 1),
                ("~z", sar(-1)), ("birim ^ b", ust ^ 1), ("z | b", ust),
                ("1 << birim", 2)]
            if isaret:
                islemler += [("a >> son", -1), ("(z-7)/2", -3), ("(z-7)%2", -1)]
            bas = f"""değişken a: {tip} = {alt};
değişken b: {tip} = {ust};
değişken z: {tip} = 0;
değişken birim: {tip} = 1;
değişken son: dtam64 = {bit-1};
"""
            kod = bas + "\n".join(f"{yaz}(({ifade}) olarak {genis});" for ifade, _ in islemler)
            bek = "".join(f"{n}\n" for _, n in islemler)
            yield Ornek(tip, "TIP.2.1.7.9 TIP.3.4 CAL.1.1.2.3.6.7.8", ana(kod), bek, kip=(0,2))
            for ad, sinir, dis in [("alt", alt, alt-1), ("ust", ust, ust+1)]:
                yield from cift(tip + "-" + ad, "TIP.2.8",
                    ana(f"değişken x: {tip} = {sinir}; {yaz}(x olarak {genis});"),
                    f"= {sinir};", f"= {dis};", "T043", f"{sinir}\n", kip=(0,2))
            # Tek LLVM modülü, bağımsız süreçler. 256, miktar daraltılırsa sıfıra döner.
            kod = bas + "değişken i = metin_tam(arg_al(1));\n"
            turlar = []
            for j, ifade in enumerate(["b/z", "b%z", f"b << {bit}", "b >> ((-1) olarak tam32)", "b << (256 olarak tam32)"]):
                kod += f"eğer i == {j} {{ {yaz}(({ifade}) olarak {genis}); }}\n"
                ileti = "sifira bolme" if j < 2 else "kaydirma miktari gecersiz"
                turlar.append(((str(j),), "", f"PANIK: {ileti}\n"))
            yield Ornek(tip + "-panik", "CAL.1.4.5.7", ana(kod), kip=(0,2), turlar=tuple(turlar))
    yield from cift("genislik", "TIP.3.1", ana("""değişken n: tam8 = -3;
değişken x: tam32 = n olarak tam32; yazdir_tam(x);"""), "n olarak tam32", "n", "T001", "-3\n", kip=(0,2))
    for bit, us in [(32,39), (64,309)]:
        tip = f"kesirli{bit}"
        yield from cift(tip, "TIP.2.2.3.7.10 TIP.3.8.11.12", ana(f"""değişken z: {tip} = 1e-500;
değişken a: {tip} = 1.5 + 2.25;
değişken n = z/z;
değişken b: mantıksal = doğru;
eğer n == n veya n < z veya n >= z veya n <= z veya n > z {{ b = yanlış; }}
eğer b ve n != n ve 1.0/(-z) < z {{ yazdir_tam(a olarak tam32); }}
yazdir_tam(n olarak tam32);"""), "1e-500", f"1e{us}", "T043", "3\n0\n", kip=(0,2))


if __name__ == "__main__":
    for o in sayi():
        print(o.ad, o.ret or o.turlar or o.cikti)
