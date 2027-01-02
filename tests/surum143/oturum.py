"""Depoyu okuyamayan süreçte belgenin bütün komutlarını uygula."""
from hashlib import sha256
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import subprocess
import sys

from duzenleyici import dene
from konuk import konuk
from kurtarma import Kurucu, olcum

EV = Path.home()
HEDEF = EV / ".local/kemgu"
KEMGU = HEDEF / "kemgu"
DIL = Path(f"kemgu-1.0.0-aday1-{platform.machine()}-linux")
OS = Path("kemgu-os-1.0.0-aday1")


def kos(*komut, cikti=None, hata=None, dizin="."):
    sonuc = subprocess.run(komut, cwd=dizin, capture_output=True, timeout=60)
    if hata is not None:
        if sonuc.returncode != 1 or hata not in sonuc.stderr.decode():
            raise ValueError(f"Ret bekleniyordu: {sonuc}")
        print("Ret OK", hata, flush=True)
    elif sonuc.returncode or (cikti is not None and sonuc.stdout != cikti.encode()):
        raise ValueError(f"Beklenmeyen sonuç: {sonuc}")
    return sonuc.stdout


def belge():
    metin = Path("Kurulum.md").read_text(encoding="utf-8")
    tablo = metin.partition("| Davranış | Deneme |")[2]
    adlar = set(re.findall(r"`Kurucu\.(test_\w+)`", tablo))
    beklenen = {ad for ad in vars(Kurucu) if ad.startswith("test_")}
    if not beklenen or adlar != beklenen:
        raise ValueError(f"Kılavuzdaki kurtarma denemeleri farklı: {adlar ^ beklenen}")
    bloklar = re.findall(r"^```(\w+)\n(.*?)^```$", metin, re.M | re.S)
    if [ad for ad, _ in bloklar] != ["shell", "shell", "shell", "text", "shell"] or metin.count("```") != 10:
        raise ValueError("Kurulum komut blokları değişti")
    ac, dene, baslat, konuklar, kaldir = [
        re.sub(r"\$\((uname -m)\)", lambda m: kos(*shlex.split(m[1])).decode().strip(), kod)
        .replace("$HOME", str(EV)).splitlines()
        for _, kod in bloklar]
    if list(map(len, [ac, dene, baslat, konuklar, kaldir])) != [4, 7, 2, 2, 1]:
        raise ValueError("Belgede eksik veya fazla adım")
    # Kabuk çalıştırma. Sadece iki arşivi ve onların doğrulanmış yollarını aç.
    for i, ad in enumerate([DIL, OS]):
        argv = shlex.split(ac[i])
        if argv != ["tar", "-xzf", str(ad) + ".tar.gz"]:
            raise ValueError(argv)
        kos(*argv)
        if not ac[2+i].startswith("(") or not ac[2+i].endswith(")"):
            raise ValueError("Özet denetimi alt kabukta olmalı")
        cd, dizin, bag, *komut = shlex.split(ac[2+i][1:-1])
        if [cd, dizin, bag, *komut] != ["cd", str(ad), "&&", "sha256sum", "-c", "SHA256SUMS"]:
            raise ValueError("Sağlama komutu farklı")
        kos(*komut, dizin=dizin)
        if (ad / "Kurulum.md").read_bytes() != metin.encode():
            raise ValueError("Arşivde farklı kurulum belgesi")
    adimlar = [shlex.split(s) for s in dene + kaldir]
    kur = [f"./{DIL}/kur.sh", "--hedef", str(HEDEF)]
    if adimlar != [kur, [str(KEMGU), "surum"], ["cp", f"{DIL}/ornekler/ilk.kem", "ilk.kem"],
                   [str(KEMGU), "denetle", "ilk.kem"], [str(KEMGU), "calistir", "ilk.kem"],
                   [str(KEMGU), "derle", "ilk.kem", "-o", "prog"], ["./prog"], kur + ["--kaldir"]]:
        raise ValueError("Kurulum yolları veya komutları farklı")
    for argv, sonuc in zip(adimlar[:-1], [None, "1.0.0-aday1\n", None, None, "42\n", None, "42\n"], strict=True):
        kos(*argv, cikti=sonuc)
    for ad in ("belgeler/kitap/01-baslangic.md", "belgeler/stdlib/README.md"):
        if (KEMGU.resolve().parent / ad).read_bytes() != (DIL / ad).read_bytes():
            raise ValueError(f"Kurulu belge değişmiş: {ad}")
    if not (OS / "USB.md").stat().st_size:
        raise ValueError("USB uyarısı boş")
    if konuklar != ["echo paket143", "kapat"]:
        raise ValueError("Konuk komutları farklı")
    yalniz_konak = sys.argv[2:] == ["--yalniz-konak"]
    for s, mim in zip(baslat, ["aarch64", "x86_64"], strict=True):
        argv = shlex.split(s)
        if argv != [f"./{OS}/qemu.sh", mim]:
            raise ValueError(argv)
        if not yalniz_konak:
            konuk(argv, ".", os.environ, [s.encode() for s in konuklar])
    kos("sha256sum", "-c", "SHA256SUMS", dizin=OS)
    if yalniz_konak:
        print("Belge 14 konak komutu OK", flush=True)
        print("ATLANDI (SURUM143_YALNIZ_KONAK=1): surum143 QEMU konuk komutları", flush=True)
    else:
        print("Belge 14 konak ve 2 × 2 konuk komutu OK", flush=True)
    return adimlar[-1]


def programlar():
    kos(KEMGU, "calistir", DIL / "ornekler/merhaba.kem", cikti="Merhaba\n")
    kos(KEMGU, "calistir", DIL / "ornekler/sirala.kem", cikti="1\n3\n")
    # Python: (42).bit_count() == 3, 11 * 3 == 33
    kaynak = EV / "Şu örnek.kem"
    kaynak.write_bytes('''kullan stdlib::bit::{bit_say};
işlev main() -> tam32 { yazdir_tam(bit_say(42)); ver 0; }
'''.encode())
    kos(KEMGU, "calistir", kaynak, cikti="3\n")
    (EV / "kut.kem").write_bytes("genel işlev kat(n: tam32) -> tam32 { ver n * 3; }".encode())
    kaynak.write_bytes('''kullan kut::{kat};
işlev main() -> tam32 { yazdir_tam(kat(11)); ver 0; }
'''.encode())
    kos(KEMGU, "calistir", kaynak, cikti="33\n")
    kaynak.write_bytes("işlev main() -> tam32 { ver bilinmeyen143; }".encode())
    kos(KEMGU, "denetle", kaynak, hata="hata[T002]: bilinmeyen143")
    # --llvm tanıyı kod, satır ve sütun olarak verir.
    sutun = kaynak.read_bytes().index(b"bilinmeyen143") + 1
    kos(KEMGU, "derle", kaynak, "-o", "prog", hata=f"T002 1 {sutun}\n")
    kos("./prog", cikti="42\n")
    kos(KEMGU, "derle", kaynak, "-o", kaynak, hata="Çıktı")
    kos(KEMGU, "derle", "ilk.kem", "-o", EV, hata="dizin olamaz")
    kos(KEMGU, "calistir", "eksik.kem", hata="Kaynak bulunamadı")
    kos(KEMGU, "derle", "ilk.kem", hata="Kullanım")
    for ad, paket in (("clang", "clang"), ("ld.lld", "lld")):
        yol = Path(os.environ["PATH"]) / ad
        asil = yol.readlink()
        yol.unlink()
        try:
            kos(KEMGU, "calistir", "ilk.kem", hata=f"{ad} bulunamadı, Ubuntu'da {paket} paketini kurun.")
        finally:
            yol.symlink_to(asil)
    print("Kitap, üç modül, iki dosya, tanı ve araçlar OK", flush=True)


def guncelle(kaldir):
    # Aday2 yalnız bu yalıtılmış evde bir güncelleme fikstürü.
    yeni = Path("güncel sürüm")
    shutil.copytree(DIL, yeni)
    kurucu = yeni / "kur.sh"
    kur = [kurucu, "--hedef", HEDEF]
    belge = yeni / "SHA256SUMS"
    (yeni / "SURUM").write_bytes(b"1.0.0-aday2\n")
    kos(*kur, hata="Sağlama hatası: SURUM")
    kos(KEMGU, "surum", cikti="1.0.0-aday1\n")
    kayit = belge.read_bytes()
    belge.write_bytes(kayit + b"0"*64 + b"  ../disari\n")
    kos(*kur, hata="Geçersiz özet listesi")

    def ozetle():
        belge.write_bytes(b"".join(sha256((yeni / s[66:].decode()).read_bytes()).hexdigest().encode()
                                   + s[64:] + b"\n" for s in kayit.splitlines()))

    # Eski bağın değişeceği noktada I/O kesintisi oluştur, sonra sağlam kurucuyla yinele.
    ozetle()
    kes = olcum(yeni, """
def kesinti(self, hedef):
    raise OSError("kesinti143")
Path.replace = kesinti
""")
    kos("/bin/sh", kes, "--hedef", HEDEF, hata="kesinti143")
    kos(KEMGU, "surum", cikti="1.0.0-aday1\n")
    kos(KEMGU, "calistir", "ilk.kem", cikti="42\n")
    notum = HEDEF / "benim notum"
    notum.write_bytes(b"koru")
    kos(*kur)
    kos(KEMGU, "surum", cikti="1.0.0-aday2\n")
    kos(KEMGU, "calistir", "ilk.kem", cikti="42\n")
    if notum.read_bytes() != b"koru":
        raise ValueError("Kullanıcı dosyası değişti")
    notum.unlink()
    kos(*kaldir)
    if HEDEF.exists():
        raise ValueError(f"Kurulum artığı: {list(HEDEF.rglob('*'))}")
    kos("./prog", cikti="42\n")
    if Path("ilk.kem").read_bytes() != (DIL / "ornekler/ilk.kem").read_bytes():
        raise ValueError("Kaldırma sırasında kaynak değişmiş")
    for ad in (DIL, OS):
        kos("tar", "-tzf", str(ad) + ".tar.gz")
    print("Güncelleme, kaldırma, kalan 0 dosya OK", flush=True)

    # Kullanıcının mevcut klasöründe aynı adla dosya veya bağ varsa dokunma.
    HEDEF.mkdir()
    KEMGU.write_bytes(b"benim")
    kos(*kur, hata="kullanıcı dosyası")
    if KEMGU.read_bytes() != b"benim":
        raise ValueError("Kullanıcı dosyası ezildi")
    KEMGU.unlink()
    KEMGU.symlink_to("../yabanci")
    kos(*kur, hata="Yabancı kurulum")
    if os.readlink(KEMGU) != "../yabanci":
        raise ValueError("Var olan bağ değiştirildi")
    KEMGU.unlink()
    kos(*kur)
    kos(*kur)
    surum = KEMGU.resolve().parent / "SURUM"
    once = surum.read_bytes()
    surum.write_bytes(b"yerel")
    kos(*kaldir, hata="Sağlama hatası: SURUM")
    if surum.read_bytes() != b"yerel":
        raise ValueError("Değiştirilmiş dosya kayboldu")
    surum.write_bytes(once)
    notum.write_bytes(b"koru")
    kos(*kaldir)
    if list(HEDEF.iterdir()) != [notum] or notum.read_bytes() != b"koru":
        raise ValueError("Kaldırma sırasında kullanıcı dosyası değişti")
    notum.unlink()
    kos(*kur)
    kos(*kaldir)
    if not HEDEF.is_dir() or any(HEDEF.iterdir()):
        raise ValueError("Kullanıcının boş hedefi korunmadı")
    print("Çakışma, bağ, yinelenen kurulum ve kullanıcı dosyası OK", flush=True)


if __name__ == "__main__":
    try:
        Path(sys.argv[1]).read_bytes()
    except PermissionError:
        print("Depo okuması kapalı", flush=True)
    else:
        raise ValueError("Depo hâlâ okunabiliyor")
    kaldir = belge()
    dene(KEMGU, Path.cwd(), os.environ)
    programlar()
    guncelle(kaldir)
