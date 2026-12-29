"""C-son karşılaştırması. Günlük okuyucu ölçüm yapmadan aynı sınırları uygular."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

TABAN = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
KIPLER = ("llvm", "check")
MADDELER = ("H0.1", "H0.2", "H0.3", "H0.4")
TEKRAR = 7
ON_EK = "C-SON "


def ozet(ornekler, adet=TEKRAR):
    if (not isinstance(ornekler, list) or len(ornekler) != adet
            or any(not isinstance(cift, list) or len(cift) != 2 or
                   any(type(n) is not int or n <= 0 for n in cift) for cift in ornekler)):
        raise ValueError("CPU µs ve RSS KiB çiftleri eksik veya bozuk")
    return min(x[0] for x in ornekler), max(x[1] for x in ornekler)


def kimlik(taban):
    # Tabanın ham örnekleri değişince eski günlük yeni payda ile okunmamalı.
    return hashlib.sha256(json.dumps(taban, sort_keys=True).encode()).hexdigest()


def oranlar(veri, taban=TABAN):
    if not isinstance(veri, dict) or set(veri) != {"taban", "makine", "sinif", *KIPLER}:
        raise ValueError("C-son alanları eksik veya fazla")
    if (veri["makine"] != taban["makine"] or veri["sinif"] != taban["sinif"]
            or veri["taban"] != kimlik(taban)):
        raise ValueError("makine türü veya C-son tabanı farklı")
    if taban["sinif"] not in ("Spark", "github-hosted"):
        raise ValueError("bilinmeyen ölçüm sınıfı")
    pay = [x for kip in KIPLER for x in ozet(veri[kip])]
    payda = [x for kip in KIPLER for x in ozet(taban[kip], 3*TEKRAR)]
    tavan = [100, 125, 125 if taban["sinif"] == "github-hosted" else 100, 125]
    return dict(zip(MADDELER, zip(pay, payda, tavan)))


def asimlar(oran):
    # Eşikte yuvarlama yapılmaz.
    return [ad for ad, (a, b, t) in oran.items() if a * 100 > b * t]


def karar(ad, metin):
    satirlar = [s[len(ON_EK):] for s in metin.splitlines() if s.startswith(ON_EK)]
    if len(satirlar) != 1:
        return "ölçülmüyor", "ölçülemedi, tek C-son kaydı gerekli"
    if satirlar[0].startswith("ölçülemedi"):
        return "ölçülmüyor", satirlar[0]
    try:
        oran = oranlar(json.loads(satirlar[0]))
    except ValueError as exc:
        return "ölçülmüyor", f"ölçülemedi, {exc}"
    if ad == "H0.6":
        if asimlar(oran) or metin.splitlines().count("C-SON-SERT 4/4") != 1:
            return "açık", "dört sert sınır doğrulanmadı"
        return "karşılandı", "dört sert sınır geçerli"
    a, b, t = oran["H0.1" if ad == "H1.12" else ad]
    if ad == "H1.12":
        t = 200
    return ("karşılandı" if a * 100 <= b * t else "açık"), f"{a}/{b} = {a/b:.5f} × C"


def hazirla(dizin):
    # Tüm ithaller de aynı tarihî ağaçtan gelir. Yalnız sabit girdiyi aç,
    # C kaynağı ve derleyicisi normal ölçüm yoluna girmez.
    girdi = TABAN["girdi"]
    tarif = subprocess.check_output(["git", "show", girdi+":test/bm_x86_uefi_harness.sh"],
                                    encoding="utf-8")
    rt = re.search(r'^RT="(.+)"$', tarif, re.M)[1].split()
    rt += ["runtime/kem_tahliye.kem"]
    rt += re.search(r'kem_os_x86_kabuk\.kem\) RT="\$RT (.*?)"', tarif)[1].split()
    rt += ["test/ornekler/kem_os_x86_kabuk.kem"]
    # Kabuk dizinindeki ithaller de girdinin parçasıdır (örneğin iz adları).
    ornekler = Path(rt[-1]).parent.as_posix()
    arsiv = subprocess.check_output(["git", "archive", girdi, "runtime", "drivers", "stdlib",
                                     "test/x86_heap_bagla.py", ornekler])
    subprocess.run(["tar", "-xf", "-"], cwd=dizin, input=arsiv, check=True)
    yol = dizin / "work/comb.kem"
    yol.parent.mkdir()
    yol.write_bytes(b"".join((dizin / p).read_bytes() for p in rt))
    subprocess.run([sys.executable, "-B", "test/x86_heap_bagla.py", "work/comb.kem"],
                   cwd=dizin, check=True)
    if hashlib.sha256(yol.read_bytes()).hexdigest() != TABAN["sha256"]:
        raise ValueError("C-son kabuk girdisi değişti")
    uyarla(dizin)


# C'nin son sürümü gizli 64 bitten 8 bite tek adımda daraltmayı kabul ediyordu, bugün E004. Girdinin karması doğrulandıktan
# SONRA yalnız bu dosyalara ara adım eklenir. Tabanın ölçümü değişmez; eklenen dönüşümler bizim süremize yazılır.
DARALTAN = ("stdlib/kripto/egri25519.kem", "stdlib/kripto/sha512.kem", "stdlib/kripto/sha384.kem",
            "drivers/kripto/p256.kem")
# [D-1543] Tamsayı `eşleş`i artık kapsayıcı kol ister (M001); girdideki tek eksik yere boş kol eklenir, davranış aynıdır.
SON_KOL = "            4=>{fs=ext4_super(b,p.adet*512);}\n"


def uyarla(dizin):
    eski, ara = " olarak sabitsüre<dtam8>", " olarak sabitsüre<dtam32>"
    for ad in DARALTAN:
        yol = dizin / ad
        if not yol.is_file():
            continue
        metin = yol.read_text(encoding="utf-8")
        if eski not in metin:
            raise ValueError(f"C-son uyarlaması bayat: {ad}")
        yol.write_text(metin.replace(eski, ara + eski), encoding="utf-8", newline="")
    yol = dizin / "work/comb.kem"
    metin = yol.read_text(encoding="utf-8")
    if metin.count(SON_KOL) != 1:
        raise ValueError("C-son uyarlaması bayat: ext4_super kolu")
    yol.write_text(metin.replace(SON_KOL, SON_KOL + "            _=>{}\n"), encoding="utf-8", newline="")


def olc(derleyici, dizin, cpu, kip):
    import resource
    def sure():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime

    komut = ["/usr/bin/time", "-f", "%M", "taskset", "-c", str(cpu), str(derleyici),
             "--"+kip, "--mimari", TABAN["hedef"], "work/comb.kem"]
    # Ölçümden önce aynı ikilinin gerçekten kod veya kabul ürettiğini gör.
    cikti = subprocess.check_output(komut[6:], cwd=dizin)
    imza = b"define i32 @main()" if kip == "llvm" else b"OK: work/comb.kem"
    if imza not in cikti:
        raise ValueError(f"C-son --{kip} çıktı imzası yok")
    del cikti
    ornekler = []
    for _ in range(TEKRAR):
        bas = sure()
        p = subprocess.run(komut, cwd=dizin, stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE, check=True)
        ornekler.append([round((sure()-bas)*1_000_000), int(p.stderr)])
    return ornekler


def denetle(dizin, cekirdekler):
    sinif = "github-hosted" if os.getenv("RUNNER_ENVIRONMENT") == "github-hosted" else "Spark"
    tur, cpu = cekirdekler() if sys.platform == "linux" else ("bilinmiyor", [])
    if tur != TABAN["makine"] or sinif != TABAN["sinif"]:
        print(ON_EK + f"ölçülemedi, {tur} için uygun C tabanı yok")
        return []
    if subprocess.run(["git", "cat-file", "-e", TABAN["girdi"]+"^{commit}"],
                      stderr=subprocess.DEVNULL).returncode:
        print(ON_EK + "ölçülemedi, kabuk girdisi yerel geçmişte yok")
        return []
    veri = dict(makine=tur, sinif=sinif, taban=kimlik(TABAN))
    with TemporaryDirectory(dir=dizin) as td:
        hazirla(Path(td))
        for kip in KIPLER:
            veri[kip] = olc(Path("build/codegen").resolve(), td, cpu[0], kip)
    print(ON_EK + json.dumps(veri), flush=True)
    oran = oranlar(veri)
    sorun = [f"{ad} C-son sınırı aşıldı {oran[ad]}" for ad in asimlar(oran)]
    if not sorun:
        print("C-SON-SERT 4/4")
    return sorun
