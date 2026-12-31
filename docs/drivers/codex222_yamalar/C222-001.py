"""Depo kökünden python3 -B ile çalıştırın."""
import sys, subprocess
sys.path[:0] = ["tools/belge", "tests/girdi98"]
from dil_uret import anahtarlar
from oturum import paket, oku
p = subprocess.Popen(["build/kemgu", "--lsp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
d = dict(uri="untitled:x", text="işlev main() -> tam32 { ver 0; }", version=1, languageId="kemgu")
p.stdin.write(paket("initialize", dict(capabilities={}), 1) + paket("initialized"))
p.stdin.write(paket("textDocument/didOpen", dict(textDocument=d)))
p.stdin.write(paket("textDocument/completion", dict(textDocument=dict(uri=d["uri"]), position=dict(line=0, character=0)), 2))
p.stdin.write(paket("shutdown", no=3) + paket("exit"))
p.stdin.close()
bas, tani, cevap, son = [oku(p.stdout) for _ in range(4)]
print(sorted(set(dict(anahtarlar())) - {o["label"] for o in cevap["result"]["items"]}))
sys.exit(p.wait(timeout=5))
