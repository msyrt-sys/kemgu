from ortak import basla
import re


def ac(t):
    def cevir(m):
        kod = {"n": "\n", "t": "\t", "\\": "\\"}
        if m[1] not in kod:
            raise ValueError("kaçış")
        return kod[m[1]]
    return re.sub(r"\\(.?)", cevir, t)


def say(t, hata):
    if not re.fullmatch("[0-9]+", t) or int(t) > 16384:
        raise ValueError(hata)
    return int(t)


def isle(s):
    ilk, *sat = [a.removesuffix("\r") for a in s.removesuffix("\n").split("\n")]
    t = ac(ilk)
    pano = ""
    geri, ileri, cikti = [], [], []
    for i, komut in enumerate(sat, 1):
        try:
            ad, *g = komut.split("\t")
            g = [ac(a) for a in g]
            yeni = t
            match [ad, *g]:
                case ["geri"] | ["ileri"]:
                    kaynak, hedef = (geri, ileri) if ad == "geri" else (ileri, geri)
                    if not kaynak:
                        raise ValueError("geçmiş")
                    hedef.append(t)
                    t = kaynak.pop()
                    continue
                case ["bilgi"]:
                    cikti.append(f"{t.count(chr(10))+1} {len(t)} {len(t.encode())}")
                case ["satır", k]:
                    d = t.split("\n")
                    j = say(k, "satır")
                    if not 1 <= j <= len(d):
                        raise ValueError("satır")
                    cikti.append(d[j-1])
                case ["çevir"]:
                    yeni = "\n".join(a[::-1] for a in t.split("\n"))
                case ["temizle"]:
                    yeni = ""
                case ["ekle", k, _] | ["yapıştır", k]:
                    j = say(k, "konum")
                    if j > len(t):
                        raise ValueError("konum")
                    yeni = t[:j] + (pano if ad == "yapıştır" else g[1]) + t[j:]
                case ["sil" | "kes" | "kopyala", k, n]:
                    j = say(k, "aralık")
                    son = j + say(n, "aralık")
                    if son > len(t):
                        raise ValueError("aralık")
                    if ad != "sil":
                        pano = t[j:son]
                    if ad != "kopyala":
                        yeni = t[:j]+t[son:]
                case ["ara", x] | ["değiştir", x, _]:
                    if not x:
                        raise ValueError("boş")
                    if ad == "ara":
                        cikti.append(",".join(str(m.start()) for m in re.finditer(re.escape(x), t)) or "-")
                    else:
                        yeni = t.replace(x, g[1])
                case _:
                    raise ValueError("komut")
            if len(yeni.encode()) > 16384:
                raise ValueError("boy")
            if t != yeni:
                if len(geri) >= 512:
                    raise ValueError("geçmiş")
                ileri.clear()
                geri.append(t)
                t = yeni
        except ValueError as e:
            raise ValueError(f"{i} {e}")
        if sum(len(x.encode()) for x in cikti) > 262144:
            raise ValueError("çıktı")
    return "\n".join(cikti+[t])


yuk = "çay"*250 + "\ndeğiştir\tçay\tşeker\ngeri\nileri\nara\tşeker\nçevir"
vakalar = [
    ("çiğ\nsil\t1\t1\ngeri", "çiğ"), ("çığ\nbilgi", "1 3 6\nçığ"),
    ("😀a😀\nara\t😀\ndeğiştir\t😀\tö", "0,2\nöaö"),
    ("abc\nkes\t0\t2\nyapıştır\t1", "cab"),
    ("a\nsil\t0\t1\ngeri\nek le", "HATA 3 komut"),
    ("aaa\nara\taa\ndeğiştir\taa\tb", "0\nba"),
    ("a\\nbc\nsatır\t2\nçevir", "bc\na\ncb"),
    ("x\ntemizle\ngeri\nekle\t1\ty\nileri", "HATA 4 geçmiş"),
    ("a\nsil\t1\t1", "HATA 1 aralık"), ("x\nara\t", "HATA 1 boş"),
    ("x\nkopyala\t0\t1\nyapıştır\t1\ngeri\nileri", "xx"),
    ("\\q", "HATA kaçış"), ("", ""), (yuk, None)
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py duzen
if __name__ == "__main__":
    basla(isle)
