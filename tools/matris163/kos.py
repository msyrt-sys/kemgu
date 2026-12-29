"""Yalnız yerel derleyiciyi kullan. Her denemeye boş bir çalışma dizini ver."""

import os
import re
import resource
import signal
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

from uret import beklenen, program

KIPLER = ("-O0", "-O2")
DERLEYICI = Path("build/kemgu").resolve()
NESNE = Path("build/kdl_runtime.o").resolve()
BELLEK = 2 * 1024**3


class Sorun(Exception):
    def __init__(self, sinif, bilgi):
        self.sinif = sinif
        self.bilgi = bilgi
        super().__init__(sinif, bilgi)


def sinirla():
    resource.setrlimit(resource.RLIMIT_AS, (BELLEK, BELLEK))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def cagir(dizin, evre, komut):
    with subprocess.Popen(komut, cwd=dizin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          preexec_fn=sinirla, start_new_session=True,
                          env={**os.environ, "TMPDIR": str(dizin)}) as surec:
        try:
            cikti, hata = surec.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(surec.pid, signal.SIGKILL)
            surec.communicate()
            raise Sorun("sınır", evre + " süre")
    if surec.returncode and re.search(rb"out of memory|cannot allocate|bad_alloc|memory exhausted",
                                  hata, re.I):
        raise Sorun("sınır", evre + " bellek")
    return surec.returncode, cikti, hata


def tani_kodlari(rc, cikti, hata):
    if rc == 0:
        return []
    kodlar = re.findall(r"hata\[(\w+)\]", (cikti + hata).decode("utf-8", "replace"))
    if rc != 1 or not kodlar:
        raise Sorun("denetleyici hatası", f"rc={rc} {hata[:180]!r}")
    return kodlar


def derle(dizin, grup):
    (dizin / "ana.kem").write_text(program(grup), encoding="utf-8", newline="")
    kodlar = tani_kodlari(*cagir(dizin, "denetim", [DERLEYICI, "--check", "ana.kem"]))
    if kodlar:
        raise Sorun("haksız ret", ",".join(kodlar))
    rc, cikti, hata = cagir(dizin, "LLVM", [DERLEYICI, "--llvm", "ana.kem"])
    if rc or not cikti.strip():
        raise Sorun("IR", f"LLVM rc={rc} {hata[:180]!r}")
    (dizin / "ana.ll").write_bytes(cikti)


def yurut(dizin, kip, adet):
    (dizin / "ana").unlink(missing_ok=True)
    rc, _, hata = cagir(dizin, "clang", ["clang", kip, "ana.ll", NESNE, "-pthread",
                                          "-lm", "-o", "ana"])
    if rc:
        # Satır/sütun ve geçici dizin değişse de tüm hata iletileri aynı kalmalı.
        tanilar = re.findall(r"^.*?error: (.+)$", hata.decode("utf-8", "replace"), re.M)
        bilgi = " | ".join(tanilar) or repr(hata[:180])
        raise Sorun("IR", f"clang rc={rc} {bilgi}")
    rc, cikti, hata = cagir(dizin, "program", ["./ana"])
    if rc or hata:
        raise Sorun("çalışma hatası", f"rc={rc} {hata[:180]!r}")
    satirlar = cikti.split(b"\n")
    if len(satirlar) != adet + 1 or satirlar[-1]:
        raise Sorun("yanlış değer", f"çıktı biçimi {cikti[:100]!r}")
    return [s.decode("utf-8", "backslashreplace") for s in satirlar[:-1]]


def olumlu(grup, kipler=KIPLER):
    # Bir kipi başarıyla ölçtüysek diğerinin bölünmesi o ölçümü tekrarlamaz.
    def bol(sorun, kalan):
        if len(grup) == 1:
            for kip in kalan:
                yield grup[0], kip, sorun.sinif, sorun.bilgi
            return
        orta = len(grup) // 2
        sonuclar = [s for alt in (grup[:orta], grup[orta:]) for s in olumlu(alt, kalan)]
        if not any(sinif == sorun.sinif for _, _, sinif, _ in sonuclar):
            raise ValueError(f"yalnız birlikte oluşan hata: {grup[0].ad} … {grup[-1].ad}: {sorun}")
        yield from sonuclar

    with tempfile.TemporaryDirectory(prefix="matris163-", dir="build") as yer:
        dizin = Path(yer).resolve()
        try:
            derle(dizin, grup)
        except Sorun as sorun:
            yield from bol(sorun, kipler)
            return
        for kip in kipler:
            try:
                satirlar = yurut(dizin, kip, len(grup))
            except Sorun as sorun:
                yield from bol(sorun, (kip,))
                continue
            for d, gelen in zip(grup, satirlar, strict=True):
                if d.sinif == "belirsiz":
                    yield d, kip, "gözlem", gelen
                    continue
                n = beklenen(d)
                sinif = "doğru" if gelen == f"{n} {n}" else "yanlış değer"
                yield d, kip, sinif, gelen


def olumsuz(d):
    # Her ret tek kaynakta. Başka bir satırın tanısı kabulü örtemez.
    with tempfile.TemporaryDirectory(prefix="ret163-", dir="build") as yer:
        dizin = Path(yer).resolve()
        (dizin / "ana.kem").write_text(program([d]), encoding="utf-8", newline="")
        try:
            kodlar = tani_kodlari(*cagir(dizin, "denetim", [DERLEYICI, "--check", "ana.kem"]))
        except Sorun as sorun:
            return d, "--check", sorun.sinif, sorun.bilgi
        if d.sinif == "belirsiz":
            return d, "--check", "ret" if kodlar else "kabul", ",".join(kodlar)
        if not kodlar:
            return d, "--check", "haksız kabul", "kabul"
        return d, "--check", "ret" if d.tani in kodlar else "farklı tanı", ",".join(kodlar)


def secili(d, sira):
    # Sıra dosyadaki Kartezyen sıradır. Yedi adımın 18 ve 16 ile ortak böleni yok.
    return bool(d.aile) or sira % 7 == 0 or (d.tip == "metin" and d.islem in {"eşit", "farklı"})


def olc(durumlar, tam):
    gruplar = defaultdict(list)
    retler = []
    for n, d in enumerate(durumlar):
        if d.sinif == "belirsiz" or not (tam or secili(d, n)):
            continue
        if d.tani:
            retler.append(d)
        else:
            # Bu yolda program sonlanabiliyor. Sonraki ölçümleri aynı sürece koyma.
            ayir = d.ad if d.yer == "çift_değişir" and d.tip == "Kayıt" else ""
            if d.yer == "bağlam_başvuru" and d.islem in {"literal", "hiç"}:
                ayir = d.ad
            if d.yer == "kısa_devre" and d.islem.endswith("_sabit"):
                ayir = d.ad
            gruplar[d.ek, d.aile, d.tip, d.tur, ayir].append(d)
    if not gruplar or not retler:
        raise ValueError("sıfır birleşim")
    for grup in gruplar.values():
        yield from olumlu(grup)
    for d in retler:
        yield olumsuz(d)
