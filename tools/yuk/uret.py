"""Spark'ta kilitli ve süreli işlemci, bellek ve dosya yükü."""
import argparse
from contextlib import contextmanager
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import signal
import tempfile
import time

KILIT = Path("/home/msyrt/.kemgu_takim.kilit")
KOK = Path("build/yuk")
MIB = 1024 ** 2
PROFILLER = {"yok": (0, 0, 0), "paralel": (18, 128, 4)}


def sinyal_kur():
    def kes(no, frame):
        raise SystemExit(128 + no)
    for no in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(no, kes)


def sinir(cpu, bellek, gc, sure):
    if not (0 < sure <= 1190 and 0 <= cpu <= 2 * (os.cpu_count() or 1)
            and 0 <= gc <= 256 and bellek >= 0):
        raise ValueError("CPU, G/Ç veya süre sınır dışında")
    if not bellek:
        return
    if not hasattr(os, "sysconf"):
        raise ValueError("Fiziksel bellek sınırı ölçülemiyor")
    toplam = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    if bellek * MIB > toplam // 4:
        raise ValueError("Bellek yükü %25'i aşamaz")


def isci(tur, boy, tohum, son, dizin, hazir):
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    rng = random.Random(tohum)
    sayi = rng.getrandbits(32)
    dosya = None
    if tur == "bellek":
        alan = bytearray(boy * MIB)
    elif tur == "gc":
        dosya = tempfile.TemporaryFile(dir=dizin)
        blok = rng.randbytes(65536)
    hazir.set()
    tur_sayisi = 0
    while time.monotonic() < son:
        if tur == "cpu":
            for _ in range(4096):
                sayi = (1664525 * sayi + 1013904223) & 0xffffffff
        elif tur == "bellek":
            for _ in range(4096):
                alan[rng.randrange(boy * 256) * 4096] ^= 1
        else:
            dosya.seek((tur_sayisi % (boy * 16)) * len(blok))
            dosya.write(blok)
            dosya.flush()
            time.sleep(.01)
        tur_sayisi += 1
    if dosya:
        dosya.close()


@contextmanager
def deney(dizin, kaynaklar, tohum, sure):
    """Kilit bekleyişi süreye girmez. Çocuklar her çıkışta toplanır."""
    if not any(kaynaklar):
        yield time.monotonic() + sure
        return
    import fcntl
    sinir(*kaynaklar, sure)
    cpu, bellek, gc = kaynaklar
    isler = [("cpu", 0)] * cpu
    isler += [(ad, n) for ad, n in (("bellek", bellek), ("gc", gc)) if n]
    with KILIT.open("a") as kilit, (dizin / "yuk.jsonl").open("a", encoding="utf-8") as log:
        def kaydet(olay, **bilgi):
            print(json.dumps(dict(olay=olay, zaman=time.time(), yuk=os.getloadavg(),
                                  **bilgi)), file=log, flush=True)
        kaydet("bekle", tohum=tohum, kaynaklar=kaynaklar, sure=sure)
        fcntl.flock(kilit, fcntl.LOCK_EX)
        son = time.monotonic() + sure
        cocuklar = []
        try:
            for i, (tur, boy) in enumerate(isler):
                hazir = mp.Event()
                p = mp.Process(target=isci, args=(tur, boy, tohum+i, son, dizin, hazir))
                p.start()
                cocuklar.append(p)
                kaydet("başlat", pid=p.pid, tur=tur, tohum=tohum+i)
                if not hazir.wait(max(0, min(10, son-time.monotonic()))):
                    raise RuntimeError(f"Yük başlamadı: {p.pid}")
            yield son
            if any(p.exitcode not in (None, 0) for p in cocuklar):
                raise RuntimeError("Yük erken kesildi")
        finally:
            for p in cocuklar:
                if p.is_alive():
                    p.terminate()
            for p in cocuklar:
                p.join(.2)
                if p.is_alive():
                    p.kill()
                    p.join(1)
            kaydet("bitir", durum={p.pid: p.exitcode for p in cocuklar})
            if any(p.is_alive() for p in cocuklar):
                raise RuntimeError("Artık yük süreci")


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--cpu", type=int, default=1)
    a.add_argument("--bellek", type=int, default=0, help="MiB")
    a.add_argument("--gc", type=int, default=0, help="Döngüsel dosya boyu (MiB)")
    a.add_argument("--tohum", type=int, default=74)
    a.add_argument("--sure", type=int, required=True)
    v = a.parse_args()
    sinyal_kur()
    sinir(v.cpu, v.bellek, v.gc, v.sure)
    KOK.mkdir(parents=True, exist_ok=True)
    dizin = Path(tempfile.mkdtemp(prefix="uret-", dir=KOK))
    print(dizin, flush=True)
    with deney(dizin, (v.cpu, v.bellek, v.gc), v.tohum, v.sure) as son:
        time.sleep(max(0, son - time.monotonic()))


if __name__ == "__main__":
    main()
