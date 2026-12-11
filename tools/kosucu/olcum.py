"""Make koşumu boyunca Linux işlemci sayaçlarını beş saniyede bir kaydeder."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from threading import Event, Thread
from tempfile import TemporaryDirectory
from time import monotonic

from bellek import konak
from kabul import havuz_ortami


def make_is_sayisi(makeflags):
    isler = re.search(r"(?:^|\s)-j\s*(\d+)\b", makeflags)
    return int(isler[1]) if isler else 1


def kaynaklari_yaz(cikti, is_sayisi, kaynaklar=None):
    if kaynaklar is None:
        if Path("/proc/meminfo").is_file():
            cpu, mib = konak()
        else:
            cpu, mib = os.cpu_count() or 1, None
        kaynaklar = {"cpu": cpu, "kullanilabilir_mib": mib}
    kaynaklar = {**kaynaklar, "is": is_sayisi}
    (cikti / "kaynaklar.json").write_text(json.dumps(kaynaklar) + "\n", encoding="utf-8")
    return kaynaklar


@contextmanager
def cpu_ornekleme(yol, proc=Path("/proc/stat"), aralik=5):
    """İlk ve son örnek kısa koşumları da kapsar."""
    if not proc.is_file():
        yield
        return
    dur = Event()
    hatalar = []
    with yol.open("w", encoding="ascii", buffering=1) as log:
        def ornekle():
            try:
                with proc.open(encoding="ascii") as kaynak:
                    satir = kaynak.readline()
                if not satir.startswith("cpu "):
                    raise ValueError(f"{proc}: toplam CPU satırı eksik")
                log.write(f"{monotonic():.6f}\n{satir}")
            except (OSError, ValueError) as hata:
                hatalar.append(hata)
                dur.set()

        def dongu():
            while not dur.wait(aralik):
                ornekle()

        ornekle()
        isci = Thread(target=dongu)
        isci.start()
        try:
            yield
        finally:
            dur.set()
            isci.join()
            ornekle()
            if hatalar:
                raise hatalar[0]


def cpu_ozeti(yol):
    """Konuk sayaçları user/nice içinde bulunur, ayrıca toplanmaz."""
    satirlar = yol.read_text(encoding="ascii").splitlines()
    if len(satirlar) < 4 or len(satirlar) % 2:
        raise ValueError(f"{yol}: CPU örneği eksik")
    onceki = None
    toplam = bos = 0
    for zaman, satir in zip(satirlar[::2], satirlar[1::2], strict=True):
        alanlar = satir.split()
        if len(alanlar) < 9 or alanlar[0] != "cpu":
            raise ValueError(f"{yol}: bozuk CPU örneği")
        simdi = float(zaman)
        sayaclar = tuple(map(int, alanlar[1:9]))
        if onceki is None:
            bas = simdi
        else:
            if simdi < onceki[0]:
                raise ValueError(f"{yol}: CPU zaman damgası geriledi")
            farklar = [yeni - eski for eski, yeni in zip(onceki[1], sayaclar, strict=True)]
            # Linux iowait sayacı çok çekirdekte bazen gerileyebilir.
            farklar[4] = max(0, farklar[4])
            if min(farklar) < 0:
                raise ValueError(f"{yol}: CPU sayacı geriledi")
            toplam += sum(farklar)
            bos += farklar[3] + farklar[4]
        onceki = simdi, sayaclar
    aralik = simdi - bas
    return (100 * (toplam - bos) / toplam, aralik * bos / toplam, aralik) if toplam else (None, None, aralik)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cikti", type=Path)
    p.add_argument("komut", nargs=argparse.REMAINDER)
    a = p.parse_args()
    if not a.komut:
        p.error("ölçülecek komut gerekli")
    a.cikti.mkdir(parents=True, exist_ok=True)
    is_sayisi = make_is_sayisi(os.environ.get("MAKEFLAGS", ""))
    kaynaklar = kaynaklari_yaz(a.cikti, is_sayisi)
    bas = monotonic()
    with TemporaryDirectory(prefix="bellek-", dir=a.cikti) as td, cpu_ornekleme(a.cikti / "cpu.procstat"):
        env = {**os.environ, **havuz_ortami(Path(td) / "havuz", kaynaklar)}
        # Alt make, üst make'in iş sunucusuna bağlanabilmeli.
        kod = subprocess.run(a.komut, env=env, close_fds=False, check=False).returncode
    (a.cikti / "sonuc.json").write_text(
        json.dumps({"kod": kod, "sure": monotonic() - bas, "is": is_sayisi}) + "\n",
        encoding="utf-8")
    return kod


if __name__ == "__main__":
    sys.exit(main())
