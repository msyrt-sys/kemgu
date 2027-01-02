"""Linux arşivinin üretimini ve depodan bağımsız kullanımını sına."""
from hashlib import sha256
from pathlib import Path
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tests/surum143"))
from duzenleyici import lsp, uzanti

AD = f"kemgu-ilk-1.0.0-aday1-{platform.machine()}-linux"


def dogrula(kosul, neden):
    if not kosul:
        raise ValueError(neden)


def uret(dizin):
    subprocess.run([sys.executable, "-IB", KOK / "tools/kurulum/paket.py",
                    "--cikti", dizin], check=True)
    return dizin / (AD + ".tar.gz")


def ac(ilk, diger, dizin):
    dogrula(ilk.read_bytes() == diger.read_bytes(), "İki arşiv farklı")
    with tarfile.open(ilk) as tar:
        adlar = tar.getnames()
        dogrula(adlar == sorted(set(adlar)), "Sıra veya tekrar")
        for uye in tar:
            dogrula(uye.isfile() and uye.name.startswith(AD + "/")
                    and ".." not in Path(uye.name).parts and not any(
                        (uye.uid, uye.gid, uye.uname, uye.gname, uye.mtime)), uye.name)
        tar.extractall(dizin, filter="data")
    kok = dizin / AD
    dosyalar = {p.relative_to(kok).as_posix() for p in kok.rglob("*") if p.is_file()}
    ozet = "".join(f"{sha256((kok / ad).read_bytes()).hexdigest()}  {ad}\n"
                   for ad in sorted(dosyalar - {"SHA256SUMS"}))
    dogrula(ozet.encode() == (kok / "SHA256SUMS").read_bytes(), "Özet veya liste farklı")
    izlenen = subprocess.check_output(["git", "ls-files", "-z", "--",
                                       "stdlib", "kütüphane"], cwd=KOK)
    kitaplik = {ad for ad in izlenen.decode().split("\0") if ad.endswith(".kem")}
    dogrula(kitaplik and kitaplik == {ad for ad in dosyalar if ad.startswith(("stdlib/", "kütüphane/"))},
            "Kitaplık listesi farklı")
    for ad in kitaplik:
        dogrula((kok / ad).read_bytes() == (KOK / ad).read_bytes(), ad)
    gerekli = {"bin/kemgu", "kemgu", "runtime/kdl_runtime.o", "editor/kemgu.vsix",
               "bicim.py", "ornekler/ilk.kem", "ornekler/sirala.kem",
               "ornekler/proje/ana.kem", "ornekler/proje/tutar.kem"}
    dogrula(gerekli <= dosyalar, gerekli - dosyalar)
    print(f"Arşiv OK · {len(dosyalar)} dosya · {len(kitaplik)} modül · {ilk.stat().st_size} bayt")
    return kok


def kos(dizin, ortam, *komut, hata=None):
    r = subprocess.run(komut, cwd=dizin, env=ortam, capture_output=True,
                       stdin=subprocess.DEVNULL, timeout=10)
    if hata is None:
        dogrula(r.returncode == 0, (komut, r.returncode, r.stderr.decode()))
    else:
        dogrula(r.returncode == 1 and hata in r.stderr.decode() and not r.stdout,
                (komut, hata, r.returncode, r.stderr.decode()))
    return r.stdout


def kurulum(kok, dizin, ortam):
    hedef = Path(ortam["HOME"]) / ".local/kemgu"
    giris = hedef / "kemgu"
    kur = (kok / "kur.sh", "--hedef", hedef)
    kaldir = (*kur, "--kaldir")
    kos(dizin, ortam, *kur)
    dogrula(kos(dizin, ortam, giris, "surum") == b"1.0.0-aday1\n", "Sürüm")
    kos(dizin, ortam, *kaldir)
    dogrula(not hedef.exists(), "Boş kurulum kaldı")
    hedef.mkdir()
    giris.write_bytes(b"benim")
    kos(dizin, ortam, *kur, hata="kullanıcı dosyası")
    dogrula(giris.read_bytes() == b"benim", "Kullanıcı dosyası ezildi")
    giris.unlink()
    giris.symlink_to("olmayan")
    kos(dizin, ortam, *kur, hata="Yabancı kurulum bağı")
    dogrula(os.readlink(giris) == "olmayan", "Kullanıcı bağı ezildi")
    giris.unlink()
    kos(dizin, ortam, *kur)
    kos(dizin, ortam, *kur)
    duzenleyici(giris, dizin, ortam)
    dosya = giris.resolve().parent / "ornekler/ilk.kem"
    eski = dosya.read_bytes()
    dosya.write_bytes(b"benim")
    for islem in (kur, kaldir):
        kos(dizin, ortam, *islem, hata="Sağlama hatası")
        dogrula(dosya.read_bytes() == b"benim", "Düzenleme kayboldu")
    dosya.write_bytes(eski)
    notum = dosya.with_name("notum")
    notum.write_bytes(b"kal")
    kos(dizin, ortam, *kaldir)
    dogrula(notum.read_bytes() == b"kal" and not os.path.lexists(giris), "Kaldırma")
    print("Kurma ve kaldırma OK · dosya, bağ, düzenleme ve ek dosya korundu")


def duzenleyici(giris, dizin, ortam):
    editor = giris.resolve().parent / "editor"
    ayar = json.loads((editor / "settings.json").read_bytes())
    vsix = editor / "kemgu.vsix"
    uzanti(vsix)
    with ZipFile(vsix) as z:
        bilgi = json.loads(z.read("extension/package.json"))["contributes"]
        dil, = bilgi["languages"]
        gramer, = bilgi["grammars"]
        tanim = json.loads(z.read("extension/" + gramer["path"].removeprefix("./")))
        dogrula(ayar["files.associations"]["*.kem"] == dil["id"] == gramer["language"] == "kemgu"
                and ".kem" in dil["extensions"] and tanim["scopeName"] == gramer["scopeName"]
                and tanim["patterns"], "Söz dizimi eşleşmedi")
        ozellik = bilgi["configuration"]["properties"]["kemgu.serverPath"]
        dogrula(ozellik["scope"] == "machine" and
                ayar["kemgu.serverPath"] == ozellik["default"] == "", "Sunucu ayarı")
        istemci = dizin / "istemci.js"
        istemci.write_bytes(z.read("extension/istemci.js"))
    lsp([giris, "--lsp"], dizin, ortam)
    node = shutil.which("node")
    if node:
        tani = kos(dizin, ortam, node, Path(__file__).with_name("editor.js"), istemci, giris)
        dogrula(tani == b"T002\n", "VSIX istemcisi tanı vermedi")
        print("VSIX istemcisi OK · boş sunucu yolu, UTF-16 konumu, T002 ve düzeltme")
    else:
        print("ATLANDI (Node.js yok): kurulum244 VSIX istemci deneyi")
    print("Düzenleyici OK · VSIX, söz dizimi, kullanıcı ayarı ve gerçek LSP")


def araclar(kok, dizin, ortam):
    yol = dizin / "araç"
    yol.mkdir()
    (yol / "python3").symlink_to(sys.executable)
    dar = dict(ortam, PATH=str(yol))
    kemgu = kok / "kemgu"
    kaynak = kok / "ornekler/ilk.kem"
    program = dizin / "program"
    program.write_bytes(b"eski")
    yardim = kos(dizin, dar, kemgu, "--help")
    dogrula(all(ad in yardim for ad in (b"bicim", b"denetle", b"calistir", b"derle", b"--lsp")),
            "Eksik komut yardımı")
    dogrula(kos(dizin, dar, kemgu, "denetle", kaynak).startswith(b"OK:"), "Clang olmadan denetim")
    bozuk = dizin / "giriş.kem"
    bozuk.write_bytes("işlev main()->tam32{\nyazdir_tam(3 * 7);\nver 0;\n}\n".encode())
    beklenen = "işlev main() -> tam32 {\n    yazdir_tam(3 * 7);\n    ver 0;\n}\n".encode()
    dogrula(kos(dizin, dar, kemgu, "bicim", bozuk) == beklenen, "Biçim değişmedi")
    ret = subprocess.run([kemgu, "bicim", bozuk, "--denetle"], cwd=dizin,
                         env=dar, capture_output=True, timeout=5)
    dogrula(ret.returncode == 1 and not ret.stdout and not ret.stderr, "Biçim denetimi")
    kos(dizin, dar, kemgu, "bicim", bozuk, "--yaz")
    kos(dizin, dar, kemgu, "bicim", bozuk, "--denetle")
    dogrula(bozuk.read_bytes() == beklenen, "Biçim yazılmadı")
    dogrula(kos(dizin, ortam, kemgu, "calistir", bozuk) == b"21\n", "Biçim sonrası çıktı")
    clang = yol / "clang"
    for surum, hata in [(None, "clang bulunamadı"), ("14.0", "Clang 14 eski"),
                        ("?", "clang sürümü okunamadı")]:
        if surum:
            clang.write_bytes(f"#!/bin/sh\necho 'Ubuntu clang version {surum}'\n".encode())
            clang.chmod(0o755)
        for komut in [("derle", kaynak, "-o", program), ("--gelistir", "calistir", kaynak)]:
            kos(dizin, dar, kemgu, *komut, hata=hata + ". Clang 15 veya yenisini")
            dogrula(program.read_bytes() == b"eski", "Önceki çıktı değişti")
    clang.write_bytes(b"#!/bin/sh\necho 'clang version 18.0.0'\nexit 1\n")
    kos(dizin, dar, kemgu, "calistir", kaynak, hata="clang sürümü okunamadı")
    # Eşikteki sürüm denetimi geçip eksik bağlayıcıya erişmeli.
    clang.write_bytes(b"#!/bin/sh\necho 'clang version 15.0.7'\n")
    kos(dizin, dar, kemgu, "calistir", kaynak, hata="ld.lld bulunamadı")
    clang.unlink()
    clang.symlink_to(shutil.which("clang"))
    kos(dizin, dar, kemgu, "calistir", kaynak, hata="ld.lld bulunamadı")
    print("Araçlar OK · biçim, eksik/eski/hatalı Clang, 15 sınırı ve eksik LLD")


def ilk_saat(kok, dizin):
    # Arşiv dışında yalnız sistem araçları ve boş ev. Depo okumasını da
    # kapatıp gerçekten engellendiğini sınamadan örneklere geçme.
    oda = dizin / "temiz oturum"
    oda.mkdir()
    ev = oda / "Yeni ev"
    ev.mkdir()
    yol = oda / "yol"
    yol.mkdir()
    for ad in ("python3", "tar", "gzip", "sha256sum", "uname", "cp", "clang", "ld.lld"):
        (yol / ad).symlink_to(shutil.which(ad))
    ortam = dict(HOME=str(ev), PATH=str(yol), LC_ALL="C.UTF-8", TMPDIR=str(oda))
    shutil.copyfile(dizin / "a" / (AD + ".tar.gz"), oda / (AD + ".tar.gz"))
    subprocess.run(["clang", KOK / "tests/surum143/yalit.c", "-o", oda / "yalit"], check=True)
    belge = (kok / "Kurulum.md").read_text(encoding="utf-8")
    bloklar = re.findall(r"^```shell\n(.*?)^```$", belge, re.M | re.S)
    dogrula([len(b.splitlines()) for b in bloklar] == [6, 6, 4, 1], "Eksik kılavuz adımı")
    dogrula(not any(ev.iterdir()) and not oda.is_relative_to(KOK), "Oturum yalıtılmadı")
    kos(oda, ortam, "./yalit", "python3", "-I", "-c",
        "import sys; open(sys.argv[1])", KOK / "Makefile", hata="Permission denied")
    komut = "printf '===\\n'\n".join(bloklar)
    sonuc = kos(oda, ortam, "./yalit", "/bin/sh", "-ec", komut)
    surum, ilk, proje, son = sonuc.split(b"===\n")
    dogrula(surum == b"1.0.0-aday1\n" and not son, sonuc)
    kaynak = (kok / "ornekler/ilk.kem").read_bytes()
    # python3 -c 'print(6*7, [9,4,1,4].count(1), 4-1, *(2*n*9//10 for n in (15,20)))'
    dogrula(ilk.startswith(kaynak + b"OK:") and ilk.endswith(b"\n42\n42\n"), ilk)
    dogrula(proje == b"1\n3\n27\n36\n", proje)
    dogrula(not (ev / ".local/kemgu").exists() and (oda / "ilk.kem").read_bytes() == kaynak,
            "Kaldırma sonucu farklı")
    dogrula(kos(oda, ortam, "./yalit", "./hesap") == b"27\n36\n", "Bağımsız proje")
    print("Temiz ev OK · depoya erişim yok · 17 adım · 42, 42, 1, 3, 27, 36")


def ana():
    with TemporaryDirectory(prefix="kurulum244-") as td:
        dizin = Path(td).resolve()
        kok = ac(uret(dizin / "a"), uret(dizin / "b"), dizin)
        ev = dizin / "İlk ev"
        ev.mkdir()
        ortam = {"HOME": str(ev), "PATH": os.defpath, "LC_ALL": "C.UTF-8", "TMPDIR": str(dizin)}
        kurulum(kok, dizin, ortam)
        araclar(kok, dizin, ortam)
        ilk_saat(kok, dizin)
        print("KURULUM244 OK", kok.name)


if __name__ == "__main__":
    ana()
