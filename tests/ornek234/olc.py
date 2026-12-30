"""İki kalıcı süreçte aynı çerçeveleri işle, her yanıtı ölçüm dışında karşılaştır."""
import argparse
import inspect
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter_ns

from kahin import ARACLAR
from kapi import cerceve, derle

YUK = {
    "ara": ("ara", "elma\n" + "ayva armut\nelma kiraz\n" * 1200),
    "json": ("bicim", json.dumps([{"ad": "ç", "s": [1, 2, None]}] * 220, ensure_ascii=False)),
    "csv": ("tablo", "ad,n\n" + '"a,b",12\nç,-5\n' * 1200),
    "sun": ("http", "GET /durum HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n"),
    "depo": ("depo", "".join(f"koy k{i} {i}\nal k{i}\n" for i in range(350))),
    "sik": ("dizi", "a"*30*300 + "ş"*1000 + "aaaaabbbbbbbbb:::\n"*600),
    "ifade": ("ifade", "+".join(["(2*3-4)"]*90)),
    "hamle": ("hamle", "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -"),
    "isin": ("isin", "100"),
    "birim": ("birim", "1234567 mm km"),
}


def python_akisi(ad):
    f = sys.stdin.buffer
    while baslik := f.readline():
        veri = f.read(int(baslik))
        cevap = ARACLAR[ad](veri.decode()).encode()
        sys.stdout.buffer.write(f"0 {len(cevap)}\n".encode() + cevap)
        sys.stdout.buffer.flush()


def sure(komut, girdi, beklenen, tekrar):
    # İlk çerçeve işlemci, modül yükleme ve süreç açılışını ölçümden ayırır.
    olcumler = []
    with subprocess.Popen(komut, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        for _ in range(tekrar + 1):
            bas = perf_counter_ns()
            p.stdin.write(girdi)
            p.stdin.flush()
            baslik = p.stdout.readline()
            if not baslik.startswith(b"0 "):
                raise AssertionError((komut, baslik))
            veri = baslik + p.stdout.read(int(baslik[2:]))
            olcumler.append(perf_counter_ns() - bas)
            if veri != beklenen:
                raise AssertionError((komut, veri[:80], beklenen[:80]))
        p.stdin.close()
        if p.wait(timeout=5) or p.stdout.read():
            raise AssertionError(komut)
    return min(olcumler[1:]) / 1000


def satir(s):
    return sum(bool(t.strip()) and not t.lstrip().startswith(("//", "#")) for t in s.splitlines())


def olc(ikili, ad, tekrar):
    dosya, s = YUK[ad]
    girdi = cerceve(s)
    beklenen = b"0 " + cerceve(ARACLAR[ad](s))
    k = sure([ikili, ad, "--akis"], girdi, beklenen, tekrar)
    p = sure([sys.executable, "-B", __file__, "--python", ad], girdi, beklenen, tekrar)
    ks = satir(Path(f"ornekler/atolye/{dosya}.kem").read_text(encoding="utf-8"))
    ps = satir(inspect.getsource(ARACLAR[ad]))
    print(f"{ad}\t{len(s.encode())}\t{ks}\t{ps}\t{k:.3f}\t{p:.3f}\t{k/p:.2f}", flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--python", choices=YUK)
    a.add_argument("--tekrar", type=int, default=11)
    a.add_argument("ad", nargs="*")
    args = a.parse_args()
    if args.python:
        python_akisi(args.python)
        return
    with tempfile.TemporaryDirectory(dir="build", prefix="olc234-") as yol:
        ikili = derle(Path(yol), "ornekler/atolye/ana.kem", "atolye")
        print("araç\tbayt\tK satır\tP satır\tK µs\tP µs\tK/P")
        for ad in args.ad or YUK:
            olc(ikili, ad, args.tekrar)


if __name__ == "__main__":
    main()
