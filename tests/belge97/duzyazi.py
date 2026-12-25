"""Ders metnindeki tanıları, panikleri ve stdlib örneklerinin sonuçlarını çalıştır."""
from pathlib import Path
import os
import re
import signal
import subprocess
import sys
import tempfile

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tools/belge"), str(KOK / "tests/stdlib")]
from ornek_denetle import Ornek, dene, oku as ornekler
from ortak import derle, kutuphane, oku

KITAP = Path("belgeler/kitap")
STDLIB = Path("belgeler/stdlib")
KOD = re.compile(r"\b[A-Z]+\d{3}[a-z]?\b")


def metin(no):
    yol, = KITAP.glob(f"{no:02d}-*.md")
    return yol, re.sub(r"```.*?```|<!--.*?-->", "", oku(yol), flags=re.S)


def dersler():
    ek = {
        14: {"T024": ["işlev main() { değişken i = 1; değişken i = 2; }"]},
        1: {"E004": ["işlev dar(x: tam64) -> " + t + " { ver x olarak " + t + "; }"
                      for t in ("tam8", "tam16")]},
        3: {"T050": ["çeşit Ifade { Sayi(tam32), Topla(Ifade) }"]},
        4: {"G001": ["işlev oku(p: *tam32) -> tam32 { ver p[0]; }"]},
        7: {"DRF007": ["işlev oku(k: gönderen<tam32>) -> tam32 { ver kanal_al(k); }",
                       "işlev yaz(k: alan<tam32>) { kanal_gönder(k, 17); }"]},
    }
    adet = 0
    for no in range(1, 16):
        yol, yazi = metin(no)
        ornek = ornekler(yol)
        # Açıklama ve kod etiketini birbirinden bağımsız oku. Etiketli bloklar
        # calistir_kitap içinde zaten çalışır. Burada metindeki ek iddiayı sına.
        ret = {o.beklenen for o in ornek if o.tur == "ret"}
        kodlar = set(KOD.findall(yazi))
        if kodlar - ret != set(ek.get(no, {})):
            raise ValueError(f"{yol}: açıklama ile tanılar farklı {kodlar-ret}")
        if no == 15 and re.findall(r"^## ([A-Z]+[0-9]{3}[a-z]?) ", yazi, re.M) != [o.beklenen for o in ornek if o.tur == "ret"]:
            raise ValueError("Ders 15 başlıkları ret sırasıyla farklı")
        if no == 1:
            ad, = re.findall(r"Son komut `([^`]+)` yazar", yazi)
            if ad + "\n" != ornek[0].cikti:
                raise ValueError("Ders 1 açıklamasındaki çıktı farklı")
        if no == 3:
            n, = re.findall(r"`değer\((\d+)\)` gelir", yazi)
            if n != ornek[2].cikti.splitlines()[-1]:
                raise ValueError("Ders 3 açıklamasındaki değer farklı")
        if no == 10:
            x, y, z = re.search(r"([−0-9]+) bölü (\d+) işleminin sonucu ([−0-9]+)", yazi).groups()
            bol = f"işlev main() -> tam32 {{ yazdir_tam({x} / {y}); ver 0; }}".replace("−", "-")
            with tempfile.TemporaryDirectory(dir="build") as td:
                ikili = derle(Path(td), bol)
                if subprocess.check_output([ikili], timeout=10).replace(b"\r\n", b"\n") != (z.replace("−", "-")+"\n").encode():
                    raise ValueError("Ders 10 bölüm farklı")
        if no == 2:
            toplam = re.findall(r"^\| \d+ \| [^|]+ \| (\d+) \|$", yazi, re.M)
            if toplam != ornek[0].cikti.splitlines():
                raise ValueError("Eşik tablosu ile program çıktısı farklı")
        for kod, kaynaklar in ek.get(no, {}).items():
            for s in kaynaklar:
                with tempfile.TemporaryDirectory(dir="build") as td:
                    dene(Ornek(str(yol), s, "ret", kod), "codegen", Path(td))
                adet += 1
    print(f"15 ders, {adet} ek tanı şekli")


def panikler():
    _, yazi = metin(10)
    if "Sıfıra tamsayı bölme panik üretir." not in yazi or (
            "sıfıra tamsayı bölme, geçersiz kaydırma ve sınır dışı indis panik üretir."
            not in oku(STDLIB / "README.md")):
        raise ValueError("Panik koşulları değişti")
    for kaynak, iz in [
            ("ver 11 / 0;", "sifira bolme"), ("ver 5 << 40;", "kaydirma miktari gecersiz"),
            ("değişken d: Dizi<tam32> = [1]; ver dizi_al(d, 1);", "dizi")]:
        with tempfile.TemporaryDirectory(dir="build") as td:
            ikili = derle(Path(td), "işlev main() -> tam32 { " + kaynak + " }")
            r = subprocess.run([ikili], cwd=td, capture_output=True, timeout=10)
            if r.returncode not in ((127, 0xC0000409) if os.name == "nt" else (-signal.SIGABRT,)) or (   # Windows: abort'un NTSTATUS'u, bash altında 127
                    b"PANIK" not in r.stderr or iz.encode() not in r.stderr):
                raise ValueError((kaynak, r.returncode, r.stderr))
    print("Panik: sıfıra bölme, kaydırma ve dizi sınırı")


# Yalnız sabit argümanlı tek çağrılar. Metni kabuk komutu olarak yorumlama.
SABIT = r'(?:"[^"\n]*"|[+-]?\d+|doğru|yanlış)'
DIZI = rf'\[{SABIT}(?:, *{SABIT})*\]'
ARG = rf'(?:{DIZI}|{SABIT})'
SATIR = re.compile(
    rf'^(?:ver |değişken \w+: \w+ = )?(\w+\({ARG}(?:, *{ARG})*\));?\s*//\s*'
    rf'(?:-> |\w+ = )?({SABIT}|hiç|değer\({SABIT}\)|{DIZI})(?:\s+\(.*\))?\s*$')


def kontrol(ifad, sonuc, no):
    hata = f"yazdir_tam({no}); ver 1;"
    if sonuc == "hiç":
        return f"eşleş {ifad} {{ hiç => {{ }} değer(x) => {{ {hata} }} }}"
    if sonuc.startswith("değer("):
        kosul = kontrol("x", sonuc[6:-1], no)
        return f"eşleş {ifad} {{ hiç => {{ {hata} }} değer(x) => {{ {kosul} }} }}"
    if sonuc.startswith("["):
        eleman = re.findall(SABIT, sonuc)
        tip = "metin" if eleman[0].startswith('"') else "tam32"
        satir = f"değişken d{no}: Dizi<{tip}> = {ifad};"
        satir += f" eğer dizi_boyut(d{no}) != {len(eleman)} {{ {hata} }}"
        return satir + " ".join(kontrol(f"dizi_al(d{no}, {i})", v, no) for i, v in enumerate(eleman))
    if sonuc.startswith('"'):
        return f"eğer değil metin_esit({ifad}, {sonuc}) {{ {hata} }}"
    return f"eğer {ifad} != {sonuc.lstrip('+')} {{ {hata} }}"


def kutuphaneler():
    toplam = 0
    alt_sinir = {"matematik": 31, "karsilastir": 24, "sayisal": 7,
                 "metin": 55, "dizi": 22, "opsiyonel": 2}
    for mod, adet in alt_sinir.items():
        yol = STDLIB / (mod + ".md")
        ham = kutuphane(mod)
        adlar = set(re.findall(r"^(?:genel )?işlev (\w+)", ham, re.M))
        kod = []
        for no, satir in enumerate(oku(yol).splitlines(), 1):
            m = SATIR.fullmatch(satir)
            if m:
                if m[1].split("(")[0] not in adlar:
                    raise ValueError(f"{yol}:{no} tanımsız çağrı {m[1]}")
                kod.append(kontrol(m[1], m[2], no))
        if len(kod) < adet:
            raise ValueError(f"{mod}: okunan örnek sayısı azaldı ({len(kod)} < {adet})")
        kaynak = ham + "\nişlev main() -> tam32 {\n" + "\n".join(kod) + "\nver 0;\n}\n"
        with tempfile.TemporaryDirectory(dir="build") as td:
            ikili = derle(Path(td), kaynak)
            r = subprocess.run([ikili], capture_output=True, timeout=15)
            if r.returncode or r.stdout or r.stderr:
                raise ValueError(f"{yol} örnek satırı: {r.stdout!r}, {r.stderr!r}, rc={r.returncode}")
        print(mod, len(kod), flush=True)
        toplam += len(kod)
    print(f"Standart kütüphane: {toplam} açıklamalı örnek")


def sonuclar():
    yazi = oku(STDLIB / "sonuc.md")
    bol, = re.findall(r"^işlev böl\(x: tam32\) -> sonuç<tam32, tam32> \{.*?^\}", yazi, re.M | re.S)
    ornekler = re.findall(
        r"^(?:değişken r: sonuç<tam32, tam32> = )?"
        r"((?:tamam_yap|hata_yap|basarili_mi|basarisiz_mi|ya_da|harita|harita_hata|bagla|"
        r"sonuc_to_opsiyonel|sonuc_hata_opsiyonel|opsiyonel_to_sonuc)\(.*?\));? +// (\S+)", yazi, re.M)
    if len(ornekler) != 21:
        raise ValueError(f"sonuc.md: yerleşik sonuç örneği sayısı {len(ornekler)}")
    kod = [kutuphane("sonuc"), bol, "işlev main() -> tam32 {"]
    for no, (ifade, sonuc) in enumerate(ornekler, 1):
        m = re.fullmatch(r"(tamam|hata)\((\d+)\)", sonuc)
        if m:
            ters = "hata" if m[1] == "tamam" else "tamam"
            kod.append(f"değişken r{no}: sonuç<tam32, tam32> = {ifade};")
            kod.append(f"eşleş r{no} {{ {m[1]}(x) => {{ eğer x != {m[2]} {{ ver {no}; }} }} "
                       f"{ters}(e) => {{ ver {no}; }} }}")
        else:
            kod.append(kontrol(ifade, sonuc, no))
    kod.append("ver 0; }")
    with tempfile.TemporaryDirectory(dir="build") as td:
        exe = derle(Path(td), "\n".join(kod))
        subprocess.run([exe], check=True, timeout=10)
    kaynak, = re.findall(r"^```kem\n(.*?)^```$", yazi, re.M | re.S)
    ilk, ikinci = re.search(r"ilk satıra `([^`]+)`, ikinci satıra `([^`]+)` yazar", yazi).groups()
    with tempfile.TemporaryDirectory(dir="build") as td:
        exe = derle(Path(td), kutuphane("sonuc") + "\n" + kaynak)
        cikti = subprocess.check_output([exe], timeout=10)
        if cikti.replace(b"\r\n", b"\n") != f"{ilk}\n{ikinci}\n".encode():
            raise ValueError(f"Metin hata tipi çıktısı farklı: {cikti}")
    print(f"sonuc: {len(ornekler)} örnek ve metin hata tipi")


def satirlar():
    yazi = oku(STDLIB / "dosya.md").split("### oku_satirlar\n", 1)[1].split("---", 1)[0]
    ornek, = re.findall(r"`(\[.*?\])` olur", yazi)
    hata1, hata2 = re.findall(r'`hata\("([^"]+)"\)`', yazi)
    kod = kutuphane("dosya") + f'''
işlev main() -> tam32 {{
    eşleş oku_satirlar("liste.txt") {{
        tamam(d) => {{ {kontrol("d", ornek, 1)} }}
        hata(e) => {{ ver 2; }}
    }}
    eşleş oku_satirlar("bos") {{
        tamam(d) => {{ eğer dizi_boyut(d)!=0 {{ ver 3; }} }}
        hata(e) => {{ ver 4; }}
    }}
    eşleş oku_satirlar("") {{
        hata(e) => {{ eğer değil metin_esit(e,"{hata1}") {{ ver 5; }} }}
        tamam(d) => {{ ver 6; }}
    }}
    eşleş oku_satirlar("yok") {{
        hata(e) => {{ eğer değil metin_esit(e,"{hata2}") {{ ver 7; }} }}
        tamam(d) => {{ ver 8; }}
    }}
    ver 0;
}}
'''
    with tempfile.TemporaryDirectory(dir="build") as td:
        w = Path(td)
        (w / "bos").touch()
        ikili = derle(w, kod)
        for son in (b"", b"\n", b"\r\n"):
            (w / "liste.txt").write_bytes(b"elma\r\n\narmut" + son)
            subprocess.run([ikili], check=True, cwd=w, timeout=10)
    print("Dosya: LF, CRLF, son ayraç, boş dosya, boş yol ve eksik dosya")


if __name__ == "__main__":
    satirlar()
    sonuclar()
    dersler()
    panikler()
    kutuphaneler()
