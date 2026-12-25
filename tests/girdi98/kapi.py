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


def satir_sonu(metin):
    # Komut satırının bütün tanı metni (kaynak satırı dahil) ve dil sunucusunun yayını.
    from oturum import paket
    p = subprocess.run([KEM, "--check", "-"], input=metin.encode(), capture_output=True, timeout=10)
    q = subprocess.run([KEM, "--lsp"], input=paket("initialize", {}, 1) + paket("textDocument/didOpen", dict(textDocument=dict(
        uri="file:///s.kem", text=metin, languageId="kemgu", version=1))), capture_output=True, timeout=10)
    return p.returncode, p.stderr.replace(b"\r\n", b"\n"), q.stdout


def nul(k):
    # C98-004: dört giriş yolu, tek tanı, ilk NUL'un yeri. Bozuk arayüzde kaynağa düşülür.
    from ileti import yanitlar
    from oturum import paket
    tam = "işlev f() { }\n".encode()
    ornek = {"sonda": (tam + b"\0 @", 2, 1), "basta": (b"\0" + tam, 1, 1), "tek": (b"\0", 1, 1),
             "yorum": (tam + b"// a\0b\n" + tam, 2, 5), "metin": (tam + 'işlev g() { yazdir("a\0b"); }'.encode(), 2, 23),
             "iki": (tam + b"\0\n\0", 2, 1), "uzun": (tam*5000 + b"\0", 5001, 1),
             "bom": (b"\xef\xbb\xbf" + tam + b"\0", 2, 1), "C0 80": (tam + b"// \xc0\x80", 2, 4)}
    with tempfile.TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        for ad, (veri, s, u) in ornek.items():
            rc, t = denetle(veri)
            esit("nul " + ad, (rc, [x[:3] for x in t], "NUL bayti" in t[0][3]), (1, [("L005", s, u)], True))
            (d / "a.kem").write_bytes(veri)
            for kip in ("--llvm", "--arayuz", "--bagimliliklar"):
                p = subprocess.run([KEM, kip, d / "a.kem"], capture_output=True, timeout=10)
                esit(f"nul {ad} {kip}", (p.returncode, p.stdout), (1, b""))
            with open(d / "a.kem", "rb") as f:
                p = subprocess.run([KEM, "--checkdump", "-"], stdin=f, capture_output=True, timeout=10)
            esit("nul girdi " + ad, p.stdout.decode(), f"L005\t{s}\t{u}\n")
        # Boyu bilinmeyen dosya (boru) eksiksiz okunur.
        p = subprocess.run(["sh", "-c", 'cat "$2" | "$1" --checkdump /dev/stdin', "sh", KEM, d / "a.kem"],
                           capture_output=True, timeout=10)
        esit("nul boru", p.stdout, b"L005\t2\t4\n")
        (d / "ana.kem").write_text("kullan mod;\nişlev main() -> tam32 { ver mod::iki98(); }\n", encoding="utf-8")
        mod = "genel işlev iki98() -> tam32 { ver 1; }\n".encode()
        ll = {}
        for ad, veri in (("saglam", mod), ("bozuk", mod + b"\0 @")):
            (d / "mod.kem").write_bytes(veri)
            p = subprocess.run([KEM, "--check", d / "ana.kem"], capture_output=True, timeout=10)
            q = subprocess.run([KEM, "--llvm", d / "ana.kem"], capture_output=True, timeout=10)
            ll[ad] = (p.returncode, p.stderr.count(b"hata[L005]"), b"mod.kem:2:1\n" in p.stderr, q.returncode, bool(q.stdout))
        esit("nul modül", ll, {"saglam": (0, 0, False, 0, True), "bozuk": (1, 1, True, 1, False)})
        # Arayüz: kaynağı NUL'lu, arayüzü sağlam → arayüz okunur; arayüz NUL'lu → kaynağa düşülür, kırpık imza kullanılmaz.
        (d / "mod.kem").write_bytes(mod)
        ay = subprocess.check_output([KEM, "--arayuz", d / "mod.kem"], timeout=10)
        esit("arayüz kaydı", b"tam32" in ay, True)
        (d / "ay").mkdir()
        for ad, icerik, kaynak, bek in (("sağlam", ay, mod + b"\0", 0), ("nul", ay + b"\0x", mod, 0), ("kayıtta nul", ay.replace(b"tam32", b"tam32\0", 1), mod, 0), ("ikisi", ay + b"\0x", mod + b"\0", 1)):
            (d / "ay" / "mod.kemi").write_bytes(icerik)
            (d / "mod.kem").write_bytes(kaynak)
            p = subprocess.run([KEM, "--llvm", "--arayuz-dizini", d / "ay", d / "ana.kem"], capture_output=True, timeout=10)
            esit("nul arayüz " + ad, (p.returncode, bool(p.stdout)), (bek, not bek))
    # Dil sunucusu: metin bellekten gelir (`\\u0000` ya da ham bayt).
    ac = paket("textDocument/didOpen", dict(textDocument=dict(uri="file:///n.kem", text="işlev f() { }\n\0 @", languageId="kemgu", version=1)))
    ham = ac.partition(b"\r\n\r\n")[2].replace(b"\\u0000", b"\0")
    for ad, ileti in (("kaçış", ac), ("ham", b"Content-Length: %d\r\n\r\n" % len(ham) + ham)):
        p = subprocess.run([KEM, "--lsp"], input=paket("initialize", dict(capabilities={}), 1) + ileti + paket("shutdown", no=9) + paket("exit"),
                           capture_output=True, timeout=10)
        esit("nul LSP " + ad, (p.returncode, p.stdout.count(b'"L005"'), p.stdout.count(b'"code"'),
                               b'"start":{"line":1,"character":0}' in p.stdout, b'"id":9' in p.stdout), (0, 1, 1, True, True))
    print("B ·", len(ornek), "NUL örneği, 5 kip, boru, modül, arayüz, dil sunucusu")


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
        esit(repr(ayrac), satir_sonu(duz.replace("\n", ayrac)), satir_sonu(duz))
    for ad, uret in boyut.DERIN.items():
        esit(ad, denetle(uret(16).encode()), (0, []))
    nul(k)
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
