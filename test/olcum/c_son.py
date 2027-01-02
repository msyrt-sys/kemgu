"""C-son karşılaştırması. Günlük okuyucu ölçüm yapmadan aynı sınırları uygular.

Spark'ta pay, 29.12'de dondurulan tabana (`c_son.json`) bölünür. Tabanı olmayan makinede (HP, CI) son C derleyicisi
git arşivinden AYNI makinede kurulur ve iki derleyici dönüşümlü ölçülür ("yerinde"). O da olmazsa her madde için sayılan bir
`ÖLÇÜLMEDİ (neden): C-SON H0.n` satırı yazılır: kapı yeşildir ama oran ölçülmüş görünmez."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

TABAN = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
KIPLER = ("llvm", "check")
MADDELER = ("H0.1", "H0.2", "H0.3", "H0.4")
TEKRAR = 7
YERINDE_TUR = 5     # aşım varsa en çok bu kadar tur daha; gürültü yalnız ekler, gerçek yavaşlık kaybolmaz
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


def yerinde_oranlar(veri):
    """Pay ve payda aynı koşuda, aynı çekirdekte ve aynı sayıda ölçülmüş olmalı."""
    c = veri["yerinde"]
    n = len(veri["llvm"]) if isinstance(veri["llvm"], list) else 0
    if (not isinstance(c, dict) or set(c) != {"derleyici", *KIPLER} or c["derleyici"] != TABAN["derleyici"]
            or veri["taban"] != kimlik(TABAN) or veri["sinif"] not in ("yerel", "github-hosted")
            or (veri["sinif"] == "yerel" and veri["makine"] == TABAN["makine"]) or n not in range(TEKRAR, TEKRAR*YERINDE_TUR+1, TEKRAR)):
        raise ValueError("yerinde C-son ölçümü eksik veya bozuk")
    pay = [x for kip in KIPLER for x in ozet(veri[kip], n)]
    payda = [x for kip in KIPLER for x in ozet(c[kip], n)]
    return dict(zip(MADDELER, zip(pay, payda, tavanlar(veri["sinif"]))))


def tavanlar(sinif):
    return [100, 125, 125 if sinif == "github-hosted" else 100, 125]


def oranlar(veri, taban=TABAN):
    alan = {"taban", "makine", "sinif", *KIPLER}
    if not isinstance(veri, dict) or set(veri) not in (alan, alan | {"yerinde"}):
        raise ValueError("C-son alanları eksik veya fazla")
    if "yerinde" in veri:
        return yerinde_oranlar(veri)
    if (veri["makine"] != taban["makine"] or veri["sinif"] != taban["sinif"]
            or veri["taban"] != kimlik(taban)):
        raise ValueError("makine türü veya C-son tabanı farklı")
    if taban["sinif"] not in ("Spark", "github-hosted"):
        raise ValueError("bilinmeyen ölçüm sınıfı")
    pay = [x for kip in KIPLER for x in ozet(veri[kip])]
    payda = [x for kip in KIPLER for x in ozet(taban[kip], 3*TEKRAR)]
    return dict(zip(MADDELER, zip(pay, payda, tavanlar(taban["sinif"]))))


def asimlar(oran):
    # Eşikte yuvarlama yapılmaz.
    return [ad for ad, (a, b, t) in oran.items() if a * 100 > b * t]


def karar(ad, metin):
    satirlar = [s[len(ON_EK):] for s in metin.splitlines() if s.startswith(ON_EK)]
    if olculmeyen := re.search(r"^ÖLÇÜLMEDİ \(([^()]+)\): C-SON ", metin, re.M):
        return "ölçülmüyor", "ÖLÇÜLMEDİ, " + olculmeyen[1]
    if len(satirlar) != 1:
        return "ölçülmüyor", "ölçülemedi, tek C-son kaydı gerekli"
    try:
        veri = json.loads(satirlar[0])
        oran = oranlar(veri)
    except ValueError as exc:
        return "ölçülmüyor", f"ölçülemedi, {exc}"
    if ad == "H0.6":
        if asimlar(oran) or metin.splitlines().count("C-SON-SERT 4/4") != 1:
            return "açık", "dört sert sınır doğrulanmadı"
        return "karşılandı", "dört sert sınır geçerli"
    if ad == "H0.3" and "yerinde" in veri:
        # Ölçütün metni Spark'ı adıyla ister. Başka makinedeki oran yalnız sert sınırı (H0.6) besler.
        return "ölçülmüyor", "--check süresinin kabul ölçümü Spark'ta yapılır"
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


def olc(derleyici, dizin, cpu, kip, tekrar=TEKRAR):
    """Birden çok derleyici verilirse turlar dönüşümlüdür: hepsi aynı yük dönemini görür."""
    import resource
    def sure():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime

    coklu = isinstance(derleyici, tuple)
    komutlar = [["/usr/bin/time", "-f", "%M", "taskset", "-c", str(cpu), str(d),
                 "--"+kip, "--mimari", TABAN["hedef"], "work/comb.kem"] for d in (derleyici if coklu else (derleyici,))]
    imza = b"define i32 @main()" if kip == "llvm" else b"OK: work/comb.kem"
    for komut in komutlar:
        # Ölçümden önce aynı ikilinin gerçekten kod veya kabul ürettiğini gör.
        if imza not in subprocess.check_output(komut[6:], cwd=dizin):
            raise ValueError(f"C-son --{kip} çıktı imzası yok")
    ornekler = [[] for _ in komutlar]
    for _ in range(tekrar):
        for komut, hedef in zip(komutlar, ornekler):
            bas = sure()
            p = subprocess.run(komut, cwd=dizin, stdout=subprocess.DEVNULL,
                               stderr=subprocess.PIPE, check=True)
            hedef.append([round((sure()-bas)*1_000_000), int(p.stderr)])
    return ornekler if coklu else ornekler[0]


def c_kur(dizin):
    """Son C derleyicisini tabanın bayraklarıyla (`gcc -std=c11 -O2`) git arşivinden kur."""
    if not shutil.which("gcc") or not shutil.which("taskset"):
        raise ValueError("gcc veya taskset yok")
    arsiv = subprocess.check_output(["git", "archive", TABAN["derleyici"], "src"])
    subprocess.run(["tar", "-xf", "-"], cwd=dizin, input=arsiv, check=True)
    ikili = dizin / "kemgu_c"
    subprocess.run(["gcc", "-w", "-std=c11", "-O2", "-o", ikili, *sorted((dizin / "src").glob("*.c"))], check=True)
    return ikili


def yerinde_olc(dizin, tur, sinif, cpu):
    """İki derleyiciyi dönüşümlü ölç. Aşım yalnız bütün turlar bitince karardır."""
    ikili = Path("build/codegen").resolve(), dizin / "kemgu_c"
    veri = dict(makine=tur, sinif=sinif, taban=kimlik(TABAN), llvm=[], check=[],
                yerinde=dict(derleyici=TABAN["derleyici"], llvm=[], check=[]))
    for _ in range(YERINDE_TUR):
        for kip in KIPLER:
            pay, payda = olc(ikili, dizin, cpu, kip)
            veri[kip] += pay
            veri["yerinde"][kip] += payda
        if not asimlar(oranlar(veri)):
            break
    return veri


def olculmedi(neden):
    # Ayraç biçimin parçasıdır (tools/kapi/atlama.py).
    neden = re.sub(r"[()\n]+", " ", neden).strip()
    for ad in MADDELER:
        print(f"ÖLÇÜLMEDİ ({neden}): C-SON {ad}", flush=True)
    return []


def denetle(dizin, cekirdekler):
    if sys.platform != "linux":
        return olculmedi("Linux değil")
    tur, cpu = cekirdekler()
    github = os.getenv("RUNNER_ENVIRONMENT") == "github-hosted"
    yerinde = github or tur != TABAN["makine"]
    for ad in ("girdi", "derleyici")[:1+yerinde]:
        if subprocess.run(["git", "cat-file", "-e", TABAN[ad]+"^{commit}"],
                          stderr=subprocess.DEVNULL).returncode:
            return olculmedi(f"C-son {ad} commit'i yerel geçmişte yok")
    if yerinde:
        with TemporaryDirectory(dir=dizin) as td:
            hazirla(Path(td))
            try:
                c = c_kur(Path(td))
                for kip in KIPLER:
                    olc(c, td, cpu[0], kip, 0)
            except (ValueError, OSError, subprocess.CalledProcessError) as exc:
                return olculmedi(f"{tur} üzerinde son C derleyicisi çalışmadı: {exc}")
            # Buradan sonrası KEMGU'nun sorumluluğudur: çöken ya da yavaş derleyici "ölçülmedi" sayılmaz.
            return bildir(yerinde_olc(Path(td), tur, "github-hosted" if github else "yerel", cpu[0]))
    sinif = TABAN["sinif"]
    veri = dict(makine=tur, sinif=sinif, taban=kimlik(TABAN))
    with TemporaryDirectory(dir=dizin) as td:
        hazirla(Path(td))
        for kip in KIPLER:
            veri[kip] = olc(Path("build/codegen").resolve(), td, cpu[0], kip)
    return bildir(veri)


def bildir(veri):
    print(ON_EK + json.dumps(veri), flush=True)
    oran = oranlar(veri)
    sorun = [f"{ad} C-son sınırı aşıldı {oran[ad]}" for ad in asimlar(oran)]
    if not sorun:
        print("C-SON-SERT 4/4")
    return sorun
