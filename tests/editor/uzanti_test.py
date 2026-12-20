"""VS Code paket sözleşmesi ve gerçek stdio LSP sunucusu."""
import json
import re
import subprocess
import unittest

from lexer_test import KEMGU, KOK

EDITOR = KOK / "tools/editor"
UZANTI = EDITOR / "vscode-kemgu"


def oku(ad):
    return json.loads((UZANTI / ad).read_text(encoding="utf-8"))


def lsp(*istekler):
    veri = bytearray()
    for yontem, no, alan in [("initialize", 1, {"capabilities": {}}),
                             ("initialized", None, {}), *istekler,
                             ("shutdown", 2, None), ("exit", None, None)]:
        ileti = {"jsonrpc": "2.0", "method": yontem, "params": alan}
        if no is not None:
            ileti["id"] = no
        b = json.dumps(ileti, ensure_ascii=False).encode()
        veri.extend(f"Content-Length: {len(b)}\r\n\r\n".encode() + b)
    yanit = subprocess.run([KEMGU, "--lsp"], input=veri, capture_output=True,
                           timeout=10, check=True).stdout
    while yanit:
        baslik, yanit = yanit.split(b"\r\n\r\n", 1)
        boy = int(re.search(rb"Content-Length: (\d+)", baslik, re.I)[1])
        yield json.loads(yanit[:boy])
        yanit = yanit[boy:]


class UzantiTest(unittest.TestCase):
    def test_paket(self):
        paket = oku("package.json")
        self.assertTrue(paket["private"])
        self.assertRegex(paket["version"], r"^\d+\.\d+\.\d+$")
        self.assertIn("onLanguage:kemgu", paket["activationEvents"])
        self.assertIn("vscode", paket["engines"])
        self.assertIn("--lsp", (UZANTI / paket["main"]).read_text(encoding="utf-8"))
        katki = paket["contributes"]
        dil, = katki["languages"]
        self.assertEqual((dil["id"], dil["extensions"]), ("kemgu", [".kem"]))
        gramer, = katki["grammars"]
        self.assertEqual((gramer["language"], gramer["scopeName"]), ("kemgu", "source.kemgu"))
        self.assertEqual(oku(gramer["path"]), oku(EDITOR / "kemgu.tmLanguage.json"))
        ayar = oku(dil["configuration"])
        self.assertEqual(ayar["comments"], {"lineComment": "//", "blockComment": ["/*", "*/"]})
        for cift in ["{}", "[]", "()"]:
            self.assertIn(list(cift), ayar["brackets"])
            self.assertIn(list(cift), ayar["autoClosingPairs"])
        girinti = ayar["indentationRules"]
        self.assertRegex("işlev f() {", girinti["increaseIndentPattern"])
        self.assertNotRegex("// {", girinti["increaseIndentPattern"])
        self.assertRegex("  }", girinti["decreaseIndentPattern"])
        self.assertNotRegex("ver 0;", girinti["decreaseIndentPattern"])

    def test_parcacik(self):
        kayit, = oku("package.json")["contributes"]["snippets"]
        self.assertEqual(kayit["language"], "kemgu")
        parcalar = oku(kayit["path"])
        self.assertEqual({p["prefix"] for p in parcalar.values()},
                         {"işlev", "yapı", "eşleş", "sonuç", "seçimlik"})
        for p in parcalar.values():
            self.assertIsInstance(p["body"], list)
            s = re.sub(r"\$\{\d+:([^}]*)\}", r"\1", "\n".join(p["body"])).replace("$0", "")
            arg = {"eşleş": "x: tam32", "sonuç": "r: sonuç<tam32, metin>",
                   "seçimlik": "o: seçimlik<tam32>"}.get(p["prefix"])
            if arg:
                s = "işlev dene(" + arg + ") -> tam32 {\n" + s + "\nver 0;\n}"
            sonuc = subprocess.run([KEMGU, "--check"], input=s.encode(), capture_output=True)
            self.assertEqual(sonuc.returncode, 0, (s, sonuc.stderr.decode()))

    def test_tanilar(self):
        belge = {"uri": "file:///deneme.kem"}
        ac, bozuk, temiz, kapat, son = lsp(
            ("textDocument/didOpen", None, {"textDocument": {
                **belge, "languageId": "kemgu", "version": 1,
                "text": "işlev main() -> tam32 { ver }"}}),
            ("textDocument/didChange", None, {"textDocument": {**belge, "version": 2},
                "contentChanges": [{"text": "işlev main() -> tam32 { ver 42; }"}]}),
            ("textDocument/didClose", None, {"textDocument": belge}))
        self.assertEqual(ac["result"]["capabilities"]["textDocumentSync"], 2)
        self.assertEqual(bozuk["method"], "textDocument/publishDiagnostics")
        self.assertTrue(bozuk["params"]["diagnostics"])
        for m in temiz, kapat:
            self.assertEqual(m["params"]["diagnostics"], [])
        self.assertEqual(son["id"], 2)
