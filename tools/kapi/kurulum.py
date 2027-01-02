"""Kurulumun konak adımlarını paket kurmadan, boş bir yerel klonda sına."""
import json
import os
import shlex
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import sanal

GIRIS = Path("belgeler/kurulum/README.md")
KILAVUZ = Path("belgeler/KEMGU_Kurulum.md")
ORTAK = {"bash": "bash sh", "coreutils": "uname mkdir cp rm mv head",
         "sed": "sed", "grep": "grep", "diffutils": "cmp", "git": "git"}
UCRT = "mingw-w64-ucrt-x86_64-"
CLANG = "mingw-w64-clang-x86_64-"
PAKET = {
    "linux": dict(ORTAK, make="make", python3="python3", clang="clang", gcc="gcc",
                  binutils="as ld", **{"libc6-dev": ""}),
    "windows": {**ORTAK, UCRT+"make": "mingw32-make", UCRT+"gcc": "gcc as ld",
                UCRT+"python": "python3", CLANG+"clang": "clang", CLANG+"compiler-rt": ""},
}
KUR = {"linux": "sudo apt-get install ", "windows": "pacman -S --needed "}
BLOK = re.compile(r"^<!-- kurulum (\w+) (\w+) -->\n```bash\n(.+?)\n```$", re.M | re.S)


def oku(yol=GIRIS):
    metin = yol.read_text(encoding="utf-8")
    bloklar = BLOK.findall(metin)
    sira = [(a, b) for a in PAKET for b in ("paket", "derle")] + [("ortak", "sunucu")]
    if ([(a, b) for a, b, _ in bloklar] != sira
            or metin.count("```") != 2*len(bloklar) or metin.count("<!-- kurulum ") != len(bloklar)):
        raise ValueError(f"{yol}: kurulum blokları eksik, işaretsiz veya yinelenmiş")
    kod = {(a, b): c for a, b, c in bloklar}
    ci = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
    for ad, paketler in PAKET.items():
        komut = kod[ad, "paket"]
        beklenen = set(paketler)
        desen = (r"^ +sudo apt-get install -y (.+)$" if ad == "linux" else
                 r"^ +install: >-\n((?: +[\w.-]+\n)+)")
        liste, = re.findall(desen, ci.replace("\\\n", " "), re.M)
        beklenen.update(liste.split())
        if not komut.startswith(KUR[ad]) or sorted(komut[len(KUR[ad]):].split()) != sorted(beklenen):
            raise ValueError(f"{yol}: {ad} paketleri araç listesiyle uyuşmuyor")
    beni = Path("README.md").read_text(encoding="utf-8")
    derle, = re.findall(r"^```bash\n(.*?)\n```$", beni, re.M | re.S)
    if ("(../../README.md#ilk-program)" not in metin or "`--llvm`" not in metin
            or derle.splitlines() != ["./build/kemgu --llvm ilk.kem > build/ilk.ll",
                                      "clang -O2 build/ilk.ll build/kdl_runtime.o -o build/ilk.exe",
                                      "./build/ilk.exe"]):
        raise ValueError("İlk program bağlantısı veya çalıştırma komutları farklı")
    kod["ortak", "çalıştır"] = derle
    for dosya in [KILAVUZ, Path("belgeler/KURULUM.md"), Path("belgeler/BASLAMAK.md")]:
        sayfa = dosya.read_text(encoding="utf-8")
        if "(kurulum/README.md)" not in sayfa or re.search(
                r"<!-- kurulum |^(?:sudo apt-get install |pacman -S |.*--llvm ilk[.]kem)", sayfa, re.M):
            raise ValueError(f"{dosya}: kurulum bağı eksik veya tarif yinelenmiş")
    return kod


def sunucu(komut, depo, ortam):
    argv = shlex.split(komut)
    if argv != ["./build/kemgu", "--lsp"]:
        raise ValueError("Sunucu komutu geçersiz")
    yol = shutil.which(str(depo / argv[0]))
    if not yol:
        raise ValueError("Sunucu bulunamadı")
    veri = bytearray()
    for no, ad in enumerate(("initialize", "initialized", "shutdown", "exit"), 1):
        istek = dict(jsonrpc="2.0", method=ad, params={})
        if no in (1, 3):
            istek["id"] = no
        b = json.dumps(istek).encode()
        veri.extend(f"Content-Length: {len(b)}\r\n\r\n".encode() + b)
    yanit = subprocess.run([yol, *argv[1:]], input=veri, stdout=subprocess.PIPE,
                           check=True, cwd=depo, env=ortam, timeout=15).stdout
    for no in (1, 3):
        baslik, yanit = yanit.split(b"\r\n\r\n", 1)
        boy = int(re.search(rb"Content-Length: (\d+)", baslik, re.I)[1])
        nesne = json.loads(yanit[:boy])
        if nesne["id"] != no or (no == 1 and not nesne["result"]["capabilities"]) or (
                no == 3 and nesne["result"] is not None):
            raise ValueError(f"Sunucu yanıtı geçersiz: {nesne}")
        yanit = yanit[boy:]
    if yanit:
        raise ValueError("Beklenmeyen sunucu verisi")


def sinama():
    kod = oku()
    ad = "windows" if os.name == "nt" else "linux"
    Path("build").mkdir(exist_ok=True)
    # QMP için 107 bayt var. İç içe klon/araç dizinleri yerine iki kardeş kullan.
    with (tempfile.TemporaryDirectory(dir="build", prefix="") as td,
          tempfile.TemporaryDirectory(dir="build", prefix="ev-") as ev,
          tempfile.TemporaryDirectory(dir="build", prefix="arac-") as bin_yolu):
        depo = Path(td).resolve()
        arac = Path(bin_yolu).resolve()
        dizinler = {} if os.name == "nt" else {str(arac): None}
        bash = shutil.which("bash")
        for paket, adlar in PAKET[ad].items():
            for isim in adlar.split():
                hedef = shutil.which(isim)
                if not hedef:
                    raise ValueError(f"{paket} aracı eksik: {isim}")
                if os.name == "nt":
                    # Kabuk sarmalayıcısı yetmez: mingw32-make `sh.exe` bulamayınca tarifleri cmd.exe ile koşar.
                    dizinler.setdefault(str(Path(hedef).parent))
                else:
                    (arac / isim).symlink_to(hedef)
        ev = Path(ev).resolve()
        if any(ev.iterdir()):
            raise ValueError("Ev dizini boş değil")
        temel = {k: os.environ[k] for k in ("SystemRoot", "TEMP", "TMP", "MSYSTEM") if k in os.environ}
        temel.update(HOME=str(ev), USERPROFILE=str(ev), LANG="C.UTF-8", PYTHONUTF8="1")
        subprocess.run(["git", "clone", "--no-hardlinks", "--quiet", ".", depo],
                       env=dict(temel, PATH=os.environ["PATH"]), check=True)
        # Belgeyle denetleyicinin aynı sürümünü çalıştır. Kirli ağaçtan adım aktarma.
        for yol in (GIRIS, KILAVUZ, Path("README.md"), Path("belgeler/kurulum/qemu.md"),
                    Path("belgeler/kurulum/donanim.md")):
            if yol.read_bytes() != (depo / yol).read_bytes():
                raise ValueError(f"Yerel klonda farklı kılavuz: {yol}")
        sanal.atlananlar(ad, kod)
        if (depo / "build").exists():
            raise ValueError("Temiz klonda build dizini var")
        ortam = dict(temel, PATH=os.pathsep.join(dizinler))

        def kos(komut):
            return subprocess.run([bash, "--noprofile", "--norc", "-eu", "-o", "pipefail", "-c", komut],
                                  cwd=depo, env=ortam, check=True, stdout=subprocess.PIPE,
                                  timeout=3600).stdout.replace(b"\r\n", b"\n")

        # Paket ve fiziksel kurulum blokları yürütme yoluna girmez.
        kos(kod[ad, "derle"])
        beni = Path("README.md").read_text(encoding="utf-8")
        kaynak, = re.findall(r"^```kemgu\n(.*?)^```$", beni, re.M | re.S)
        if len(kaynak.splitlines()) != 5 or "```cikti\n42\n```" not in beni:
            raise ValueError("Beş satırlık örnek veya çıktı eksik")
        for sayi, sonuc in ((6, b"42\n"), (3, b"21\n")):
            (depo / "ilk.kem").write_bytes(kaynak.replace("= 6;", f"= {sayi};").encode())
            for uzanti in ("ll", "exe"):
                (depo / f"build/ilk.{uzanti}").unlink(missing_ok=True)
            if kos(kod["ortak", "çalıştır"]) != sonuc:
                raise ValueError(f"İlk program farklı: {sayi}")
        sunucu(kod["ortak", "sunucu"], depo, ortam)
        print(f"Temiz klon {ad}: tohum → ilk.kem → 42, 21 ve LSP", flush=True)
        if (os.name != "nt" and shutil.which("qemu-system-aarch64") and
                shutil.which("qemu-system-x86_64") and Path("/usr/share/OVMF/OVMF_CODE_4M.fd").is_file()):
            # Yalnız işçi sayısını aktar. Temiz klonun HOME ve PATH düzeni korunur.
            sanal.imaj(depo, dict(temel, KEMGU_208_IS=os.environ.get("KEMGU_208_IS", "1")))
        else:
            print("ATLANDI (iki QEMU veya OVMF yok): kurulum grafik oturumları")


if __name__ == "__main__":
    sinama()
