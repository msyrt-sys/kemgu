"""Gerçek derleyici ile ölçüm. Tanı gövdesi stderr, özet stdout'tadır."""
import json
import os
import signal
import re
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter_ns

KEM = Path("build/kemgu").resolve()
KORPUS = Path("test/girdi_korpus")
TANI = re.compile(rb"^hata\[([^\]]+)\]: ([^\r\n]*(?:\r?\n  [`][^\r\n]* mi demek istediniz[?])?)\r?\n +--> .*?:(\d+):(\d+)\r?$", re.M)


def dizin(ad):
    yol = Path(tempfile.mkdtemp(prefix="girdi98-" + ad + "-", dir="build"))
    print("Ölçüm", yol, flush=True)
    return yol


def kaydet(yol, veri):
    with yol.open("a", encoding="utf-8") as f:
        print(json.dumps(veri, ensure_ascii=False), file=f)


def tanilar(p):
    sonuc = [(k.decode(), int(s), int(u), m.decode("utf-8", "replace"))
             for k, m, s, u in TANI.findall(p.stderr)]
    if len(sonuc) != len(re.findall(rb"^hata\[", p.stderr, re.M)):
        raise ValueError(p.stderr[:300])
    return sonuc


def denetle(veri):
    p = subprocess.run([KEM, "--check", "-"], input=veri, capture_output=True, timeout=15)
    return p.returncode, tanilar(p)


def olc(yol, dizin98, sure=20):
    # Python'un RSS'i wait4 tepesine sızar. GNU time yalnız kendi çocuğunu ölçer.
    saat = dizin98 / "rss"
    saat.unlink(missing_ok=True)
    bas = perf_counter_ns()
    with subprocess.Popen(["/usr/bin/time", "-q", "-o", saat, "-f", "%M",
                           KEM, "--check", yol], stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, start_new_session=True) as cocuk:
        try:
            out, err = cocuk.communicate(timeout=sure)
        except subprocess.TimeoutExpired:
            os.killpg(cocuk.pid, signal.SIGKILL)
            cocuk.communicate()
            raise
        p = subprocess.CompletedProcess(cocuk.args, cocuk.returncode, out, err)
    us = (perf_counter_ns() - bas) // 1000
    rss = int(saat.read_text(encoding="ascii"))
    t = tanilar(p)
    if p.returncode not in (0, 1) or bool(t) != bool(p.returncode) or rss <= 0:
        raise ValueError((yol, p.returncode, p.stderr[:300], rss))
    return dict(rc=p.returncode, us=us, kib=rss, adet=len(t), ilk=t[0] if t else None,
                kodlar=[x[0] for x in t])
