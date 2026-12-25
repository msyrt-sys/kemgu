"""Kısa kapı. Açık kusur yalnız ölçülen belirti birebir aynıysa tanınır."""
import re
import subprocess
import tempfile
from pathlib import Path

from ortak import KEM, KORPUS, denetle


def esit(ad, gelen, beklenen):
    if gelen != beklenen:
        raise ValueError(f"{ad} beklenen {beklenen!r}, gelen {gelen!r}")


class Kayit:
    def __init__(self):
        self.acik = {}
        for satir in Path(__file__).with_name("acik.tsv").read_text(encoding="utf-8").splitlines():
            no, ad, deger = satir.split("\t")
            if ad in self.acik or not re.fullmatch(r"C98-[0-9]{3}", no) or not deger:
                raise ValueError(ad)
            self.acik[ad] = (no, deger)
        self.say = 0

    def dene(self, ad, belirti):
        self.say += 1
        kayit = self.acik.pop(ad, None)
        if kayit and belirti is None:
            raise ValueError(f"{kayit[0]} {ad} düzeldi, listeden çıkar")
        esit(ad, belirti, kayit[1] if kayit else None)

    def bitir(self):
        esit("ölçülmeyen kayıt", self.acik, {})
        print(f"GİRDİ98 OK · {self.say} kusur denetimi")


def yarim(k):
    satirlar = (KORPUS / "yarim.tsv").read_text(encoding="utf-8").splitlines()
    esit("A kapsam", len(satirlar), 7)
    for satir in satirlar:
        ad, kod, veri = satir.split("\t")
        rc, t = denetle(veri.replace("\\n", "\n").encode())
        esit(ad, (rc, t[0][0] if t else "OK"), (int(kod != "OK"), kod))
    rc, t = denetle("işlev f()->tam32{\n0;}".encode())
    esit("ver", (rc, t[0][0]), (1, "T047"))
    esit("ver adı", t[0][3].endswith(": f"), True)
    k.dene("ver-satiri", f"T047@{t[0][1]}" if t[0][1] < 2 else None)
    rc, t = denetle("işlev f(a:Dizi<>){ }".encode())
    esit("tip", (rc, t[0][0]), (1, "P318"))
    k.dene("bos-tip", "P318/" + t[0][3] if " " not in t[0][3] else None)
    rc, t = denetle("işlev f(){\nişlev g(){}".encode())
    esit("süslü", rc, 1)
    k.dene("suslu", ",".join(x[0] for x in t) if len(t) > 1 else None)
    print("A · 7 düzenleme ve 3 küçük örnek")


def kurtarma():
    # C98-003: tanıların tamamı ve yeri. Eksik ayraç bir tanıdır, sonraki bağımsız hata ayrıca görünür.
    satirlar = (KORPUS / "kurtarma.tsv").read_text(encoding="utf-8").splitlines()
    for satir in satirlar:
        ad, bek, veri = satir.split("\t")
        rc, t = denetle(veri.replace("\\n", "\n").encode())
        gelen = ",".join(f"{kod}:{s}:{u}" for kod, s, u, _ in t) or "OK"
        esit("kurtarma " + ad, (rc, gelen), (int(bek != "OK"), bek))
    print("A ·", len(satirlar), "kurtarma örneği")


def modul_taramasi(k):
    # C98-020: süre üssü yükle değişiyor. Kısa kapıda iki farklı ithali
    # çalıştır, geniş seride gözlenen önceki yolları tarama döngüsünü izle.
    with tempfile.TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        for ad in ("sol", "sag"):
            (d / (ad + ".kem")).write_text(f"genel işlev {ad}98() {{}}", encoding="utf-8")
        yol = d / "ana.kem"
        yol.write_text("kullan sol; kullan sag; işlev f() { sol::sol98(); sag::sag98(); }",
                       encoding="utf-8")
        subprocess.run([KEM, "--check", yol], stdout=subprocess.DEVNULL, check=True, timeout=10)
        liste = subprocess.check_output([KEM, "--bagimliliklar", yol], timeout=10)
        esit("iki ithal", sorted(x.split(b"\t")[0] for x in liste.splitlines()), [b"sag", b"sol"])
    kod = Path("selfhost/codegen.kem").read_text(encoding="utf-8")
    govde = kod.partition("işlev modul_yukle(")[2].partition("\nişlev ")[0]
    govde = re.sub(r"//[^\n]*|\s+", "", govde)
    tara = ("gn:tam32=dizi_boyut(p.kullan_gorulen)" in govde and
            "ikengi<gn{eğermetin_esit(dizi_al(p.kullan_gorulen,gi),modul_yol)" in govde)
    k.dene("modul-tarama", "önceki-yollar" if tara else None)


def boyut(k):
    import bayt
    import boyut
    for ad, veri in bayt.ornekler():
        rc, t = denetle(veri)
        if ad == "nul":
            k.dene(ad, "kabul" if rc == 0 else None)
            continue
        kod = "L005"
        if ad in ("turkce", "bom", "cr", "crlf", "sekme"):
            kod = "OK"
        elif ad in ("ayrim", "buyuk"):
            kod = "T002"
        esit(ad, (rc, t[0][0] if t else "OK"), (int(kod != "OK"), kod))
    for ayrac in ("\r", "\r\n"):
        _, t = denetle(("işlev f(){}" + ayrac + "@").encode())
        if ayrac == "\r":
            k.dene("cr-konum", str(t[0][1]) if t[0][1] != 2 else None)
        else:
            esit("CRLF", t[0][1], 2)
    # Satır sonu biçimi tanının yerini değiştirmez: yorum, blok yorum, kapanmamış metin, üç satır arası.
    duz = "// a\nişlev f() -> tam32 {\n/* b\n */ ver 0; // c\n}\nişlev g() { f(; }\nişlev h() { \"x\n}\n"
    bek = denetle(duz.encode())
    esit("LF tanıları", (bek[0], [x[1] for x in bek[1]][:2]), (1, [6, 7]))
    for ayrac in ("\r", "\r\n"):
        esit(repr(ayrac), denetle(duz.replace("\n", ayrac).encode()), bek)
    for ad, uret in boyut.DERIN.items():
        esit(ad, denetle(uret(16).encode()), (0, []))
    modul_taramasi(k)
    boyut.kisa(k)


if __name__ == "__main__":
    k = Kayit()
    yarim(k)
    kurtarma()
    boyut(k)
    import ileti
    import oturum
    ileti.dene(k)
    oturum.oturum(80)
    import komut
    komut.dene(k)
    k.bitir()
