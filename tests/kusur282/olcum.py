"""Kısa kapıdan ayrı ölçüm. İki derleyici için aynı adlı .ll dosyası gerekir."""
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tests/derhiz245"), str(KOK / "tools/lsp")]
from olc import kur, EVRE
from istemci import cerceve


def boy(cg, d, kullan):
    kaynak = ("kullan stdlib::paralel::*; " if kullan else "") + "işlev main() -> tam32 { ver 0; }"
    ir = sp.check_output([cg, "--llvm", "-"], input=kaynak.encode(), timeout=20)
    exe = d / "bos"
    sp.run(["clang", "-O3", "-x", "ir", "-", "-x", "none", "build/kdl_runtime.o", "-o", exe],
           input=ir, check=True, timeout=20)
    if sp.check_output([exe], timeout=5):
        raise ValueError("Beklenmeyen çıktı")
    return int(sp.check_output(["size", exe]).splitlines()[1].split()[0])


def paket(ad, i=None, **prm):
    return cerceve(dict(jsonrpc="2.0", method=ad, params=prm, **({"id": i} if i else {})))


def olc(cg):
    with TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        print(cg, "text", [boy(cg, d, k) for k in (False, True)], flush=True)
        adlar = kur(d, Path(cg + ".ll").read_text(encoding="utf-8"))
        rapor = d / "rapor"

        def say(veri):
            rapor.unlink(missing_ok=True)
            p = sp.run([d / "say", "--lsp"], input=veri, env=dict(os.environ, D245_RAPOR=str(rapor)),
                       capture_output=True, timeout=20, check=True)
            a = list(struct.iter_unpack("=5Q", rapor.read_bytes()))
            if len(a) != len(EVRE) * len(adlar) or p.stderr:
                raise ValueError(("Eksik sayaç", p.stderr))
            return sum(x[0] for x in a), p.stdout

        belge = dict(uri="untitled:a.kem")
        son = paket("shutdown", 3) + paket("exit")
        istek = paket("textDocument/completion", 2, textDocument=belge, position=dict(line=0, character=0))
        for n in (100, 1000, 10000):
            metin = "// Türkçe 123456789\n" * n + "işlev örnek() {}"
            ac = (paket("initialize", 1, capabilities={}) + paket("initialized") +
                  paket("textDocument/didOpen", textDocument=dict(belge, version=1, languageId="kemgu", text=metin)))
            toplam, yanit = say(ac + istek + son)
            yield n, toplam - say(ac + son)[0], yanit


if __name__ == "__main__":
    eski, yeni = sys.argv[1:]
    for (n, a, x), (m, b, y) in zip(olc(eski), olc(yeni), strict=True):
        if n != m or min(a, b) <= 0 or x != y or b"isIncomplete" not in y:
            raise ValueError(("Ölçüm ayrıştı", n, a, b))
        print(n, a, b, f"%{100 * (a-b) / a:.2f}")
