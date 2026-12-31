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


def golge(cg):
    # @ üst düzey kullanım, ~ yerel okuma. Konumlar kaynak işaretlerinden hesaplanır.
    satirlar = [
        "sabit @ölç: tam32 = 1;",
        "işlev f(ölç: tam32) -> tam32 { ver ~ölç; }",
        "işlev g() -> tam32 {",
        "    değişken x = |ölç: tam32| ~ölç;",
        "    eğer doğru { değişken ölç = @ölç; yazdir_tam(~ölç); }",
        "    için ölç: [@ölç] { yazdir_tam(~ölç); }",
        '    yazdir("😀"); değişken adet = 1; ver @ölç + adet;',
        "}",
    ]
    ust, yerel, kaynak = [], [], []
    for i, satir in enumerate(satirlar):
        s = ""
        for c in satir:
            if c in "@~":
                k = len(s.encode("utf-16-le")) // 2
                (ust if c == "@" else yerel).append(aralik(i, k, len("ölç")))
            else:
                s += c
        kaynak.append(s)
    with oturum([cg, "--lsp"]) as o:
        if o.ac("\n".join(kaynak)):
            raise ValueError("Gölgeleme örneği reddedildi")
        yer = ust[-1]["start"].copy()
        yer["character"] += 1
        if o.belge("definition", yer) != dict(uri=URI, range=ust[0]):
            raise ValueError("Üst düzey tanım")
        for dahil in (True, False):
            bek = [dict(uri=URI, range=x) for x in ust[int(not dahil):]]
            if o.belge("references", yer, context=dict(includeDeclaration=dahil)) != bek:
                raise ValueError("C255-001 üst düzey başvuru")
        duzenle = [dict(range=x, newText="toplam") for x in ust]
        if o.belge("rename", yer, newName="toplam") != dict(changes={URI: duzenle}):
            raise ValueError("C255-001 düzenleme")
        for x in yerel:
            y = x["start"]
            if o.belge("definition", y) or o.belge("hover", y):
                raise ValueError("Yerel ad üst düzeyde aranmış")
            if o.belge("references", y) != [dict(uri=URI, range=x)]:
                raise ValueError("Yerel bağlar karışmış")
        for nokta, yeni in [(yer, "adet"), (yerel[0]["start"], "toplam")]:
            o.gonder("textDocument/rename", dict(textDocument=dict(uri=URI), position=nokta, newName=yeni), True)
            if oku(o.p.stdout).get("error", {}).get("code") != -32803:
                raise ValueError("Yerel bağın anlamını değiştiren öneri")
