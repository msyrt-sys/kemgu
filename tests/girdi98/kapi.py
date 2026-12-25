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
    k.dene("ver-satiri", f"T047@{t[0][1]}" if t[0][1] < 2 else None)
    rc, t = denetle("işlev f(a:Dizi<>){ }".encode())
    esit("tip", (rc, t[0][0]), (1, "P318"))
    k.dene("bos-tip", "P318/" + t[0][3] if " " not in t[0][3] else None)
    rc, t = denetle("işlev f(){\nişlev g(){}".encode())
    esit("süslü", rc, 1)
    k.dene("suslu", ",".join(x[0] for x in t) if len(t) > 1 else None)
    print("A · 7 düzenleme ve 3 küçük örnek")


def modul_taramasi(k):
    # C98-020: n → 4n modülde CPU süresi. Modül başına yük (dosya, ayrıştırma) sabit; önceki yolları ya da bölge bloklarını
    # sırayla gezmek karesel paydır.
    import olcek
    with tempfile.TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        for i in range(8000):
            (d / f"m{i}.kem").write_text(f"genel işlev d{i}() {{}}\n", encoding="utf-8")
        yollar = [d / "a.kem", d / "b.kem"]
        for y, n in zip(yollar, (2000, 8000)):
            y.write_text("".join(f"kullan m{i};\n" for i in range(n)) + "işlev f() {}\n", encoding="utf-8")
        liste = subprocess.check_output([KEM, "--bagimliliklar", yollar[0]], timeout=60)
        esit("ithal sayısı", len(set(liste.splitlines())), 2000)
        oran, en = olcek.oran(KEM, "--check", yollar)
        print(f"B · modül 2000→8000 {en[0]:.3f}→{en[1]:.3f} sn, {oran:.1f} kat", flush=True)
        k.dene("modul-tarama", "süre" if oran >= olcek.ESIK else None)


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
    for ad, uret in boyut.DERIN.items():
        esit(ad, denetle(uret(16).encode()), (0, []))
    modul_taramasi(k)
    boyut.kisa(k)
    import olcek
    olcek.kisa(k)


if __name__ == "__main__":
    k = Kayit()
    yarim(k)
    boyut(k)
    import ileti
    import oturum
    ileti.dene(k)
    oturum.oturum(80)
    import komut
    komut.dene(k)
    k.bitir()
