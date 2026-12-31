"""Kurulu başlatıcı ve düzenleyici kılavuzu. Editör veya ağ gerektirmez."""
import json
from pathlib import Path
import re
import shlex
import subprocess
import tomllib
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def uzanti(yol):
    with ZipFile(yol) as z:
        adlar = z.namelist()
        gerekli = {"extension/" + s for s in ("package.json", "README.md", "extension.js",
                    "istemci.js", "language-configuration.json", "syntaxes/kemgu.tmLanguage.json")}
        if adlar != sorted(gerekli | {"[Content_Types].xml", "extension.vsixmanifest"}) or z.testzip():
            raise ValueError("VSIX dosya listesi veya CRC yanlış")
        for ad in adlar:
            if not z.read(ad):
                raise ValueError("Boş VSIX üyesi")
            if ad.endswith(".json"):
                json.loads(z.read(ad))
        p = json.loads(z.read("extension/package.json"))
        kok = ET.fromstring(z.read("extension.vsixmanifest"))
        kimlik = kok.find("./{*}Metadata/{*}Identity")
        if any(kimlik.get(k) != p[a] for k, a in
               [("Id", "name"), ("Publisher", "publisher"), ("Version", "version")]):
            raise ValueError("VSIX kimliği farklı")
        hedef = kok.find("./{*}Installation/{*}InstallationTarget")
        varlik = kok.find(".//{*}Asset[@Type='Microsoft.VisualStudio.Code.Manifest']")
        if (hedef.get("Id") != "Microsoft.VisualStudio.Code" or varlik.get("Path") != "extension/package.json"
                or p["main"] != "./extension.js"):
            raise ValueError("VSIX giriş noktası farklı")
        tur = ET.fromstring(z.read("[Content_Types].xml"))
        if {e.get("Extension") for e in tur} != {"js", "json", "md", "vsixmanifest"}:
            raise ValueError("Eksik içerik türü")


def lsp(komut, dizin, ortam):
    giris = bytearray()
    for no, yontem in enumerate(("initialize", "initialized", "shutdown", "exit"), 1):
        m = dict(jsonrpc="2.0", method=yontem, params={"capabilities": {}} if no == 1 else {})
        if no in (1, 3):
            m["id"] = no
        b = json.dumps(m).encode()
        giris.extend(f"Content-Length: {len(b)}\r\n\r\n".encode() + b)
    r = subprocess.run(komut, cwd=dizin, env=ortam, input=giris, capture_output=True, timeout=8, check=True)
    veri = r.stdout
    for no in (1, 3):
        baslik, veri = veri.split(b"\r\n\r\n", 1)
        boy = int(re.fullmatch(rb"Content-Length: (\d+)", baslik)[1])
        m, veri = json.loads(veri[:boy]), veri[boy:]
        if m["id"] != no or (no == 1 and m["result"]["capabilities"]["textDocumentSync"] != 2
                            or no == 3 and m["result"] is not None):
            raise ValueError(m)
    if veri or r.stderr:
        raise ValueError((veri, r.stderr))


def dene(kemgu, dizin, ortam):
    kok = kemgu.resolve().parent
    uzanti(kok / "editor/kemgu.vsix")
    belge = (kok / "belgeler/Duzenleyici.md").read_text(encoding="utf-8")
    bloklar = re.findall(r"^```(\w+)\n(.*?)^```$", belge, re.M | re.S)
    if [ad for ad, _ in bloklar] != ["shell", "vim", "elisp", "toml"] or belge.count("```") != 8:
        raise ValueError("Kılavuz blokları farklı")
    kabuk, vim, emacs, hx = [s for _, s in bloklar]
    for s, kip in zip(kabuk.splitlines(), ("--check", "calistir"), strict=True):
        argv = [a.replace("$HOME", ortam["HOME"]) for a in shlex.split(s)]
        if argv != [str(kemgu), kip, "ilk.kem"]:
            raise ValueError(argv)
        cikti = subprocess.run(argv, cwd=dizin, env=ortam, check=True, capture_output=True, timeout=30).stdout
        if not (cikti.startswith(b"OK:") if kip == "--check" else cikti == b"42\n"):
            raise ValueError(cikti)
    for metin, desen in [(vim, r"\[expand\('([^']+)'\), '([^']+)'\]"),
                         (emacs, r'\(expand-file-name "([^"]+)"\) "([^"]+)"')]:
        (yol, kip), = re.findall(desen, metin)
        argv = [yol.replace("~", ortam["HOME"]), kip]
        if argv != [str(kemgu), "--lsp"]:
            raise ValueError(argv)
        lsp(argv, dizin, ortam)
    ayar = tomllib.loads(hx)
    sunucu = ayar["language-server"]["kemgu"]
    argv = [sunucu["command"], *sunucu["args"]]
    if argv != ["kemgu", "--lsp"] or ayar["language"][0]["language-servers"] != ["kemgu"]:
        raise ValueError(ayar)
    lsp(argv, dizin, dict(ortam, PATH=str(kemgu.parent) + ":" + ortam["PATH"]))
    print("VSIX, kılavuzdaki iki komut ve üç --lsp oturumu OK", flush=True)
