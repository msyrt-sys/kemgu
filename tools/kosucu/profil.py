#!/usr/bin/env python3
"""Linux'ta bir kapının alt süreçlerini örnekle, dönüş kodunu koru."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid


def sinif(ad):
    if ad.startswith("qemu-system"):
        return "qemu"
    if ad.startswith(("clang", "ld.lld", "lld", "llvm-")):
        return "llvm"
    if ad.startswith("python"):
        return "python"
    if ad.startswith(("mkfs", "mcopy", "mformat", "mmd", "dd", "truncate")):
        return "imaj"
    if ad in ("kemgu", "codegen", "kemcheck", "lexer", "parser"):
        return "kemgu"
    return "sleep" if ad == "sleep" else "diger"


def ornekle(kok, *, yapraklar=None):
    bekleyen = [str(kok)]
    gorulen = set()
    while bekleyen:
        pid = bekleyen.pop()
        if pid in gorulen:
            continue
        gorulen.add(pid)
        dizin = Path("/proc") / pid
        try:
            veri = (dizin / "stat").read_text(encoding="utf-8", errors="replace")
            ad, alan = veri.rsplit(") ", 1)
            ad = ad.partition("(")[2]
            s = alan.split()
            if s[0] != "Z":
                yield (pid, s[19]), ad, int(s[11]) + int(s[12])
            # Çağıran, gördüğü sürecin yardımcılarını ayrı iş saymayabilir.
            if yapraklar is not None and (pid, s[19]) in yapraklar:
                continue
            for gorev in (dizin / "task").iterdir():
                try:
                    bekleyen.extend((gorev / "children").read_text(encoding="ascii").split())
                except OSError:
                    continue
        except OSError:
            continue


def izle(komut, aralik=0.05):
    import resource
    import select
    tik = os.sysconf("SC_CLK_TCK")
    bas = once = time.monotonic()
    duvar, cpu, adet = Counter(), Counter(), Counter()
    eski = {}
    ilk = resource.getrusage(resource.RUSAGE_CHILDREN)
    surec = subprocess.Popen(komut, close_fds=False)
    try:
        fd = os.pidfd_open(surec.pid)
    except (AttributeError, OSError):
        fd = None
    while surec.poll() is None:
        simdi = time.monotonic()
        yeni = {}
        for kimlik, ad, sayac in ornekle(surec.pid):
            tur = sinif(ad)
            onceki, isim = eski.get(kimlik, (0, None))
            if isim != ad:
                adet[tur] += 1
            duvar[tur] += simdi - once
            cpu[tur] += max(0, sayac - onceki) / tik
            yeni[kimlik] = sayac, ad
        eski, once = yeni, simdi
        # Kısa tarifin sonuna bir örnek aralığı ekleme.
        if fd is not None:
            select.select([fd], [], [], aralik)
        else:
            time.sleep(aralik)
    if fd is not None:
        os.close(fd)
    # Bu süreç yalnız bir komutu bekler. Linux blok sayacı 512 bayt birimlidir.
    son = resource.getrusage(resource.RUSAGE_CHILDREN)
    yazim = (son.ru_oublock - ilk.ru_oublock) * 512
    rc = surec.returncode
    # Kısa süreçleri de say. Örnekleme yalnız sınıflara dağıtmak içindir.
    cpu_sn = (son.ru_utime - ilk.ru_utime) + (son.ru_stime - ilk.ru_stime)
    return dict(rc=rc, cpu_sn=cpu_sn, sure=time.monotonic() - bas, duvar=duvar, cpu=cpu,
                adet=adet, yazilan=yazim, aralik=aralik)


def calistir(kapi, komut, dizin, aralik=0.05):
    dizin.mkdir(parents=True, exist_ok=True)
    sonuc = izle(komut, aralik)
    sonuc["kapi"] = kapi
    (dizin / f"{uuid.uuid4().hex}.json").write_text(json.dumps(sonuc), encoding="utf-8")
    return sonuc["rc"]


def etkinlestir(komut, ortam, dizin):
    """Ölçüm kabuğunu yalnız bu make çağrısının kapı tariflerinde sar."""
    if not sys.platform.startswith("linux") or not any(s.startswith("ZAMAN_KAYDI=") for s in komut):
        raise ValueError("Konak profili Linux ve ZAMAN_KAYDI gerektirir")
    dizin.mkdir()
    ortam["KEMGU_PROFIL_DIZINI"] = str(dizin.resolve())
    ek = dizin / "profil.mk"
    ek.write_text("calistir_%: private SHELL := $(abspath tools/kosucu/profil.py)\n", encoding="utf-8")
    ana = [] if "-f" in komut else ["-f", "Makefile"]
    return [*komut, *ana, "-f", str(ek)]


def birlestir(dizin):
    toplam = {}
    for yol in dizin.glob("*.json"):
        kayit = json.loads(yol.read_text(encoding="utf-8"))
        hedef = toplam.setdefault(kayit["kapi"], dict(duvar=Counter(), cpu=Counter(), yazilan=0, tarif=0))
        for ad in ("duvar", "cpu"):
            hedef[ad].update(kayit[ad])
        hedef["yazilan"] += kayit["yazilan"]
        if "cpu_sn" in kayit:
            hedef["cpu_sn"] = hedef.get("cpu_sn", 0) + kayit["cpu_sn"]
            hedef["olcum_sn"] = hedef.get("olcum_sn", 0) + kayit["sure"]
        hedef["tarif"] += 1
    return toplam


def raporla(kapilar):
    if not kapilar:
        return
    print(f"  Konak tarafı süre dağılımı ({len(kapilar)} kapı, örtüşen süreç süreleri)")
    duvar, cpu = Counter(), Counter()
    for k in kapilar.values():
        duvar.update(k["duvar"])
        cpu.update(k["cpu"])
    for tur in ("kemgu", "llvm", "python", "qemu", "imaj", "sleep", "diger"):
        print(f"    {tur:8} duvar {duvar[tur]:.2f} sn · CPU {cpu[tur]:.2f} sn")

    print("  En çok disk yazan 20 kapı (Linux süreç ağacı, tüm yollar)")
    for ad, kayit in sorted(kapilar.items(), key=lambda k: (-k[1]["yazilan"], k[0]))[:20]:
        print(f"    {kayit['yazilan']/2**20:9.2f} MiB · {ad}")


def main():
    if os.environ.get("KEMGU_PROFIL_DIZINI") and "-c" in sys.argv[1:3]:
        komut = ["test/zaman_kabuk.sh", *sys.argv[1:]]
        if not sys.argv[1].startswith("calistir_"):
            os.execv(komut[0], komut)
        return calistir(sys.argv[1], komut, Path(os.environ["KEMGU_PROFIL_DIZINI"]))
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kapi")
    p.add_argument("--dizin", type=Path, default=Path("build/profil"))
    p.add_argument("--aralik", type=float, default=0.05)
    a = p.parse_args()
    if not a.kapi.startswith("calistir_") or not a.kapi.isidentifier() or not 0 < a.aralik <= 1:
        p.error("calistir_ hedefi ve (0, 1] saniye aralığı gerekli")
    return calistir(a.kapi, ["make", a.kapi], a.dizin, a.aralik)


if __name__ == "__main__":
    sys.exit(main())
