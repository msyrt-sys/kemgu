"""Kurulu LSP. Tanılar ve diğer derleyici istekleri aynı yerel süreçte kalır."""
import json
from pathlib import Path
import subprocess
import sys

from belge import Belge
from sorgu import sorgu

YEREL = {"completion", "signatureHelp", "definition", "references", "rename"}


def oku(akis):
    boy = None
    while True:
        satir = akis.readline(8193)
        if not satir:
            return None
        if satir == b"\r\n":
            break
        if len(satir) > 8192:
            raise ValueError("Başlık çok uzun")
        ad, _, deger = satir.partition(b":")
        if ad.lower() == b"content-length":
            boy = int(deger)
    if boy is None or not 0 < boy <= 64 << 20:
        raise ValueError("Geçersiz ileti boyu")
    veri = akis.read(boy)
    if len(veri) != boy:
        raise EOFError("Eksik gövde")
    return veri


def yaz(akis, veri):
    if not isinstance(veri, bytes):
        veri = json.dumps(veri, ensure_ascii=False, separators=(",", ":")).encode()
    akis.write(f"Content-Length: {len(veri)}\r\n\r\n".encode())
    akis.write(veri)
    akis.flush()


def oturum(p, giris, cikis):
    belgeler = {}
    etkin = False
    while ham := oku(giris):
        m = json.loads(ham)
        ad = m.get("method", "")
        tur = ad.removeprefix("textDocument/") if ad.startswith("textDocument/") else ""
        params = m.get("params") or {}
        td = params.get("textDocument") or {}
        uri = td.get("uri")
        if etkin and tur in YEREL and uri in belgeler and "id" in m:
            y = dict(jsonrpc="2.0", id=m["id"])
            try:
                y["result"] = sorgu(belgeler, uri, tur, params)
            except (ValueError, KeyError, TypeError) as hata:
                y["error"] = dict(code=-32602, message=str(hata))
            yaz(cikis, y)
            continue
        yaz(p.stdin, ham)
        if ad == "exit":
            return
        istek = "id" in m
        sinir = False
        if not istek:
            if not etkin:
                continue
            if tur == "didOpen" and uri and "text" in td:
                belgeler[uri] = Belge(td["text"])
            elif tur == "didChange" and uri in belgeler:
                farklar = params.get("contentChanges") or []
                if not farklar:
                    continue
                for fark in farklar:
                    belgeler[uri].degistir(fark)
            elif tur == "didSave" and uri in belgeler:
                if "text" in params:
                    belgeler[uri] = Belge(params["text"])
            elif tur in ("didClose", "didSave") or ad == "workspace/didChangeWatchedFiles":
                if tur == "didClose":
                    belgeler.pop(uri, None)
                # Kapatmada tüketiciler en son gelir. Kimlikli bir isteğin yanıtı
                # tüm yayınları tüketir, sıradaki istemci isteğine hiçbiri kalmaz.
                sinir = True
                yaz(p.stdin, dict(jsonrpc="2.0", id=0, method="$/sinir", params={}))
            else:
                continue
        while True:
            veri = oku(p.stdout)
            if not veri:
                raise EOFError("Derleyici yanıt vermedi")
            y = json.loads(veri)
            if "id" in y:
                if sinir:
                    break
                if ad == "initialize" and "result" in y:
                    etkin = True
                    y["result"]["capabilities"]["signatureHelpProvider"] = dict(
                        triggerCharacters=["(", ","])
                    veri = y
                if ad == "shutdown":
                    etkin = False
                yaz(cikis, veri)
                break
            yaz(cikis, veri)
            if not istek and not sinir and y["params"]["uri"] == uri:
                break


def baslat(derleyici, kok):
    with subprocess.Popen([derleyici, "--lsp"], cwd=kok, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as p:
        try:
            oturum(p, sys.stdin.buffer, sys.stdout.buffer)
            p.stdin.close()
            return p.wait(timeout=5)
        finally:
            if p.poll() is None:
                p.kill()


if __name__ == "__main__":
    raise SystemExit(baslat(Path("build/kemgu").resolve(), Path.cwd()))
