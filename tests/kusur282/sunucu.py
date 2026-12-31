"""Açık belgede gerçek JSON-RPC yanıtlarını UTF-16 konumlarıyla karşılaştır."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lsp255"))
from olc import URI, aralik, konum, oturum, oku


def tamamla(cg):
    with oturum([cg, "--lsp"]) as o:
        if o.ac("// Türkçe\n" * 100 + "işlev ölç() -> tam32 { ver 0; }"):
            raise ValueError("Açılış tanısı")
        yer = konum(100, 6)
        yanit = o.belge("completion", yer)
        adlar = [x["label"] for x in yanit["items"]]
        if yanit["isIncomplete"] or not {"işlev", "tam32", "ölç"} <= set(adlar) or len(set(adlar)) != len(adlar):
            raise ValueError("Tamamlama eksik veya yineleniyor")
        simge, = o.belge("documentSymbol", yer)
        if simge["selectionRange"] != aralik(100, 6, 3):
            raise ValueError(simge)
