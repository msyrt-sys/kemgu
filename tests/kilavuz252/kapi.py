"""Okurun kodunu ve girdi tablosunu doğrudan Markdown'dan çalıştır."""
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile

from denetle import PROGRAMLAR, kaynaklar

sys.path.insert(0, "tools/belge")
from ornek_denetle import kaynaklari_yaz, oku

BELGE = Path("belgeler/kilavuz")
UZANTI = ".exe" if os.name == "nt" else ""
DERLEYICI = "build/kemgu" + UZANTI


def kontrol(kaynak):
    return subprocess.run([DERLEYICI, "--check", kaynak], encoding="utf-8",
                          capture_output=True, timeout=5)


def derle(kaynak, dizin):
    r = kontrol(kaynak)
    if r.returncode:
        raise ValueError(f"{kaynak} denetim {r.returncode} {r.stderr}")
    ir = dizin / (kaynak.stem + ".ll")
    ikili = dizin / (kaynak.stem + UZANTI)
    with ir.open("wb") as f:
        subprocess.run([DERLEYICI, "--llvm", kaynak], check=True, stdout=f, timeout=8)
    subprocess.run(["clang", ir, "build/kdl_runtime.o", "-pthread", "-lm", "-o", ikili],
                   check=True, timeout=10)
    return ikili


def calistir(ikili, arg, kod, cevap):
    r = subprocess.run([ikili, *arg], capture_output=True, timeout=4, stdin=subprocess.DEVNULL)
    veri = r.stdout.replace(b"\r\n", b"\n") if os.name == "nt" else r.stdout
    if (r.returncode, veri, r.stderr) != (kod, cevap.encode(), b""):
        raise ValueError(f"{ikili} {arg} beklenen {kod} {cevap!r}, "
                         f"gelen {r.returncode} {veri!r} {r.stderr[:300]!r}")
    return veri


def dersler(dizin):
    yol = BELGE / "README.md"
    metin = yol.read_text(encoding="utf-8")
    bolumler = re.split(r"^## (\d\d) · ", metin, flags=re.M)
    if bolumler[1::2] != [f"{i:02}" for i in range(1, 11)]:
        raise ValueError("Bölüm dizisi eksik")
    ornekler = oku(yol)
    if len(ornekler) != 20:
        raise ValueError("On çalışan, on reddedilen örnek bekleniyor")
    # Bir etiket değişince örnek sayım dışında kalmamalı.
    for p in BELGE.rglob("*.md"):
        s = p.read_text(encoding="utf-8")
        if re.search(r"^\s*~{3}|^\s*`{3}", s, re.M) and p != yol:
            raise ValueError(f"{p} denetlenmeyen blok")
    if re.search(r"^ *~~~", metin, re.M) or metin.count("```") != 80:
        raise ValueError("Beklenmeyen kod çiti")
    for i, bolum in enumerate(bolumler[2::2]):
        iyi, kotu = ornekler[2*i:2*i+2]
        if (re.findall(r"^ *```(.+)$", bolum, re.M) != ["kemgu", "cikti", "kemgu", "tani"]
                or (iyi.tur, iyi.beklenen, kotu.tur) != ("kos", "0", "ret")):
            raise ValueError(f"{iyi.yer} örnek sırası")
        d = dizin / str(i + 1)
        d.mkdir()
        ikili = derle(kaynaklari_yaz(iyi.kaynak, d), d)
        calistir(ikili, [], 0, iyi.cikti)
        if i == 8:
            okuyucu = ikili
        # İkinci örnek, birincinin kardeş modülünü yanlışlıkla kullanmasın.
        ret = d / "ret"
        ret.mkdir()
        r = kontrol(kaynaklari_yaz(kotu.kaynak, ret))
        beklenen = bolum.split("```tani\n")[1].split("```")[0].splitlines()
        gelen = re.findall(r"^hata\[.+$", r.stderr, re.M)
        if (r.returncode != 1 or not gelen or gelen != beklenen
                or not gelen[0].startswith(f"hata[{kotu.beklenen}]:")):
            raise ValueError(f"{kotu.yer} beklenen {beklenen}, gelen {r.returncode} {r.stderr}")
    print("10 bölüm, 10 çıktı ve 10 ret doğrulandı")
    return okuyucu


def tablo():
    satirlar = (BELGE / "uygulamalar.md").read_text(encoding="utf-8").splitlines()
    desen = (r"\| \[(\w+)\]\(\.\./\.\./ornekler/kilavuz/\1\.kem\) \| [^|]+"
             r"\| `'([^`]+)'` \| `([^`]+)` \| `'([^`]+)'` \| `([^`]+)` \|")
    kayit = {}
    for s in satirlar:
        if s.startswith("| ["):
            m = re.fullmatch(desen, s)
            if not m or m[1] in kayit:
                raise ValueError(f"Bozuk veya yinelenen satır {s}")
            kayit[m[1]] = [(m[2], 0, m[3]), (m[4], 1, m[5])]
    if list(kayit) != PROGRAMLAR:
        raise ValueError(f"Uygulama sırası {list(kayit)}")
    return kayit


# Beklentiler için Python hesabı: (0+4)//5, 2*6, "F-"+str(1).
IKINCI = {
    "tepsi": [("0", 0, "0")],
    "kasa": [("+2", 0, "12"), ("+0", 1, "geçersiz")],
    "fis": [("0", 0, "iptal"), ("1", 0, "F-1")],
}
# Python karşılıkları: (0+7)//8, 120//1, min(2, 1, 3).
UCUNCU = {
    "mutfak": [("0", 0, "0")],
    "pay": [("1", 0, "120")],
    "teklif": [("2,1,3", 0, "1")],
}
ILETILER = ("a", "çay", "ıhlamur", "123456789")


def sinamalar(tur=3):
    kayit = tablo()
    for tur_ekleri in (IKINCI, UCUNCU)[:tur-1]:
        for ad, ek in tur_ekleri.items():
            kayit[ad].extend(ek)
    return kayit


def aktar(ham):
    # Bağlantı başına tek kısa ileti. Okuma sınırı UTF-8 harfini de bölebilir.
    with socket.socket() as sunucu:
        sunucu.settimeout(3)
        sunucu.bind(("127.0.0.1", 0))
        sunucu.listen(1)
        with socket.create_connection(sunucu.getsockname(), timeout=3) as yazan:
            yazan.sendall(ham)
            yazan.shutdown(socket.SHUT_WR)
            with sunucu.accept()[0] as okuyan:
                okuyan.settimeout(3)
                return b"".join(iter(lambda: okuyan.recv(1), b""))


def ag(okuyucu, yazici, dizin):
    yol = dizin / "ileti"
    for s in ILETILER:
        ham = f"{len(s.encode())}:{s}"
        veri = calistir(yazici, [s], 0, ham + "\n")
        yol.write_bytes(aktar(veri[:-1]))
        calistir(okuyucu, [yol], 0, s + "\n")
    for ham, neden in [(b"", "başlık"), (b"0?", "başlık"), (b"3:ab", "uzunluk"),
                       (b"1:ab", "uzunluk"), (b"0:", "uzunluk"),
                       (b"1:a\x00b", "uzunluk"), (b"1:\n", "uzunluk"),
                       (b"1:\r", "uzunluk")]:
        yol.write_bytes(aktar(ham))
        calistir(okuyucu, [yol], 1, neden + "\n")
    calistir(okuyucu, [dizin / "yok"], 1, "okunamadı\n")
    print("127.0.0.1 üzerinden 12 TCP aktarımı ve eksik dosya doğrulandı")


def komut_satiri(ikili, ad):
    # Python ile ord("\n") = 10, ord("\r") = 13. Her yanıt tek satır olmalı.
    hata = "kişi sayısı" if ad == "pay" else "geçersiz"
    for arg in ([], [""], ["x", "y"], ["a\nb"], ["a\rb"]):
        calistir(ikili, arg, 1, hata + "\n")


def dene():
    with tempfile.TemporaryDirectory(dir="build", prefix="kilavuz252-") as td:
        d = Path(td)
        okuyucu = dersler(d)
        yollar = kaynaklar()
        kayit = sinamalar()
        for ad, ornekler in kayit.items():
            ikili = derle(yollar[ad], d)
            komut_satiri(ikili, ad)
            for s, kod, beklenen in ornekler:
                calistir(ikili, [s], kod, beklenen + "\n")
            if ad == "duyuru":
                ag(okuyucu, ikili, d)
        print(f"12 uygulama, {sum(map(len, kayit.values()))} girdi ve 60 komut satırı reddi geçti")


if __name__ == "__main__":
    dene()
