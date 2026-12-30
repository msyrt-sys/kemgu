"""İlk proje zincirini yalnız yerel Linux arşivi ve sistem araçlarıyla sına."""
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from time import monotonic, time_ns

KOK = Path(__file__).resolve().parents[2]
PAKET = f"kemgu-ilk-1.0.0-aday1-{platform.machine()}-linux"


def dogrula(kosul, neden):
    if not kosul:
        raise ValueError(neden)


class Oturum:
    def __init__(self, oda):
        self.oda = oda
        ev = oda / "Boş ev"
        ev.mkdir()
        self.ortam = dict(HOME=str(ev), TMPDIR=str(oda), PATH=os.defpath, LC_ALL="C.UTF-8")
        subprocess.run(["clang", KOK / "tests/surum143/yalit.c", "-o", oda / "yalit"], check=True)
        ret = self.kos("cat", KOK / "Makefile")
        dogrula(ret.returncode == 1 and not ret.stdout and "Permission denied" in ret.stderr,
                "Depo okuması engellenmedi")

    def kos(self, *komut):
        return subprocess.run(["./yalit", *komut], cwd=self.oda, env=self.ortam,
                              stdin=subprocess.DEVNULL, capture_output=True,
                              encoding="utf-8", timeout=12)

    def adim(self, komut, beklenen=""):
        bas = monotonic()
        r = self.kos("/bin/sh", "-ec", komut)
        ms = (monotonic() - bas) * 1000
        print(f"{ms:8.2f} ms · {komut.splitlines()[0]} · rc={r.returncode} "
              f"· {r.stdout.rstrip() or 'sessiz'}", flush=True)
        dogrula((r.returncode, r.stdout, r.stderr) == (0, beklenen, ""), (komut, r))
        return r.stdout


def ilk(oturum):
    oturum.adim('cp -R "$(dirname "$(readlink -f "$(command -v kemgu)")")/ornekler/proje" hesap')
    oturum.adim("kemgu derle hesap/ana.kem -o hesap/program")
    # python3 -c 'print(*(2*n - 2*n//10 for n in (15,20)))'
    oturum.adim("./hesap/program", "27\n36\n")
    oturum.adim("""cat > hesap/sina.kem <<'KEM'
kullan tutar::{toplam};
işlev main() -> tam32 {
    eğer toplam(15, 2) != 27 { ver 1; }
    yazdir_metin("İndirim geçti");
    ver 0;
}
KEM""")
    oturum.adim("kemgu calistir hesap/sina.kem", "İndirim geçti\n")
    oturum.adim("""grep '^genel işlev ' hesap/tutar.kem > hesap/API.md""")
    dogrula((oturum.oda / "hesap/API.md").read_text(encoding="utf-8") ==
            "genel işlev toplam(fiyat: tam32, adet: tam32) -> tam32 {\n", "Genel imza")


def komutlar(metin):
    # Her belge satırı yeni kabukta çalışır. Alıntılı çok satırlı
    # kaynaklar kapatma satırına kadar tek komutun parçasıdır.
    bloklar = re.findall(r"^```shell\n(.*?)^```$", metin, re.M | re.S)
    dogrula(metin.count("```") == len(bloklar) * 2 and "~~~" not in metin,
            "Her komut shell bloğunda olmalı")
    for blok in bloklar:
        satirlar = iter(blok.splitlines())
        for satir in satirlar:
            son = re.search(r"<<'(\w+)'$", satir)
            if son:
                for ek in satirlar:
                    satir += "\n" + ek
                    if ek == son[1]:
                        break
                else:
                    raise ValueError("Kaynak bloğu kapanmadı")
            yield satir


KOLI = ("# Koli sayısı\n"
        "koli_say(adet) 0 ile 999999 ürün için gereken altılı koli sayısını verir.\n")
FIYAT = ("# Gönderi ücreti\n"
         "ucret(sayi) 0 ile 166667 koli için 5 lira taban ve koli başına 7 lira alır.\n")


def paylasim(oturum):
    dizin = oturum.oda / "sevkiyat"
    uyeler = {"ana.kem", "sina.kem", "koli.kem", "fiyat.kem", "Makefile", "API.md"}
    with tarfile.open(oturum.oda / "sevkiyat.tar.gz") as paket:
        adlar = paket.getnames()
        dogrula(set(adlar) == uyeler and len(adlar) == len(uyeler), adlar)
        for uye in paket:
            dogrula(uye.isfile() and paket.extractfile(uye).read() ==
                    (dizin / uye.name).read_bytes(), uye.name)


def projeler(oturum):
    # python3 -c 'from math import ceil; print(ceil(17/6),5+2*7,5+7*ceil(19/6))'
    beklenen = {
        "tar -xzf sevkiyat.tar.gz -C alici": "",
        "kemgu surum": "1.0.0-aday1\n",
        "(cd alici && make -s -B program sina API.md)": "Sevkiyat geçti\n",
        "./alici/program": "33\n",
        "cat alici/API.md": KOLI + FIYAT,
        "(cd alici && make -s program sina API.md)": "Sevkiyat geçti\n",
        "(cd alici && ./program)": "26\n",
        "./arac/program 17": "3\n",
        "./kitaplik/program": "19\n",
        "./sevkiyat/program": "33\n",
        "(cd arac && make -s sina)": "Koli geçti\n",
        "(cd kitaplik && make -s sina)": "Fiyat geçti\n",
        "(cd sevkiyat && make -s sina)": "Sevkiyat geçti\n",
        "cat arac/API.md": KOLI,
        "cat kitaplik/API.md": FIYAT,
        "cat sevkiyat/API.md": KOLI + FIYAT,
    }
    metin = (KOK / "belgeler/Ilk_Proje.md").read_text(encoding="utf-8")
    adimlar = list(komutlar(metin))
    dogrula(len(adimlar) == 48, f"Kılavuzda {len(adimlar)} komut")
    for komut in adimlar:
        if komut.startswith("export "):
            # Bir sonraki kabuğa sayfadaki gerçek PATH değerini geçir.
            yol = oturum.ortam["HOME"] + "/.local/kemgu:" + os.defpath
            cikti = oturum.adim(komut + '\nprintenv PATH', yol + "\n")
            oturum.ortam["PATH"] = cikti.rstrip("\n")
        else:
            if komut.startswith("tar -xzf sevkiyat"):
                paylasim(oturum)
            oturum.adim(komut, beklenen.pop(komut, ""))
    dogrula(not beklenen, f"Eksik adımlar {list(beklenen)}")
    print(f"Kılavuz {len(adimlar)} komut · paylaşım 6 dosya")


def yanlis(oturum):
    bas = monotonic()
    sayi = 0
    for args in [(), ("",), ("-1",), ("12a",), ("1000000",), ("1", "2"), ("3\n",)]:
        r = oturum.kos("./arac/program", *args)
        dogrula((r.returncode, r.stdout, r.stderr) ==
                (1, "Bir ile altı basamak arasında bir doğal sayı ver.\n", ""), r)
        sayi += 1

    kaynak = oturum.oda / "arac/ana.kem"
    once = kaynak.read_bytes()
    for args, ileti in [
        (["denetle", "eksik.kem"], f"Kaynak bulunamadı: {oturum.oda}/eksik.kem"),
        (["derle", "arac/ana.kem"], "Kullanım: kemgu "),
        (["derle", "arac/ana.kem", "-o", "arac/ana.kem"],
         "Çıktı, kaynak dosyası veya simgesel bağ olamaz."),
        (["derle", "arac/ana.kem", "-o", "arac"],
         "Çıktı bir dizin olamaz. -o ile bir dosya adı verin."),
    ]:
        r = oturum.kos("kemgu", *args)
        dogrula(r.returncode == 1 and not r.stdout and r.stderr.startswith(ileti)
                and len(r.stderr.splitlines()) == 1 and kaynak.read_bytes() == once, r)
        sayi += 1

    # Derleme başarısızsa önceki çalışan ürün olduğu gibi kalmalı.
    yol = oturum.oda / "hesap/yanlis.kem"
    program = oturum.oda / "hesap/program"
    once = program.read_bytes()
    for kod, metin, satir, sutun in [
        ("T040", "kullan kayip;\nişlev main() -> tam32 { ver 0; }", 1, 1),
        ("T041", "kullan tutar;\nişlev main() -> tam32 { ver tutar::indirim(30); }", 2, 35),
        ("T002", "işlev main() -> tam32 { ver yok; }", 1, 30),
        ("T020", 'işlev main() -> tam32 { ver "aa"; }', 1, 26),
    ]:
        yol.write_text(metin + "\n", encoding="utf-8", newline="")
        r = oturum.kos("kemgu", "denetle", yol)
        dogrula(r.returncode == 1 and r.stdout == f"HATA: {yol} — toplam 1 hata.\n"
                and re.findall(r"^hata\[(\w+)\]:", r.stderr, re.M) == [kod]
                and f"  --> {yol}:{satir}:{sutun}\n" in r.stderr, r)
        r = oturum.kos("kemgu", "derle", yol, "-o", program)
        tani = f"{kod} {satir} {sutun}\n"
        # C280-001 düzelince tek satır da geçerli.
        dogrula(r.returncode == 1 and not r.stdout and
                (r.stderr == tani or (kod == "T040" and r.stderr == tani * 2))
                and program.read_bytes() == once, r)
        print("Ret", repr(r.stderr))
        sayi += 1
    dogrula(sayi == 15, sayi)
    oturum.adim("./hesap/program", "27\n36\n")
    print(f"Yanlış kullanım {sayi}/15 · {monotonic()-bas:.2f} sn")


def sinirlar(oturum):
    # Koli hesabına geçmeden önce argümanın gerçekten çözüldüğünü de sına.
    for sayi in ("0", "1", "6", "000007", "999999"):
        beklenen = -(-int(sayi) // 6)
        oturum.adim(f"./arac/program {sayi}", f"{beklenen}\n")


def artimli(oturum):
    # Her deney aynı başarıyla derlenmiş projeden başlar. GNU make
    # izini say, ayrıca yenilenmeyen ürünlerin verisini ve zamanını koru.
    tumu = {"program", "sinama", "API.md"}

    def urunler(dizin):
        yollar = [dizin / ad for ad in tumu]
        return {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in yollar}

    # python3 -c 'import math; print(5+7*math.ceil(18/6),6+7*math.ceil(19/6),5+7*math.ceil(19/7))'
    for ad, eski, yeni, hedefler, sonuc in [
        ("değişmedi", "", "", set(), 33),
        ("ana.kem", "koli_say(19)", "koli_say(18)", {"program"}, 26),
        ("sina.kem", "Sevkiyat geçti", "İkinci sınama", {"sinama"}, 33),
        ("fiyat.kem", "5 + sayi", "6 + sayi", tumu, 34),
        ("koli.kem", "(adet + 5) / 6", "(adet + 6) / 7", tumu, 26),
    ]:
        dizin = oturum.oda / ("tek " + ad)
        shutil.copytree(oturum.oda / "sevkiyat", dizin)
        eski_zaman = time_ns() - 2_000_000_000
        for yol in dizin.iterdir():
            t = eski_zaman + (1_000_000_000 if yol.name in tumu else 0)
            os.utime(yol, ns=(t, t))
        once = urunler(dizin)
        if eski:
            degistir(dizin / ad, eski, yeni)
        belge = KOLI + FIYAT
        if ad == "koli.kem":
            degistir(dizin / ad, "altılı", "yedili")
            belge = belge.replace("altılı", "yedili")
        if ad == "fiyat.kem":
            degistir(dizin / ad, "5 lira", "6 lira")
            belge = belge.replace("5 lira", "6 lira")
        bas = monotonic()
        r = oturum.kos("make", "--trace", "-C", dizin, "program", "sinama", "API.md")
        ms = (monotonic() - bas) * 1000
        sonra = urunler(dizin)
        yeniler = {k for k, v in sonra.items() if v != once[k]}
        dogrula(sonra["API.md"][1] == belge.encode("utf-8"), f"Bayat belge {ad}")
        derlemeler = re.findall(r"^kemgu derle .* -o (\w+)$", r.stdout, re.M)
        dogrula(not r.returncode and not r.stderr and yeniler == hedefler
                and sorted(derlemeler) == sorted(hedefler - {"API.md"}), (ad, yeniler, r))
        program = oturum.kos(dizin / "program")
        dogrula((program.returncode, program.stdout, program.stderr) ==
                (0, f"{sonuc}\n", ""), program)
        sinama = oturum.kos(dizin / "sinama")
        # Modül değiştiğinde eski beklentiyle derlenen sınama bunu bulmalı.
        durum = (1, "") if hedefler == tumu else (
            0, "İkinci sınama\n" if ad == "sina.kem" else "Sevkiyat geçti\n")
        dogrula((sinama.returncode, sinama.stdout) == durum and not sinama.stderr, sinama)
        print(f"Artımlı {ad} · {ms:.2f} ms · {len(derlemeler)} derleme · {sorted(yeniler)} · {sonuc}")


def bozmalari_sina(oturum):
    # Yalnız gerçek sınama ikilisinin sessizce 1 vermesi yakalama sayılır.
    # Her seferinde boş dizinde sıfırdan derle.
    # python3 -c 'print((7+5)//6,5+7*166667,5+7*((25+5)//6))'
    toplam = 0
    for proje, dosya, eski, yeniler in [
        ("arac", "koli.kem", "(adet + 5) / 6",
         ["(adet + 5) / 5", "(adet + 6) / 6", "(adet + 4) / 6"]),
        ("kitaplik", "fiyat.kem", "5 + sayi * 7",
         ["5 + sayi * 8", "7 + sayi * 6", "5 + (sayi % 100000) * 7"]),
        ("sevkiyat", "koli.kem", "(adet + 5) / 6",
         ["adet / 6", "(adet / 6) + 1"]),
        ("sevkiyat", "fiyat.kem", "5 + sayi * 7", ["5 + (sayi % 5) * 7"]),
    ]:
        for yeni in yeniler:
            with TemporaryDirectory(dir=oturum.oda) as td:
                dizin = Path(td)
                for kaynak in (oturum.oda / proje).glob("*.kem"):
                    shutil.copyfile(kaynak, dizin / kaynak.name)
                yol = dizin / dosya
                degistir(yol, eski, yeni)
                program = dizin / "sinama"
                r = oturum.kos("kemgu", "derle", dizin / "sina.kem", "-o", program)
                dogrula((r.returncode, r.stdout, r.stderr) == (0, "", ""), r)
                r = oturum.kos(program)
                dogrula(r.returncode in (0, 1) and not r.stderr and
                        (r.stdout.endswith(" geçti\n") if not r.returncode else not r.stdout), r)
                toplam += r.returncode
                print(f"Bozma {proje} · {yeni} · rc={r.returncode}")
    dogrula(toplam == 9, f"Yakalanan bozma {toplam}/9")


def degistir(yol, eski, yeni):
    veri = yol.read_text(encoding="utf-8")
    dogrula(eski != yeni and veri.count(eski) == 1, (yol, eski))
    sonuc = veri.replace(eski, yeni)
    yol.write_text(sonuc, encoding="utf-8", newline="")
    dogrula(yol.read_bytes() == sonuc.encode("utf-8"), yol)


def ana():
    bas = monotonic()
    with TemporaryDirectory(prefix="proje280-", dir="/tmp") as td:
        oda = Path(td).resolve()
        dogrula(not oda.is_relative_to(KOK), "Depo dışı dizin gerekli")
        subprocess.run([sys.executable, "-IB", KOK / "tools/kurulum/paket.py",
                        "--cikti", oda], check=True)
        dogrula(list(oda.iterdir()) == [oda / f"{PAKET}.tar.gz"], "Tek arşiv bekleniyor")
        oturum = Oturum(oda)
        projeler(oturum)
        ilk(oturum)
        yanlis(oturum)
        sinirlar(oturum)
        artimli(oturum)
        bozmalari_sina(oturum)
    print(f"PROJE280 OK · {monotonic()-bas:.2f} sn")


if __name__ == "__main__":
    ana()
